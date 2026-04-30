from typing import Dict, List, Any, Optional
import asyncio
from datetime import datetime
from .base_agent import BaseAgent, AgentContext, AgentResponse

class AgentCoordinator:
    """智能体协调器"""
    
    def __init__(self):
        self.agents: Dict[str, BaseAgent] = {}
        self.sessions: Dict[str, Dict] = {}
        
    def register_agent(self, agent: BaseAgent):
        """注册智能体"""
        self.agents[agent.agent_id] = agent
        print(f"[协调器] 注册智能体: {agent.agent_name} ({agent.agent_id})")
    
    def get_agent(self, agent_id: str) -> Optional[BaseAgent]:
        """获取智能体"""
        return self.agents.get(agent_id)
    
    def create_session(self, 
                      session_id: str, 
                      user_id: Optional[str] = None) -> AgentContext:
        """创建会话"""
        context = AgentContext(
            session_id=session_id,
            user_id=user_id
        )
        self.sessions[session_id] = {
            "context": context,
            "created_at": datetime.now(),
            "last_active": datetime.now()
        }
        return context
    
    def get_session(self, session_id: str) -> Optional[AgentContext]:
        """获取会话"""
        session = self.sessions.get(session_id)
        return session["context"] if session else None
    
    def update_session(self, session_id: str, context: AgentContext):
        """更新会话"""
        if session_id in self.sessions:
            self.sessions[session_id]["context"] = context
            self.sessions[session_id]["last_active"] = datetime.now()
    
    async def route_to_agent(self, 
                           context: AgentContext,
                           input_text: str) -> List[str]:
        """路由到合适的智能体"""
        
        suitable_agents = []
        
        for agent_id, agent in self.agents.items():
            if agent.can_handle(context, input_text):
                suitable_agents.append(agent_id)
        
        # 简单路由逻辑：优先导购，然后其他
        if "shopping_guide_001" in suitable_agents:
            return ["shopping_guide_001"]
        
        return suitable_agents[:1]  # 返回第一个合适的智能体
    
    async def process_message(self,
                            session_id: str,
                            user_id: Optional[str],
                            input_text: str,
                            channel: str = "web") -> Dict[str, Any]:
        """处理用户消息"""
        
        # 获取或创建会话
        context = self.get_session(session_id)
        if not context:
            context = self.create_session(session_id, user_id)
        
        # 添加用户消息到历史
        context.add_message("user", input_text)
        
        # 路由到智能体
        agent_ids = await self.route_to_agent(context, input_text)
        
        if not agent_ids:
            return {
                "success": False,
                "response": "抱歉，暂时无法处理您的问题。请尝试重新表述或联系人工客服。",
                "agent": "coordinator",
                "needs_human": True
            }
        
        # 选择第一个智能体处理
        agent_id = agent_ids[0]
        agent = self.get_agent(agent_id)
        
        if not agent:
            return {
                "success": False,
                "response": "系统错误，智能体不可用。",
                "agent": "coordinator",
                "needs_human": True
            }
        
        # 处理消息
        try:
            response = await agent.process(context, input_text)
            
            # 添加助手回复到历史
            if response.success:
                context.add_message("assistant", response.content)
            
            # 更新会话
            self.update_session(session_id, context)
            
            result = {
                "success": response.success,
                "response": response.content,
                "agent": agent.agent_name,
                "data": response.data or {},
                "needs_human": response.needs_human,
                "actions": response.actions,
                "session_id": session_id,
                "timestamp": datetime.now().isoformat()
            }
            
            # 如果需要后续处理
            if response.next_agents:
                result["next_agents"] = response.next_agents
            
            return result
            
        except Exception as e:
            print(f"[协调器] 智能体处理错误: {str(e)}")
            return {
                "success": False,
                "response": "抱歉，处理您的请求时出现了问题。请稍后再试或联系人工客服。",
                "agent": "coordinator",
                "needs_human": True,
                "error": str(e)
            }
    
    def get_conversation_history(self, session_id: str, limit: int = 10) -> List[Dict]:
        """获取对话历史"""
        context = self.get_session(session_id)
        if context and context.conversation_history:
            return context.conversation_history[-limit:]
        return []
    
    def clear_session(self, session_id: str):
        """清空会话"""
        if session_id in self.sessions:
            del self.sessions[session_id]
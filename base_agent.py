from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass, field
import json
from datetime import datetime

@dataclass
class AgentContext:
    """智能体上下文"""
    session_id: str
    user_id: Optional[str] = None
    user_info: Dict[str, Any] = field(default_factory=dict)
    conversation_history: List[Dict] = field(default_factory=list)
    current_intent: Optional[str] = None
    entities: Dict[str, Any] = field(default_factory=dict)
    preferences: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def add_message(self, role: str, content: str):
        """添加消息到历史"""
        self.conversation_history.append({
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        })
    
    def get_recent_messages(self, n: int = 5) -> List[Dict]:
        """获取最近的消息"""
        return self.conversation_history[-n:] if self.conversation_history else []

@dataclass
class AgentResponse:
    """智能体响应"""
    success: bool
    content: str
    data: Optional[Dict[str, Any]] = None
    next_agents: List[str] = field(default_factory=list)
    needs_human: bool = False
    actions: List[Dict[str, Any]] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "success": self.success,
            "content": self.content,
            "data": self.data or {},
            "next_agents": self.next_agents,
            "needs_human": self.needs_human,
            "actions": self.actions
        }

class BaseAgent(ABC):
    """智能体基类"""
    
    def __init__(self, 
                 agent_id: str,
                 agent_name: str,
                 description: str,
                 capabilities: List[str],
                 llm_client: Any = None):
        self.agent_id = agent_id
        self.agent_name = agent_name
        self.description = description
        self.capabilities = capabilities
        self.llm = llm_client
        
    @abstractmethod
    async def process(self, 
                     context: AgentContext,
                     input_text: str) -> AgentResponse:
        """处理输入并返回响应"""
        pass
    
    def can_handle(self, context: AgentContext, input_text: str) -> bool:
        """判断是否能够处理当前输入"""
        # 基础实现：检查是否有相关能力
        if not self.capabilities:
            return True
        
        # 在实际中，这里会实现更复杂的路由逻辑
        return True
    
    async def think(self, 
                   context: AgentContext,
                   input_text: str,
                   max_depth: int = 3) -> str:
        """思考过程（链式思考）"""
        
        if not self.llm:
            return ""
        
        # 构建思考提示
        think_prompt = f"""你是一个{self.agent_name}，需要分析用户的问题并给出回应。

当前上下文：
用户ID: {context.user_id or '未登录用户'}
当前意图: {context.current_intent or '未识别'}
最近对话: {json.dumps(context.get_recent_messages(2), ensure_ascii=False)}

用户当前问题: {input_text}

请按照以下步骤思考：

步骤1: 理解用户的真实需求是什么？是咨询、购买、比较还是其他？
步骤2: 用户提到了哪些关键信息（商品、颜色、尺寸、价格等）？
步骤3: 基于用户的历史和偏好，应该提供什么样的个性化建议？
步骤4: 当前有哪些促销活动可以推荐给用户？
步骤5: 如何将回复组织得既有帮助又促进转化？

请一步一步思考，然后给出最终回复。"""

        try:
            response = await self.llm.generate(
                prompt=think_prompt,
                system_prompt=f"你是一个专业的{self.description}，请仔细思考后回答。",
                temperature=0.3
            )
            return response
        except Exception as e:
            return f"思考过程中发生错误: {str(e)}"
    
    def format_response(self, 
                       thought: str,
                       final_response: str,
                       data: Dict[str, Any] = None) -> Dict[str, Any]:
        """格式化响应"""
        return {
            "agent": self.agent_name,
            "thought_process": thought,
            "response": final_response,
            "data": data or {},
            "timestamp": datetime.now().isoformat()
        }
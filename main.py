import asyncio
import json
import uuid
from typing import Dict, Any
from datetime import datetime
from core.llm.llm_client import MockLLMClient, LLMClient
from core.agents.shopping_agent import ShoppingGuideAgent
from core.agents.coordinator import AgentCoordinator
from core.knowledge_base.retriever import KnowledgeRetriever

class SmartShoppingAssistant:
    """智能导购助手主类"""
    
    def __init__(self, use_mock_llm: bool = True):
        self.coordinator = AgentCoordinator()
        self.knowledge_retriever = KnowledgeRetriever()
        self.use_mock_llm = use_mock_llm
        self._init_system()
    
    def _init_system(self):
        """初始化系统"""
        print("=" * 50)
        print("智能导购客服系统 - 灵犀")
        print("版本: 1.0.0")
        print("=" * 50)
        
        # 加载数据
        with open("data/products.json", "r", encoding="utf-8") as f:
            self.product_db = json.load(f)
        
        # 初始化LLM客户端
        llm_config = {
            "api_key": "mock_key" if self.use_mock_llm else "your_api_key",
            "model": "deepseek-chat"
        }
        
        if self.use_mock_llm:
            llm_client = MockLLMClient(llm_config)
        else:
            llm_client = LLMClient(llm_config)
        
        # 创建并注册导购智能体
        shopping_agent = ShoppingGuideAgent(
            agent_id="shopping_guide_001",
            llm_client=llm_client,
            product_db=self.product_db,
            user_db=self.product_db.get("user_history", {})
        )
        
        self.coordinator.register_agent(shopping_agent)
        
        print(f"[系统] 初始化完成，已注册 {len(self.coordinator.agents)} 个智能体")
    
    async def chat(self, 
                  user_id: str = None, 
                  session_id: str = None,
                  message: str = "") -> Dict[str, Any]:
        """处理聊天消息"""
        
        if not session_id:
            session_id = str(uuid.uuid4())[:8]
        
        if not message.strip():
            return {
                "success": False,
                "response": "请输入您的问题。",
                "session_id": session_id
            }
        
        print(f"\n[用户消息] {message}")
        print(f"[会话ID] {session_id}")
        
        # 处理消息
        response = await self.coordinator.process_message(
            session_id=session_id,
            user_id=user_id,
            input_text=message
        )
        
        # 打印响应
        print(f"[智能体] {response.get('agent', '未知')}")
        print(f"[响应] {response.get('response', '')[:100]}...")
        
        return response
    
    def get_history(self, session_id: str) -> List[Dict]:
        """获取对话历史"""
        return self.coordinator.get_conversation_history(session_id)
    
    def clear_history(self, session_id: str):
        """清空对话历史"""
        self.coordinator.clear_session(session_id)

async def main():
    """主函数"""
    
    # 创建助手实例
    assistant = SmartShoppingAssistant(use_mock_llm=True)
    
    print("\n" + "=" * 50)
    print("开始对话测试 (输入 'quit' 退出)")
    print("=" * 50)
    
    # 创建测试会话
    session_id = "test_session_001"
    user_id = "U001"  # 使用示例用户
    
    # 测试对话
    test_messages = [
        "你好，有什么推荐的吗？",
        "这个口红和我之前买的碎花裙配吗？",
        "有什么优惠活动？",
        "连衣裙多少钱？"
    ]
    
    for msg in test_messages:
        print(f"\n{'='*30}")
        print(f"[用户] {msg}")
        
        response = await assistant.chat(
            user_id=user_id,
            session_id=session_id,
            message=msg
        )
        
        print(f"[助手] {response.get('response', '')}")
        
        # 显示额外数据
        if response.get('data'):
            print(f"[数据] {json.dumps(response['data'], ensure_ascii=False, indent=2)}")
        
        await asyncio.sleep(1)  # 避免太快
    
    # 交互模式
    print(f"\n{'='*50}")
    print("进入交互模式，请输入您的问题：")
    
    while True:
        try:
            user_input = input("\n[您] ").strip()
            
            if user_input.lower() in ['quit', 'exit', '退出', 'q']:
                print("感谢使用，再见！")
                break
            
            if not user_input:
                continue
            
            response = await assistant.chat(
                user_id=user_id,
                session_id=session_id,
                message=user_input
            )
            
            print(f"\n[灵犀] {response.get('response', '')}")
            
            # 显示历史记录
            if "历史" in user_input or "history" in user_input.lower():
                history = assistant.get_history(session_id)
                print(f"\n[对话历史]")
                for msg in history[-5:]:
                    role = "用户" if msg['role'] == 'user' else "助手"
                    print(f"{role}: {msg['content'][:50]}...")
        
        except KeyboardInterrupt:
            print("\n\n程序被中断，再见！")
            break
        except Exception as e:
            print(f"\n[错误] {str(e)}")

if __name__ == "__main__":
    asyncio.run(main())
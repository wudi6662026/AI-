import json
import asyncio
import aiohttp
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from datetime import datetime
import hashlib
import pickle
import os

@dataclass
class Message:
    """消息类"""
    role: str  # system, user, assistant
    content: str
    timestamp: datetime = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "role": self.role,
            "content": self.content,
            "timestamp": self.timestamp.isoformat()
        }

class LLMClient:
    """LLM客户端（支持DeepSeek和其他API）"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.api_key = config.get("api_key")
        self.model = config.get("model", "deepseek-chat")
        self.base_url = "https://api.deepseek.com/v1" if "deepseek" in self.model else "https://api.openai.com/v1"
        self.cache_dir = ".llm_cache"
        os.makedirs(self.cache_dir, exist_ok=True)
    
    def _get_cache_key(self, messages: List[Dict], **kwargs) -> str:
        """生成缓存键"""
        content = json.dumps({
            "messages": messages,
            "model": self.model,
            "temperature": kwargs.get("temperature", 0.7)
        }, sort_keys=True)
        return hashlib.md5(content.encode()).hexdigest()
    
    async def chat_completion(self, 
                             messages: List[Dict], 
                             **kwargs) -> Dict[str, Any]:
        """聊天补全（带缓存）"""
        
        # 检查缓存
        if kwargs.get("use_cache", True):
            cache_key = self._get_cache_key(messages, **kwargs)
            cache_path = os.path.join(self.cache_dir, f"{cache_key}.pkl")
            
            if os.path.exists(cache_path):
                with open(cache_path, 'rb') as f:
                    return pickle.load(f)
        
        # 准备请求参数
        params = {
            "model": self.model,
            "messages": messages,
            "temperature": kwargs.get("temperature", 0.7),
            "max_tokens": kwargs.get("max_tokens", 1000),
            "top_p": kwargs.get("top_p", 0.9),
            "stream": False
        }
        
        # 移除None值
        params = {k: v for k, v in params.items() if v is not None}
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        # 发送请求
        async with aiohttp.ClientSession() as session:
            try:
                async with session.post(
                    f"{self.base_url}/chat/completions",
                    headers=headers,
                    json=params,
                    timeout=30
                ) as response:
                    result = await response.json()
                    
                    if response.status != 200:
                        error_msg = result.get("error", {}).get("message", "Unknown error")
                        raise Exception(f"API Error: {error_msg}")
                    
                    # 缓存结果
                    if kwargs.get("use_cache", True):
                        with open(cache_path, 'wb') as f:
                            pickle.dump(result, f)
                    
                    return result
                    
            except asyncio.TimeoutError:
                raise Exception("API request timeout")
            except Exception as e:
                raise Exception(f"Request failed: {str(e)}")
    
    async def generate(self, 
                      prompt: str, 
                      system_prompt: str = None,
                      **kwargs) -> str:
        """生成文本"""
        
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        response = await self.chat_completion(messages, **kwargs)
        return response["choices"][0]["message"]["content"]

class MockLLMClient(LLMClient):
    """模拟LLM客户端，用于测试"""
    
    async def chat_completion(self, 
                             messages: List[Dict], 
                             **kwargs) -> Dict[str, Any]:
        """模拟响应"""
        last_message = messages[-1]["content"] if messages else ""
        
        # 根据用户问题生成模拟回复
        if "口红" in last_message and "裙子" in last_message:
            response_text = """您之前购买的这款法式碎花裙（红色碎花），搭配这支豆沙色口红会非常温柔有气质，很适合约会或下午茶。

推荐搭配理由：
1. **色彩协调**：红色碎花中的暖色调与豆沙色的温柔感完美呼应
2. **风格统一**：法式复古风格需要柔和自然的唇色，豆沙色是经典选择
3. **场景适配**：适合约会、下午茶等浪漫场合

如果您想要更出彩的效果，我还可以为您推荐我们的新品「烂番茄色」（#C9371E），更加显白，气场更强。

**限时优惠**：现在购买口红，可享受618大促8折优惠，还可领取20元专属优惠券！"""
        
        elif "推荐" in last_message or "推荐" in last_message:
            response_text = """根据您的购买历史和偏好，为您推荐以下搭配：

1. **法式草编包** ¥159
   - 与碎花裙完美搭配，提升度假感
   - 可享受新人专享满199-50优惠

2. **珍珠耳环** ¥89
   - 优雅精致，提升整体气质
   - 与豆沙色口红搭配更显温柔

3. **夏季防晒衫** ¥129
   - 棉麻材质，透气舒适
   - 可搭配多款连衣裙"""
        
        else:
            response_text = """您好！我是您的专属智能导购「灵犀」。

我可以帮您：
1. 🔍 根据您的历史购买和浏览记录推荐商品
2. 💄 提供专业的搭配建议和时尚指南
3. 🎁 为您寻找最优惠的促销活动
4. ❓ 解答任何商品相关问题

请问有什么可以帮您的吗？"""
        
        return {
            "choices": [{
                "message": {
                    "role": "assistant",
                    "content": response_text
                },
                "finish_reason": "stop"
            }],
            "usage": {
                "prompt_tokens": 100,
                "completion_tokens": 200,
                "total_tokens": 300
            }
        }
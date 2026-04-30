import os
from typing import Dict, Any
from datetime import datetime

class Config:
    """配置文件"""
    
    # 模型配置
    LLM_MODEL = "deepseek-chat"  # 可替换为 gpt-4, qwen-max 等
    EMBEDDING_MODEL = "text-embedding-ada-002"
    
    # API配置
    DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "your-deepseek-api-key")
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "your-openai-api-key")
    
    # 系统配置
    SYSTEM_NAME = "灵犀智能导购"
    VERSION = "1.0.0"
    
    # 路径配置
    DATA_DIR = "data"
    KNOWLEDGE_DIR = os.path.join(DATA_DIR, "knowledge")
    PRODUCT_DB_PATH = os.path.join(DATA_DIR, "products.json")
    
    # Agent配置
    MAX_HISTORY_LENGTH = 10
    THINKING_DEPTH = 3
    
    # 对话配置
    MAX_RETRIES = 3
    TIMEOUT = 30
    
    # 缓存配置
    ENABLE_CACHE = True
    CACHE_TTL = 300  # 5分钟
    
    @classmethod
    def get_llm_config(cls) -> Dict[str, Any]:
        """获取LLM配置"""
        return {
            "model": cls.LLM_MODEL,
            "temperature": 0.7,
            "max_tokens": 1000,
            "top_p": 0.9
        }

config = Config()
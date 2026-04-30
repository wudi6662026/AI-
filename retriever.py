import json
import numpy as np
from typing import List, Dict, Any, Optional
import hashlib
from datetime import datetime

class KnowledgeRetriever:
    """知识检索器"""
    
    def __init__(self, knowledge_data: Dict[str, Any] = None):
        self.knowledge_base = knowledge_data or self._load_default_knowledge()
        self.embeddings_cache = {}
        
    def _load_default_knowledge(self) -> Dict[str, Any]:
        """加载默认知识"""
        return {
            "faq": [
                {
                    "question": "退货政策是什么？",
                    "answer": "我们支持7天无理由退换货，商品需保持完好，不影响二次销售。",
                    "category": "售后"
                },
                {
                    "question": "发货时间多久？",
                    "answer": "通常下单后24小时内发货，快递一般2-5天到达。",
                    "category": "物流"
                },
                {
                    "question": "有优惠券吗？",
                    "answer": "新人注册可领取50元优惠券，关注店铺可领取20元无门槛券。",
                    "category": "促销"
                }
            ],
            "policies": [
                {
                    "title": "隐私政策",
                    "content": "我们严格保护用户隐私，不会泄露您的个人信息。"
                },
                {
                    "title": "服务协议",
                    "content": "使用本服务即表示您同意我们的服务协议。"
                }
            ],
            "style_guides": [
                {
                    "style": "法式复古",
                    "description": "优雅、简约、注重细节，常用碎花、波点、蕾丝元素。",
                    "recommended_colors": ["米色", "棕色", "红色", "蓝色"],
                    "key_items": ["碎花裙", "草编包", "珍珠饰品", "玛丽珍鞋"]
                },
                {
                    "style": "韩系清新",
                    "description": "甜美、温柔、注重层次感，常用柔和的色彩和宽松的剪裁。",
                    "recommended_colors": ["粉色", "白色", "浅蓝", "浅紫"],
                    "key_items": ["卫衣", "百褶裙", "帆布鞋", "针织开衫"]
                }
            ]
        }
    
    def search_faq(self, query: str, top_k: int = 3) -> List[Dict]:
        """搜索FAQ"""
        results = []
        query_lower = query.lower()
        
        for faq in self.knowledge_base.get("faq", []):
            score = 0
            question = faq["question"].lower()
            answer = faq["answer"].lower()
            
            # 简单关键词匹配
            keywords = query_lower.split()
            for keyword in keywords:
                if keyword in question:
                    score += 2
                if keyword in answer:
                    score += 1
            
            if score > 0:
                results.append({
                    **faq,
                    "score": score,
                    "relevance": score / (len(keywords) + 1)
                })
        
        # 按相关性排序
        results.sort(key=lambda x: x["score"], reverse=True)
        return results[:top_k]
    
    def get_style_advice(self, style: str) -> Optional[Dict]:
        """获取风格建议"""
        for guide in self.knowledge_base.get("style_guides", []):
            if style in guide["style"]:
                return guide
        return None
    
    def get_product_knowledge(self, product_type: str) -> List[Dict]:
        """获取商品知识"""
        # 这里可以扩展为从商品数据库获取知识
        knowledge = {
            "连衣裙": [
                "选购要点：注意版型、面料、长度",
                "搭配建议：根据场合选择合适的鞋子和配饰",
                "保养方法：建议手洗，阴凉处晾干"
            ],
            "口红": [
                "色号选择：根据肤色和场合选择",
                "使用方法：先打底，从唇中间向两侧涂抹",
                "持久技巧：涂抹后用纸巾轻压，再涂一层"
            ],
            "耳机": [
                "使用技巧：首次使用需充电2小时",
                "保养方法：避免高温潮湿环境",
                "音质优化：在APP中调整均衡器设置"
            ]
        }
        
        return knowledge.get(product_type, [])
    
    async def retrieve(self, 
                      query: str, 
                      context: Dict[str, Any] = None) -> Dict[str, Any]:
        """检索相关知识"""
        
        result = {
            "faq": self.search_faq(query),
            "style_advice": None,
            "product_knowledge": [],
            "policies": []
        }
        
        # 提取可能的风格关键词
        style_keywords = ["法式", "复古", "韩系", "清新", "休闲", "正式"]
        for keyword in style_keywords:
            if keyword in query:
                advice = self.get_style_advice(keyword)
                if advice:
                    result["style_advice"] = advice
                    break
        
        # 提取商品类型
        product_types = ["连衣裙", "口红", "耳机", "鞋子", "包包"]
        for p_type in product_types:
            if p_type in query:
                result["product_knowledge"] = self.get_product_knowledge(p_type)
                break
        
        return result
import json
import re
from typing import Dict, List, Any, Tuple
from .base_agent import BaseAgent, AgentContext, AgentResponse

class ShoppingGuideAgent(BaseAgent):
    """导购客服智能体"""
    
    def __init__(self, 
                 agent_id: str = "shopping_guide_001",
                 llm_client: Any = None,
                 product_db: Dict = None,
                 user_db: Dict = None):
        
        super().__init__(
            agent_id=agent_id,
            agent_name="智能导购专员",
            description="专业的电商导购，擅长商品推荐、搭配建议和促销推广",
            capabilities=["product_recommendation", "style_matching", 
                        "outfit_coordination", "promotion_suggestion"],
            llm_client=llm_client
        )
        
        self.product_db = product_db or {}
        self.user_db = user_db or {}
        
    async def process(self, 
                     context: AgentContext,
                     input_text: str) -> AgentResponse:
        """处理用户输入"""
        
        print(f"\n[导购Agent] 处理用户输入: {input_text}")
        
        # 1. 分析用户意图
        intent = await self._analyze_intent(input_text, context)
        context.current_intent = intent
        print(f"[导购Agent] 识别意图: {intent}")
        
        # 2. 提取关键信息
        entities = await self._extract_entities(input_text, context)
        context.entities.update(entities)
        print(f"[导购Agent] 提取实体: {entities}")
        
        # 3. 获取用户信息
        user_info = await self._get_user_info(context)
        context.user_info.update(user_info)
        
        # 4. 链式思考
        thought_process = await self.think(context, input_text)
        print(f"[导购Agent] 思考过程完成")
        
        # 5. 根据意图处理
        if intent == "product_recommendation":
            return await self._handle_recommendation(context, input_text, thought_process)
        elif intent == "outfit_matching":
            return await self._handle_matching(context, input_text, thought_process)
        elif intent == "price_inquiry":
            return await self._handle_price(context, input_text, thought_process)
        elif intent == "promotion_ask":
            return await self._handle_promotion(context, input_text, thought_process)
        else:
            return await self._handle_general(context, input_text, thought_process)
    
    async def _analyze_intent(self, 
                            text: str, 
                            context: AgentContext) -> str:
        """分析用户意图"""
        
        intent_patterns = {
            "product_recommendation": ["推荐", "有没有", "想要", "想买", "求推荐", "建议"],
            "outfit_matching": ["搭配", "配什么", "配吗", "配不配", "合适", "适合"],
            "price_inquiry": ["价格", "多少钱", "贵不贵", "优惠", "打折", "折扣"],
            "promotion_ask": ["活动", "促销", "优惠券", "满减", "大促", "特价"],
            "stock_inquiry": ["有货", "库存", "缺货", "补货", "什么时候有"],
            "comparison": ["哪个好", "有什么区别", "对比", "比较", "哪个更"],
            "general_help": ["你好", "在吗", "help", "帮助", "功能"]
        }
        
        text_lower = text.lower()
        
        for intent, patterns in intent_patterns.items():
            for pattern in patterns:
                if pattern in text_lower:
                    return intent
        
        # 使用LLM进行更精确的意图识别
        if self.llm:
            prompt = f"""请判断用户的意图，从以下选项中选择：
1. product_recommendation - 商品推荐
2. outfit_matching - 搭配建议
3. price_inquiry - 价格咨询
4. promotion_ask - 促销活动咨询
5. stock_inquiry - 库存查询
6. comparison - 商品比较
7. general_help - 一般帮助

用户输入: {text}

只返回意图名称，不要其他内容。"""
            
            try:
                response = await self.llm.generate(prompt, temperature=0.1)
                return response.strip().lower()
            except:
                pass
        
        return "general_help"
    
    async def _extract_entities(self, 
                              text: str, 
                              context: AgentContext) -> Dict[str, Any]:
        """提取实体信息"""
        
        entities = {
            "products": [],
            "colors": [],
            "sizes": [],
            "styles": [],
            "price_range": None,
            "scenes": []
        }
        
        # 简单实体提取（在实际系统中应该用NER模型）
        color_keywords = ["红色", "蓝色", "黄色", "黑色", "白色", "绿色", 
                         "粉色", "紫色", "灰色", "棕色", "豆沙色", "正红色"]
        size_keywords = ["S", "M", "L", "XL", "XXL", "小号", "中号", "大号"]
        style_keywords = ["法式", "复古", "休闲", "正式", "运动", "优雅", "甜美"]
        scene_keywords = ["约会", "上班", "度假", "日常", "聚会", "旅行"]
        
        for color in color_keywords:
            if color in text:
                entities["colors"].append(color)
        
        for size in size_keywords:
            if size in text:
                entities["sizes"].append(size)
        
        for style in style_keywords:
            if style in text:
                entities["styles"].append(style)
        
        for scene in scene_keywords:
            if scene in text:
                entities["scenes"].append(scene)
        
        # 提取价格范围
        price_pattern = r'(\d+)[元块]\s*[到\-~]\s*(\d+)[元块]'
        match = re.search(price_pattern, text)
        if match:
            entities["price_range"] = [int(match.group(1)), int(match.group(2))]
        
        return entities
    
    async def _get_user_info(self, context: AgentContext) -> Dict[str, Any]:
        """获取用户信息"""
        
        if not context.user_id:
            return {}
        
        # 在实际系统中，这里会从数据库查询
        # 这里使用模拟数据
        return {
            "user_id": context.user_id,
            "user_name": "时尚达人小美",
            "purchase_history": [
                {"product": "法式碎花连衣裙", "color": "红色碎花", "size": "M"},
                {"product": "豆沙色口红", "color": "温柔豆沙"}
            ],
            "browsing_history": [
                {"product": "无线蓝牙耳机", "duration": "2分钟"}
            ],
            "preferences": {
                "style": ["法式", "复古", "优雅"],
                "color": ["红色", "暖色调"],
                "price_range": [100, 500]
            }
        }
    
    async def _handle_recommendation(self, 
                                   context: AgentContext,
                                   input_text: str,
                                   thought_process: str) -> AgentResponse:
        """处理商品推荐"""
        
        # 基于用户偏好和历史进行推荐
        user_prefs = context.user_info.get("preferences", {})
        purchase_history = context.user_info.get("purchase_history", [])
        
        # 从数据库中筛选商品
        recommended_products = []
        
        for product in self.product_db.get("products", []):
            # 简单的推荐逻辑
            score = 0
            
            # 检查风格匹配
            if "style" in product and user_prefs.get("style"):
                for style in user_prefs["style"]:
                    if style in product["style"]:
                        score += 3
            
            # 检查颜色匹配
            if "color" in product and user_prefs.get("color"):
                for color in user_prefs["color"]:
                    if any(c in str(product["color"]) for c in user_prefs["color"]):
                        score += 2
            
            # 检查价格范围
            price_range = user_prefs.get("price_range", [0, 1000])
            if price_range[0] <= product.get("price", 0) <= price_range[1]:
                score += 1
            
            # 检查场景匹配
            if context.entities.get("scenes"):
                for scene in context.entities["scenes"]:
                    if "scenes" in product and scene in product["scenes"]:
                        score += 2
            
            if score > 0:
                product["recommendation_score"] = score
                recommended_products.append(product)
        
        # 按分数排序
        recommended_products.sort(key=lambda x: x.get("recommendation_score", 0), reverse=True)
        top_products = recommended_products[:3]
        
        # 构建回复
        response_text = await self._generate_recommendation_response(
            input_text, top_products, context
        )
        
        return AgentResponse(
            success=True,
            content=response_text,
            data={
                "recommended_products": top_products,
                "intent": "product_recommendation"
            },
            next_agents=[],
            actions=[]
        )
    
    async def _handle_matching(self, 
                             context: AgentContext,
                             input_text: str,
                             thought_process: str) -> AgentResponse:
        """处理搭配建议"""
        
        # 提取要搭配的商品
        mentioned_products = []
        for product in self.product_db.get("products", []):
            if product["name"] in input_text:
                mentioned_products.append(product)
        
        if not mentioned_products and context.user_info.get("purchase_history"):
            # 如果没有提到具体商品，使用用户最近购买的商品
            last_purchase = context.user_info["purchase_history"][-1]
            for product in self.product_db.get("products", []):
                if product["name"] in last_purchase.get("product", ""):
                    mentioned_products.append(product)
                    break
        
        if not mentioned_products:
            # 使用默认商品
            mentioned_products = [self.product_db.get("products", [])[0]]
        
        # 寻找搭配商品
        matching_products = []
        for product in self.product_db.get("products", []):
            if product not in mentioned_products:
                # 简单的搭配逻辑
                match_score = 0
                
                # 同风格搭配
                if (mentioned_products[0].get("style") and 
                    product.get("style") and 
                    mentioned_products[0]["style"] in product["style"]):
                    match_score += 2
                
                # 同场景搭配
                if (mentioned_products[0].get("scenes") and 
                    product.get("scenes") and 
                    any(scene in product["scenes"] for scene in mentioned_products[0]["scenes"])):
                    match_score += 2
                
                if match_score > 0:
                    product["match_score"] = match_score
                    matching_products.append(product)
        
        matching_products.sort(key=lambda x: x.get("match_score", 0), reverse=True)
        top_matches = matching_products[:2]
        
        # 生成搭配建议
        response_text = await self._generate_matching_response(
            input_text, mentioned_products, top_matches, context
        )
        
        return AgentResponse(
            success=True,
            content=response_text,
            data={
                "original_product": mentioned_products[0] if mentioned_products else None,
                "matching_products": top_matches,
                "intent": "outfit_matching"
            },
            actions=[]
        )
    
    async def _handle_price(self, 
                          context: AgentContext,
                          input_text: str,
                          thought_process: str) -> AgentResponse:
        """处理价格咨询"""
        
        # 查找相关商品
        related_products = []
        for product in self.product_db.get("products", []):
            if product["name"] in input_text:
                related_products.append(product)
                break
        
        if not related_products:
            # 如果没有明确商品，返回价格范围
            min_price = min(p["price"] for p in self.product_db.get("products", []))
            max_price = max(p["price"] for p in self.product_db.get("products", []))
            
            response_text = f"我们店铺商品的价格范围在{min_price}元到{max_price}元之间。\n"
            response_text += "目前有618大促活动，部分商品享受8折优惠。\n"
            response_text += "您可以告诉我具体想看哪类商品，我为您查询详细价格。"
        else:
            product = related_products[0]
            response_text = f"{product['name']}当前价格：\n"
            response_text += f"✅ 促销价：{product['price']}元\n"
            
            if product.get('original_price'):
                response_text += f"📉 原价：{product['original_price']}元（节省{product['original_price'] - product['price']}元）\n"
            
            # 检查促销活动
            for promo in self.product_db.get("promotions", []):
                if promo["type"] == "discount":
                    discount_price = product['price'] * (1 - promo['value'])
                    response_text += f"🎁 {promo['name']}折后价：{discount_price:.1f}元\n"
            
            response_text += "\n现在购买还享受：\n"
            response_text += "• 全场满199元包邮\n"
            response_text += "• 7天无理由退换货\n"
            response_text += "• 新人专享优惠券可用\n"
        
        return AgentResponse(
            success=True,
            content=response_text,
            data={"related_products": related_products}
        )
    
    async def _handle_promotion(self, 
                              context: AgentContext,
                              input_text: str,
                              thought_process: str) -> AgentResponse:
        """处理促销咨询"""
        
        promotions = self.product_db.get("promotions", [])
        
        if not promotions:
            response_text = "目前没有正在进行的促销活动，但您可以关注我们的店铺，有活动会第一时间通知您！"
        else:
            response_text = "🎉 当前正在进行的促销活动：\n\n"
            
            for promo in promotions:
                response_text += f"**{promo['name']}**\n"
                response_text += f"📅 时间：{promo['start_date']} 至 {promo['end_date']}\n"
                
                if promo['type'] == 'discount':
                    response_text += f"💰 优惠：全场{int((1-promo['value'])*100)}折\n"
                elif promo['type'] == 'coupon':
                    response_text += f"💰 优惠：满{int(promo['value']*4)}减{int(promo['value'])}元券\n"
                
                response_text += f"📋 {promo['description']}\n\n"
            
            response_text += "💡 温馨提示：优惠券可叠加使用，部分商品参与限时秒杀！"
        
        return AgentResponse(
            success=True,
            content=response_text,
            data={"promotions": promotions}
        )
    
    async def _handle_general(self, 
                            context: AgentContext,
                            input_text: str,
                            thought_process: str) -> AgentResponse:
        """处理一般咨询"""
        
        response_text = """您好！我是您的专属智能导购「灵犀」👋

我能为您提供以下服务：
1. **商品推荐** - 根据您的喜好推荐合适的商品
2. **搭配建议** - 为您提供专业的穿搭搭配方案
3. **价格咨询** - 查询商品价格和促销信息
4. **活动咨询** - 了解最新的优惠活动
5. **售后服务** - 协助处理订单、物流等问题

例如您可以问我：
• "我想买一条适合约会的裙子"
• "这件衣服搭配什么鞋子好看？"
• "现在有什么优惠活动？"
• "口红和我的碎花裙配吗？"

请问有什么可以帮您的吗？😊"""
        
        return AgentResponse(
            success=True,
            content=response_text,
            data={"intent": "general_help"}
        )
    
    async def _generate_recommendation_response(self,
                                              input_text: str,
                                              products: List[Dict],
                                              context: AgentContext) -> str:
        """生成推荐回复"""
        
        if not products:
            return "暂时没有找到符合您要求的商品，您可以调整筛选条件或联系人工客服为您寻找。"
        
        # 使用LLM生成个性化推荐文案
        if self.llm:
            prompt = f"""你是一个专业的时尚导购，需要向用户推荐商品。

用户需求：{input_text}
用户偏好：{json.dumps(context.user_info.get('preferences', {}), ensure_ascii=False)}

请基于以下商品信息，为用户生成一个热情、专业、有说服力的推荐回复：

商品信息：
{json.dumps(products, ensure_ascii=False, indent=2)}

请包括：
1. 针对性的推荐理由
2. 每个商品的1-2个亮点
3. 如果有促销活动，一定要提及
4. 最后邀请用户进一步咨询

回复要用中文，语气要亲切自然，像朋友一样。"""
            
            try:
                return await self.llm.generate(prompt, temperature=0.8)
            except:
                pass
        
        # 如果没有LLM，使用模板回复
        response = f"根据您的需求，我为您推荐以下几款商品：\n\n"
        
        for i, product in enumerate(products, 1):
            response += f"{i}. **{product['name']}**\n"
            response += f"   💰 价格：{product['price']}元"
            if product.get('original_price'):
                response += f"（原价{product['original_price']}元，节省{product['original_price'] - product['price']}元）"
            response += f"\n"
            response += f"   🎨 颜色：{', '.join(product.get('color', ['多色可选']))}\n"
            response += f"   📝 {product.get('description', '')[:50]}...\n"
            response += f"   ⭐ 评分：{product.get('rating', 0)}分，销量：{product.get('sales', 0)}件\n\n"
        
        response += "这些都是根据您的偏好精心挑选的，您对哪款最感兴趣呢？我可以为您详细介绍~"
        
        return response
    
    async def _generate_matching_response(self,
                                        input_text: str,
                                        original_products: List[Dict],
                                        matching_products: List[Dict],
                                        context: AgentContext) -> str:
        """生成搭配建议回复"""
        
        if not matching_products:
            return "暂时没有找到特别合适的搭配建议，您可以尝试其他搭配风格，或者联系我们的时尚顾问为您一对一服务。"
        
        # 使用LLM生成搭配建议
        if self.llm:
            prompt = f"""你是一个专业的时尚搭配师，需要为用户提供搭配建议。

用户的问题：{input_text}
原商品：{original_products[0]['name'] if original_products else '未指定'}

请基于以下搭配商品，为用户生成专业的搭配建议：

搭配商品信息：
{json.dumps(matching_products, ensure_ascii=False, indent=2)}

请包括：
1. 搭配的理由和效果
2. 适合的场景
3. 穿着建议
4. 如果有促销信息也要提及

回复要用中文，要有专业性和说服力。"""
            
            try:
                return await self.llm.generate(prompt, temperature=0.8)
            except:
                pass
        
        # 模板回复
        response = f"为您找到了几款很适合搭配 **{original_products[0]['name'] if original_products else '这件衣服'}** 的单品：\n\n"
        
        for i, product in enumerate(matching_products, 1):
            response += f"**搭配{i}：{product['name']}**\n"
            response += f"   💰 价格：{product['price']}元\n"
            response += f"   🎨 颜色：{', '.join(product.get('color', ['经典色']))}\n"
            
            # 生成搭配理由
            if original_products:
                original = original_products[0]
                reasons = []
                
                if original.get('style') and product.get('style'):
                    if any(s in product['style'] for s in original['style']):
                        reasons.append("风格协调统一")
                
                if original.get('scenes') and product.get('scenes'):
                    if any(s in product['scenes'] for s in original['scenes']):
                        reasons.append("场景完美契合")
                
                if reasons:
                    response += f"   👍 搭配理由：{'，'.join(reasons)}\n"
            
            response += f"   ✨ 商品亮点：{product.get('description', '')[:40]}...\n\n"
        
        response += "这些搭配都能提升您的整体造型感，您对哪款搭配最感兴趣呢？"
        
        return response
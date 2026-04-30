#!/usr/bin/env python3
"""
快速启动脚本
"""
import asyncio
import sys
from main import SmartShoppingAssistant, main

async def quick_test():
    """快速测试"""
    print("🚀 启动智能导购客服系统...")
    
    assistant = SmartShoppingAssistant(use_mock_llm=True)
    
    # 测试对话
    test_cases = [
        ("你好，我想买一条适合约会的裙子", "U001"),
        ("这个口红和我之前买的碎花裙配吗？", "U001"),
        ("现在有什么优惠活动？", "U001"),
        ("推荐一款蓝牙耳机", "U002"),
    ]
    
    for message, user_id in test_cases:
        print(f"\n{'='*60}")
        print(f"👤 用户 [{user_id}]: {message}")
        
        response = await assistant.chat(
            user_id=user_id,
            session_id="quick_test",
            message=message
        )
        
        print(f"🤖 灵犀 [{response.get('agent', '未知')}]:")
        print(f"   {response.get('response', '')}")
        
        if response.get('data'):
            print(f"\n   📊 数据:")
            data = response['data']
            if 'recommended_products' in data:
                for prod in data['recommended_products'][:2]:
                    print(f"      • {prod.get('name', '未知')} - ¥{prod.get('price', 0)}")
    
    print(f"\n{'='*60}")
    print("✅ 测试完成！")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        asyncio.run(quick_test())
    else:
        asyncio.run(main())
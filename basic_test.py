# -*- coding: utf-8 -*-
import sys
import os

# 基础测试
print("测试开始...")

try:
    # 导入模块
    from company import create_new_company
    print("✅ 导入company模块成功")
    
    from market_order import get_market_order_manager
    print("✅ 导入market_order模块成功")
    
    # 创建公司
    company = create_new_company("测试公司", "北京", 100000)
    print("✅ 创建公司成功")
    
    # 获取市场订单管理器
    manager = get_market_order_manager()
    print(f"✅ 获取市场订单管理器成功，订单数量: {len(manager.orders)}")
    
    # 测试序列化
    company_dict = company.to_dict()
    print("✅ 公司to_dict成功")
    
    # 检查市场订单数据
    if "market_orders" in company_dict:
        print("✅ 公司字典包含市场订单数据")
    else:
        print("❌ 公司字典不包含市场订单数据")
    
    print("测试完成!")
    
except Exception as e:
    print(f"❌ 测试失败: {e}")
    import traceback
    traceback.print_exc()
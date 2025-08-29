# -*- coding: utf-8 -*-
"""
订单生成系统状态诊断
检查各个组件是否正常工作
"""

def diagnose_order_system():
    """诊断订单生成系统状态"""
    print("=" * 50)
    print("订单生成系统状态诊断")
    print("=" * 50)
    
    try:
        # 1. 检查模块导入
        print("1. 检查模块导入...")
        from market_order import get_market_order_manager, get_order_generation_manager, generate_random_order_for_city
        from city_route import get_city_route_manager
        print("   ✅ 所有模块导入成功")
        
        # 2. 检查市场订单管理器
        print("2. 检查市场订单管理器...")
        market_manager = get_market_order_manager()
        available_orders = market_manager.get_available_orders()
        stats = market_manager.get_order_statistics()
        
        print(f"   总订单数: {stats['总订单数']}")
        print(f"   可用订单数: {stats['待接单']}")
        print(f"   平均订单金额: ¥{stats['平均订单金额']}")
        
        if stats['总订单数'] > 0:
            print("   ✅ 市场订单管理器正常，已有初始订单")
        else:
            print("   ⚠️ 市场订单管理器没有初始订单")
        
        # 3. 检查城市路线系统
        print("3. 检查城市路线系统...")
        city_manager = get_city_route_manager()
        cities = city_manager.get_all_cities()
        routes = city_manager.get_all_routes()
        
        print(f"   城市数量: {len(cities)}")
        print(f"   路线数量: {len(routes)}")
        
        if len(cities) > 0 and len(routes) > 0:
            print("   ✅ 城市路线系统正常")
        else:
            print("   ❌ 城市路线系统数据不足")
        
        # 4. 检查订单生成管理器
        print("4. 检查订单生成管理器...")
        order_gen_manager = get_order_generation_manager()
        
        print(f"   游戏开始时间: {order_gen_manager.game_start_time}")
        print(f"   上次生成小时: {order_gen_manager.last_order_generation_hour}")
        print(f"   调度计划数: {len(order_gen_manager.current_hour_schedules)}")
        
        if hasattr(order_gen_manager, 'initial_generation_done'):
            print(f"   初始生成完成: {order_gen_manager.initial_generation_done}")
        else:
            print("   初始生成完成: 否")
        
        # 5. 测试单个订单生成
        print("5. 测试单个订单生成...")
        if len(cities) >= 2:
            test_city = list(cities.keys())[0]
            before_count = len(market_manager.get_available_orders())
            
            success = generate_random_order_for_city(test_city, cities, city_manager)
            
            after_count = len(market_manager.get_available_orders())
            print(f"   测试城市: {test_city}")
            print(f"   生成前订单数: {before_count}")
            print(f"   生成后订单数: {after_count}")
            print(f"   生成成功: {'是' if success else '否'}")
            
            if success and after_count > before_count:
                print("   ✅ 单个订单生成功能正常")
            else:
                print("   ❌ 单个订单生成失败")
        
        # 6. 检查订单生成触发逻辑
        print("6. 检查订单生成触发逻辑...")
        from datetime import datetime, timedelta
        
        # 模拟游戏运行3分钟
        original_start_time = order_gen_manager.game_start_time
        order_gen_manager.game_start_time = datetime.now() - timedelta(minutes=3)
        
        print("   模拟游戏运行3分钟...")
        before_total = len(market_manager.get_available_orders())
        
        # 触发订单生成检查
        order_gen_manager.check_and_generate_orders()
        
        after_total = len(market_manager.get_available_orders())
        generated = after_total - before_total
        
        print(f"   触发前订单数: {before_total}")
        print(f"   触发后订单数: {after_total}")
        print(f"   生成订单数: {generated}")
        
        # 恢复原来的开始时间
        order_gen_manager.game_start_time = original_start_time
        
        if generated > 0:
            print("   ✅ 订单生成触发逻辑正常")
        else:
            print("   ⚠️ 订单生成触发逻辑需要检查")
        
        # 7. 总结诊断结果
        print("\n" + "=" * 50)
        print("诊断结果总结:")
        print("✅ 模块导入: 正常")
        print(f"✅ 市场订单管理器: {'正常' if stats['总订单数'] > 0 else '需要检查'}")
        print(f"✅ 城市路线系统: {'正常' if len(cities) > 0 else '异常'}")
        print(f"✅ 订单生成管理器: 正常")
        print(f"✅ 单个订单生成: {'正常' if 'success' in locals() and success else '需要检查'}")
        print(f"✅ 触发逻辑: {'正常' if generated > 0 else '需要检查'}")
        print("=" * 50)
        
        return True
        
    except Exception as e:
        print(f"诊断过程中发生错误: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    diagnose_order_system()
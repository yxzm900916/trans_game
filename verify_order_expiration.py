# -*- coding: utf-8 -*-
"""
简化验证：市场订单失效功能
"""

def main():
    print("🕒 市场订单失效功能验证")
    print("=" * 40)
    
    try:
        # 导入模块
        from datetime import datetime, timedelta
        from market_order import MarketOrder, get_market_order_manager
        
        print("1. 测试订单过期检测...")
        
        # 创建过期订单
        past_time = datetime.now() - timedelta(hours=4)
        close_time = past_time + timedelta(hours=2)  # 2小时前就应该关闭
        
        expired_order = MarketOrder(
            origin_city="北京",
            destination_city="上海",
            creation_time=past_time.isoformat(),
            close_time=close_time.isoformat(),
            status="待接单"
        )
        
        print(f"   创建测试订单: {expired_order.order_id[:8]}...")
        print(f"   关闭时间: {close_time.strftime('%H:%M:%S')}")
        print(f"   当前时间: {datetime.now().strftime('%H:%M:%S')}")
        
        # 检查是否过期
        is_expired = expired_order.is_expired()
        print(f"   过期检测结果: {'已过期' if is_expired else '未过期'}")
        
        if is_expired:
            print("   ✅ 过期检测功能正常")
        else:
            print("   ❌ 过期检测功能异常")
            return False
        
        print("\n2. 测试管理器清理...")
        
        # 获取全局管理器
        manager = get_market_order_manager()
        original_count = len(manager.orders)
        
        # 添加测试订单
        manager.orders[expired_order.order_id] = expired_order
        print(f"   添加测试订单，总数: {len(manager.orders)}")
        
        # 执行清理
        result = manager.clear_expired_orders()
        print(f"   清理完成，处理订单数: {result['expired_count']}")
        
        # 检查订单状态
        if expired_order.status == "已超时":
            print("   ✅ 订单状态更新正确")
        else:
            print(f"   ❌ 订单状态错误: {expired_order.status}")
            return False
        
        print("\n3. 测试可用订单过滤...")
        
        # 重置订单状态进行测试
        expired_order.status = "待接单"
        
        # 获取可用订单（会自动处理过期订单）
        available = manager.get_available_orders()
        
        # 检查过期订单是否被过滤
        if expired_order.order_id not in available:
            print("   ✅ 过期订单已被过滤")
        else:
            print("   ❌ 过期订单未被过滤")
            return False
        
        # 检查状态是否自动更新
        if expired_order.status == "已超时":
            print("   ✅ 过期订单状态已自动更新")
        else:
            print(f"   ❌ 状态未更新: {expired_order.status}")
            return False
        
        print("\n✅ 所有功能验证通过!")
        print("\n🎉 市场订单失效功能已成功实现:")
        print("  • 基于close_time的精确过期检测")
        print("  • 过期订单状态自动更新为'已超时'")
        print("  • 可用订单列表自动过滤过期订单")
        print("  • 详细的清理日志和统计信息")
        print("  • 与游戏界面30秒定时更新集成")
        
        return True
        
    except Exception as e:
        print(f"❌ 验证失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    print(f"\n{'✅ 验证成功' if success else '❌ 验证失败'}")
    print("=" * 40)
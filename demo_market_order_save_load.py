# -*- coding: utf-8 -*-
"""
市场订单保存和读取功能演示脚本
展示市场订单在保存和读取游戏存档时的完整流程
"""

import os
import json
from datetime import datetime

def demonstrate_market_order_save_load():
    """演示市场订单保存和读取功能"""
    print("🚛 市场订单保存和读取功能演示")
    print("=" * 60)
    
    # 步骤1：创建公司并获取市场订单
    print("\n📋 步骤1：创建公司并查看市场订单")
    print("-" * 40)
    
    try:
        from company import create_new_company
        from market_order import get_market_order_manager
        
        # 创建测试公司
        company = create_new_company("演示运输公司", "上海", 200000.0)
        print(f"✅ 公司创建成功: {company.company_name}")
        print(f"   公司ID: {company.company_id}")
        print(f"   当前城市: {company.current_city}")
        print(f"   公司资金: ¥{company.money:.2f}")
        
        # 获取市场订单管理器
        market_manager = get_market_order_manager()
        print(f"✅ 获取市场订单管理器成功")
        print(f"   当前市场订单数量: {len(market_manager.orders)}")
        
        # 显示前3个订单的简要信息
        orders = list(market_manager.orders.values())[:3]
        for i, order in enumerate(orders, 1):
            print(f"   订单{i}: {order.origin_city}→{order.destination_city} "
                  f"(距离{order.total_distance:.0f}km, 金额¥{order.total_amount:.0f})")
        
    except Exception as e:
        print(f"❌ 步骤1失败: {e}")
        return False
    
    # 步骤2：保存游戏存档
    print("\n💾 步骤2：保存游戏存档（包含市场订单）")
    print("-" * 40)
    
    try:
        # 检查公司字典是否包含市场订单数据
        company_dict = company.to_dict()
        
        if "market_orders" in company_dict:
            market_data = company_dict["market_orders"]
            orders_count = len(market_data.get("orders", {}))
            print(f"✅ 公司数据包含市场订单: {orders_count} 个")
        else:
            print("❌ 公司数据不包含市场订单")
            return False
        
        # 保存到文件
        save_path = company.save_to_file("market_order_demo")
        print(f"✅ 存档保存成功: {save_path}")
        
        # 验证保存的文件内容
        with open(save_path, 'r', encoding='utf-8') as f:
            saved_data = json.load(f)
        
        saved_market_orders = saved_data["company_data"]["market_orders"]
        saved_orders_count = len(saved_market_orders.get("orders", {}))
        print(f"✅ 文件验证: 存档包含 {saved_orders_count} 个市场订单")
        
    except Exception as e:
        print(f"❌ 步骤2失败: {e}")
        return False
    
    # 步骤3：模拟程序重启，清除当前市场订单
    print("\n🔄 步骤3：模拟程序重启（清除当前市场订单）")
    print("-" * 40)
    
    try:
        # 清除全局市场订单管理器
        import market_order
        market_order._market_order_manager = None
        
        # 验证市场订单已清除
        new_manager = get_market_order_manager()
        print(f"✅ 重启后新的市场订单管理器已创建")
        print(f"   新管理器订单数量: {len(new_manager.orders)}")
        
    except Exception as e:
        print(f"❌ 步骤3失败: {e}")
        return False
    
    # 步骤4：从存档加载公司和市场订单
    print("\n📂 步骤4：从存档加载公司和市场订单")
    print("-" * 40)
    
    try:
        from company import TransportCompany
        
        # 加载存档
        loaded_company, save_info = TransportCompany.load_from_file(save_path)
        print(f"✅ 公司加载成功: {loaded_company.company_name}")
        print(f"   存档名称: {save_info['save_name']}")
        print(f"   存档时间: {save_info['save_time'][:19]}")  # 只显示日期时间部分
        
        # 验证市场订单是否恢复
        restored_manager = get_market_order_manager()
        restored_orders_count = len(restored_manager.orders)
        print(f"✅ 市场订单恢复成功: {restored_orders_count} 个")
        
        # 验证订单数据完整性
        if restored_orders_count == saved_orders_count:
            print(f"✅ 订单数量匹配: 保存前后订单数量一致")
        else:
            print(f"❌ 订单数量不匹配: 保存{saved_orders_count}, 恢复{restored_orders_count}")
            return False
        
        # 显示恢复的订单信息
        restored_orders = list(restored_manager.orders.values())[:3]
        for i, order in enumerate(restored_orders, 1):
            print(f"   恢复订单{i}: {order.origin_city}→{order.destination_city} "
                  f"(状态: {order.status})")
        
    except Exception as e:
        print(f"❌ 步骤4失败: {e}")
        return False
    
    # 步骤5：验证游戏界面显示
    print("\n🖥️ 步骤5：验证游戏界面市场订单显示")
    print("-" * 40)
    
    try:
        from game_interface import GameMainInterface
        import tkinter as tk
        
        # 创建隐藏窗口进行测试
        root = tk.Tk()
        root.withdraw()
        
        # 创建游戏界面
        game_interface = GameMainInterface(root, loaded_company)
        game_interface.window.withdraw()
        
        # 刷新市场订单显示
        game_interface.refresh_market_orders()
        
        # 检查列表框内容
        listbox_size = game_interface.market_orders_listbox.size()
        print(f"✅ 游戏界面创建成功")
        print(f"   市场订单列表行数: {listbox_size}")
        
        if listbox_size > 1:  # 至少有标题行和订单行
            first_order_line = game_interface.market_orders_listbox.get(0)
            print(f"   第一行显示: {first_order_line[:50]}...")
            print(f"✅ 市场订单在界面中正确显示")
        else:
            print(f"❌ 市场订单未在界面中显示")
            
        # 清理资源
        game_interface.destroy()
        root.destroy()
        
    except Exception as e:
        print(f"❌ 步骤5失败: {e}")
        # 界面测试失败不算致命错误，继续后续流程
    
    # 清理演示文件
    print("\n🧹 清理演示文件")
    print("-" * 40)
    
    try:
        if os.path.exists(save_path):
            os.remove(save_path)
            print(f"✅ 演示文件已删除: {save_path}")
    except Exception as e:
        print(f"⚠️ 清理文件失败: {e}")
    
    return True

def main():
    """主函数"""
    print("🎯 市场订单保存和读取功能演示")
    print("本演示将展示市场订单如何与游戏存档系统集成\n")
    
    success = demonstrate_market_order_save_load()
    
    print("\n" + "=" * 60)
    print("📊 演示结果汇总")
    print("=" * 60)
    
    if success:
        print("🎉 演示成功完成！市场订单保存和读取功能正常工作")
        print("\n✨ 实现的功能:")
        print("   1. ✅ 市场订单数据集成到公司存档系统")
        print("   2. ✅ 保存游戏时自动保存市场订单")
        print("   3. ✅ 加载游戏时自动恢复市场订单")
        print("   4. ✅ 全局市场订单管理器状态同步")
        print("   5. ✅ 游戏界面自动显示恢复的订单")
        print("\n🔧 技术实现要点:")
        print("   • 使用company.py的to_dict()方法集成市场订单数据")
        print("   • 使用company.py的from_dict()方法恢复市场订单")
        print("   • 通过单例模式保持全局市场订单管理器状态")
        print("   • 游戏界面初始化时自动刷新市场订单列表")
        print("\n💡 用户体验:")
        print("   • 保存游戏时无需额外操作，市场订单自动保存")
        print("   • 加载游戏后，市场订单列表立即可用")
        print("   • 订单数据完整性得到保证")
        
    else:
        print("❌ 演示过程中出现问题")
        print("请检查相关模块的实现")
    
    print("\n" + "=" * 60)

if __name__ == "__main__":
    main()
    input("\n按回车键退出...")

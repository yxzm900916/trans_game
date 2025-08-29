# -*- coding: utf-8 -*-
"""
疯狂运输 - 路线生成脚本
基于现有城市数据生成完整的路线网络

@author: PRO
"""

import sys
import os

# 确保可以导入city_route模块
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from city_route import get_city_route_manager

def main():
    """
    主函数：生成完整的路线数据
    """
    print("=" * 60)
    print("疯狂运输游戏 - 路线生成器")
    print("=" * 60)
    
    try:
        # 获取城市路线管理器
        manager = get_city_route_manager()
        
        # 获取系统信息
        info = manager.get_system_info()
        print(f"当前系统状态:")
        print(f"  城市数量: {info['cities_count']}")
        print(f"  现有路线数量: {info['routes_count']}")
        print(f"  系统版本: {info['version']}")
        print()
        
        # 显示城市列表
        cities = manager.get_all_cities()
        print(f"已加载的城市列表 ({len(cities)} 个):")
        regions = {}
        for city_name, city_info in cities.items():
            region = city_info.get('region', '未知')
            if region not in regions:
                regions[region] = []
            regions[region].append(city_name)
        
        for region, city_list in regions.items():
            print(f"  {region}: {', '.join(city_list)}")
        print()
        
        # 确认是否开始生成路线
        user_input = input("是否开始生成路线数据？这将重新生成所有路线。(y/N): ")
        if user_input.lower() not in ['y', 'yes', 'Y', 'YES']:
            print("操作已取消。")
            return
        
        print()
        print("开始生成路线数据...")
        print("-" * 40)
        
        # 生成并保存路线数据
        success = manager.generate_and_save_all_routes()
        
        if success:
            # 重新获取系统信息
            new_info = manager.get_system_info()
            print()
            print("=" * 60)
            print("路线生成完成！")
            print("=" * 60)
            print(f"生成结果:")
            print(f"  总路线数量: {new_info['routes_count']}")
            print(f"  数据文件: data/routes.json")
            print()
            
            # 显示一些统计信息
            routes = manager.get_all_routes()
            if routes:
                # 统计难度分布
                difficulties = [route['difficulty'] for route in routes.values()]
                easy_count = sum(1 for d in difficulties if d < 0.4)
                medium_count = sum(1 for d in difficulties if 0.4 <= d < 0.7)
                hard_count = sum(1 for d in difficulties if d >= 0.7)
                
                print("路线难度分布:")
                print(f"  简单 (< 0.4): {easy_count} 条")
                print(f"  中等 (0.4-0.7): {medium_count} 条")
                print(f"  困难 (>= 0.7): {hard_count} 条")
                print()
                
                # 统计距离分布
                distances = [route['distance'] for route in routes.values()]
                short_count = sum(1 for d in distances if d < 500)
                medium_distance_count = sum(1 for d in distances if 500 <= d < 1500)
                long_count = sum(1 for d in distances if d >= 1500)
                
                print("路线距离分布:")
                print(f"  短途 (< 500km): {short_count} 条")
                print(f"  中途 (500-1500km): {medium_distance_count} 条")
                print(f"  长途 (>= 1500km): {long_count} 条")
                print()
                
                # 显示几个示例路线
                print("示例路线:")
                sample_routes = list(routes.items())[:5]
                for route_key, route_info in sample_routes:
                    print(f"  {route_info['origin']} → {route_info['destination']}")
                    print(f"    距离: {route_info['distance']}km, 难度: {route_info['difficulty']:.2f}, 路线ID: {route_info['route_id']}")
            
            print()
            print("路线生成任务完成！")
            
        else:
            print()
            print("路线生成失败，请检查错误信息。")
            return 1
            
    except Exception as e:
        print(f"发生错误: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
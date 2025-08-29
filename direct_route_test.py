# -*- coding: utf-8 -*-
"""直接路线生成测试"""

import sys
import os
import json

def test_route_generation():
    try:
        # 导入模块
        from city_route import CityRouteManager
        
        print("初始化城市路线管理器...")
        manager = CityRouteManager()
        
        # 获取城市数据
        cities = manager.get_all_cities()
        print(f"加载了 {len(cities)} 个城市")
        
        # 显示前几个城市
        city_names = list(cities.keys())[:5]
        print(f"前5个城市: {', '.join(city_names)}")
        
        # 测试距离计算
        route_manager = manager.route_manager
        city1 = cities["北京"]
        city2 = cities["上海"]
        
        distance = route_manager.calculate_distance(
            city1['coordinates'], 
            city2['coordinates']
        )
        print(f"北京到上海距离: {distance:.1f} 公里")
        
        # 测试路线生成
        print("\n开始生成路线...")
        success = manager.generate_and_save_all_routes()
        
        if success:
            print("路线生成成功！")
            
            # 检查文件是否存在
            if os.path.exists("data/routes.json"):
                print("routes.json 文件已创建")
                
                # 读取并显示文件信息
                with open("data/routes.json", 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    print(f"文件中包含 {data.get('total_routes', 0)} 条路线")
                    
                    # 显示第一条路线
                    routes = data.get('routes', {})
                    if routes:
                        first_route_key = list(routes.keys())[0]
                        first_route = routes[first_route_key]
                        print(f"\n第一条路线示例:")
                        print(f"  {first_route['origin']} → {first_route['destination']}")
                        print(f"  距离: {first_route['distance']}km")
                        print(f"  难度: {first_route['difficulty']}")
                        print(f"  路线ID: {first_route['route_id']}")
            else:
                print("错误：routes.json 文件未创建")
        else:
            print("路线生成失败")
            
    except Exception as e:
        print(f"发生错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_route_generation()
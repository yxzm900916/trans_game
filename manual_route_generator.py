# -*- coding: utf-8 -*-
"""手动路线生成脚本"""

import json
import os
import uuid
import math
import random
from datetime import datetime

def generate_route_id():
    """生成16位路线ID"""
    route_uuid = str(uuid.uuid4()).replace('-', '')[:16]
    route_id = ''.join([c if c.isdigit() else str(ord(c) % 10) for c in route_uuid])
    return '80' + route_id[2:16].zfill(14)

def calculate_distance(city1_coords, city2_coords):
    """计算城市间距离（公里）"""
    lat1, lng1 = math.radians(city1_coords['lat']), math.radians(city1_coords['lng'])
    lat2, lng2 = math.radians(city2_coords['lat']), math.radians(city2_coords['lng'])
    
    dlat = lat2 - lat1
    dlng = lng2 - lng1
    
    # Haversine公式
    a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlng/2)**2
    c = 2 * math.asin(math.sqrt(a))
    
    # 地球半径（公里）
    r = 6371
    distance = r * c
    # 道路距离通常比直线距离长1.3倍
    return distance * 1.3

def calculate_difficulty(distance, region1, region2):
    """计算路线难度"""
    # 基础难度（根据距离）
    if distance < 200:
        base_difficulty = 0.2
    elif distance < 500:
        base_difficulty = 0.4
    elif distance < 1000:
        base_difficulty = 0.6
    elif distance < 1500:
        base_difficulty = 0.7
    else:
        base_difficulty = 0.9
    
    # 地区难度调整
    mountain_regions = ['西南', '西北']
    if region1 in mountain_regions or region2 in mountain_regions:
        base_difficulty += 0.1
    
    # 跨大区难度调整
    if region1 != region2:
        base_difficulty += 0.05
    
    return min(0.95, max(0.05, base_difficulty))

def get_nearest_cities(target_city_info, all_cities, count=5):
    """获取最近的城市"""
    target_coords = target_city_info['coordinates']
    distances = []
    
    for city_name, city_info in all_cities.items():
        if city_name != target_city_info['name']:
            distance = calculate_distance(target_coords, city_info['coordinates'])
            distances.append((distance, city_name, city_info))
    
    # 按距离排序
    distances.sort(key=lambda x: x[0])
    return [(city_name, city_info) for _, city_name, city_info in distances[:count]]

def generate_single_route(origin_city, destination_city):
    """生成单条路线"""
    # 计算距离
    distance = calculate_distance(
        origin_city['coordinates'], 
        destination_city['coordinates']
    )
    
    # 计算难度
    difficulty = calculate_difficulty(
        distance, 
        origin_city['region'], 
        destination_city['region']
    )
    
    # 计算时间
    base_speed = 80  # 基础速度（公里/小时）
    speed_factor = 1.0 - (difficulty * 0.3)  # 难度越高速度越慢
    duration = distance / (base_speed * speed_factor)
    
    # 计算过路费
    toll_fee = max(20, distance * 0.4 + random.uniform(-50, 50))
    
    # 燃油成本
    fuel_cost_per_km = 0.6 + (difficulty * 0.3)
    
    # 道路类型
    if distance > 500:
        road_type = "高速公路"
    elif distance > 200:
        road_type = "国道公路"
    else:
        road_type = "省道公路"
    
    return {
        "route_id": generate_route_id(),
        "origin_city_id": origin_city['city_id'],
        "destination_city_id": destination_city['city_id'],
        "origin": origin_city['name'],
        "destination": destination_city['name'],
        "distance": round(distance, 1),
        "duration": round(duration, 1),
        "toll_fee": round(toll_fee, 0),
        "fuel_cost_per_km": round(fuel_cost_per_km, 2),
        "difficulty": round(difficulty, 2),
        "road_type": road_type,
        "description": f"{origin_city['name']}到{destination_city['name']}的{road_type}路线"
    }

def main():
    print("开始生成路线数据...")
    
    # 加载城市数据
    try:
        with open("data/cities.json", 'r', encoding='utf-8') as f:
            cities_data = json.load(f)
        
        cities = cities_data['cities']
        print(f"加载了 {len(cities)} 个城市")
    except Exception as e:
        print(f"加载城市数据失败: {e}")
        return
    
    # 生成路线
    generated_routes = {}
    route_pairs = set()  # 避免重复
    
    for city_name, city_info in cities.items():
        print(f"正在为 {city_name} 生成路线...")
        
        # 获取最近5个城市
        nearest_cities = get_nearest_cities(city_info, cities, 5)
        
        # 获取随机15个城市
        remaining_cities = [(name, info) for name, info in cities.items() 
                          if name != city_name and name not in [nc[0] for nc in nearest_cities]]
        
        random_count = min(15, len(remaining_cities))
        random_cities = random.sample(remaining_cities, random_count) if remaining_cities else []
        
        # 合并目标城市列表
        target_cities = nearest_cities + random_cities
        
        # 为每个目标城市生成路线
        for target_name, target_info in target_cities:
            # 检查重复
            pair1 = (city_info['city_id'], target_info['city_id'])
            pair2 = (target_info['city_id'], city_info['city_id'])
            
            if pair1 not in route_pairs and pair2 not in route_pairs:
                # 生成路线
                route = generate_single_route(city_info, target_info)
                route_key = f"{city_info['city_id']}-{target_info['city_id']}"
                generated_routes[route_key] = route
                
                # 记录路线对
                route_pairs.add(pair1)
    
    print(f"路线生成完成，共生成 {len(generated_routes)} 条路线")
    
    # 保存到文件
    try:
        if not os.path.exists('data'):
            os.makedirs('data')
        
        save_data = {
            "version": "1.0",
            "description": "疯狂运输游戏路线数据库",
            "last_updated": datetime.now().isoformat(),
            "total_routes": len(generated_routes),
            "routes": generated_routes
        }
        
        with open("data/routes.json", 'w', encoding='utf-8') as f:
            json.dump(save_data, f, ensure_ascii=False, indent=2)
        
        print(f"成功保存 {len(generated_routes)} 条路线数据到 data/routes.json")
        
        # 显示统计信息
        difficulties = [route['difficulty'] for route in generated_routes.values()]
        easy_count = sum(1 for d in difficulties if d < 0.4)
        medium_count = sum(1 for d in difficulties if 0.4 <= d < 0.7)
        hard_count = sum(1 for d in difficulties if d >= 0.7)
        
        print(f"\n路线难度分布:")
        print(f"  简单 (< 0.4): {easy_count} 条")
        print(f"  中等 (0.4-0.7): {medium_count} 条")
        print(f"  困难 (>= 0.7): {hard_count} 条")
        
        # 显示示例路线
        print(f"\n前5条路线示例:")
        sample_routes = list(generated_routes.items())[:5]
        for route_key, route_info in sample_routes:
            print(f"  {route_info['origin']} → {route_info['destination']}")
            print(f"    距离: {route_info['distance']}km, 难度: {route_info['difficulty']:.2f}")
            print(f"    路线ID: {route_info['route_id']}")
            print()
        
    except Exception as e:
        print(f"保存路线数据失败: {e}")

if __name__ == "__main__":
    main()
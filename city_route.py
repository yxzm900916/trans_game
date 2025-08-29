# -*- coding: utf-8 -*-
"""
疯狂运输 - 城市和路线信息管理模块
管理游戏中的城市信息和运输路线数据

@author: PRO
"""

import json
import os
import uuid
from datetime import datetime

class CityManager:
    """城市管理类，负责管理游戏中的城市信息"""
    
    def __init__(self):
        """初始化城市管理器"""
        self.cities = {}  # 城市数据字典，key为城市名称
        self.created_time = datetime.now().isoformat()
        self.version = "1.0"
        
        # 自动加载城市数据
        self.load_cities_data()
    
    def load_cities_data(self):
        """
        加载城市数据
        
        优先级：
        1. 从data/cities.json文件加载
        2. 如果文件不存在，使用默认城市数据
        """
        try:
            cities_file = "data/cities.json"
            
            if os.path.exists(cities_file):
                with open(cities_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                # 验证数据格式
                if isinstance(data, dict) and 'cities' in data:
                    self.cities = data['cities']
                    print(f"成功加载 {len(self.cities)} 个城市信息")
                else:
                    print("城市数据文件格式错误，使用默认数据")
                    self._load_default_cities()
            else:
                print("城市数据文件不存在，使用默认数据")
                self._load_default_cities()
                
        except Exception as e:
            print(f"加载城市数据失败: {e}")
            self._load_default_cities()
    
    def _load_default_cities(self):
        """加载默认城市数据，作为备用数据"""
        # 注意：此方法仅作为备用，实际数据应从data/cities.json加载
        self.cities = {
            "北京": {
                "city_id": "1100000000000000",
                "name": "北京",
                "region": "华北",
                "economic_level": "特大城市",
                "description": "中华人民共和国首都，全国政治、文化中心",
                "coordinates": {"lat": 39.9042, "lng": 116.4074}
            },
            "上海": {
                "city_id": "3100000000000000",
                "name": "上海",
                "region": "华东",
                "economic_level": "特大城市",
                "description": "中国经济、金融、贸易、航运中心",
                "coordinates": {"lat": 31.2304, "lng": 121.4737}
            },
            "广州": {
                "city_id": "4401000000000000",
                "name": "广州",
                "region": "华南",
                "economic_level": "特大城市",
                "description": "华南地区经济、文化中心",
                "coordinates": {"lat": 23.1291, "lng": 113.2644}
            },
            "深圳": {
                "city_id": "4403000000000000",
                "name": "深圳",
                "region": "华南",
                "economic_level": "特大城市",
                "description": "中国改革开放的窗口，科技创新中心",
                "coordinates": {"lat": 22.5431, "lng": 114.0579}
            }
        }
        print(f"加载备用城市数据: {len(self.cities)} 个城市")
    
    def get_city_info(self, city_name):
        """
        获取城市信息
        
        Args:
            city_name (str): 城市名称
            
        Returns:
            dict: 城市信息字典，如果城市不存在返回None
        """
        return self.cities.get(city_name)
    
    def get_all_cities(self):
        """
        获取所有城市信息
        
        Returns:
            dict: 所有城市信息字典
        """
        return self.cities.copy()
    
    def get_cities_by_region(self, region):
        """
        根据地区获取城市列表
        
        Args:
            region (str): 地区名称
            
        Returns:
            list: 该地区的城市列表
        """
        return [city for city in self.cities.values() if city.get('region') == region]
    
    def get_city_names(self):
        """
        获取所有城市名称列表
        
        Returns:
            list: 城市名称列表
        """
        return list(self.cities.keys())
    
    def get_city_by_id(self, city_id):
        """
        根据城市ID获取城市信息
        
        Args:
            city_id (str): 16位城市ID
            
        Returns:
            dict: 城市信息字典，如果城市不存在返回none
        """
        for city in self.cities.values():
            if city.get('city_id') == city_id:
                return city
        return None
    
    def validate_city_id(self, city_id):
        """
        验证城市ID的有效性
        
        Args:
            city_id (str): 城市ID
            
        Returns:
            bool: ID是否有效
        """
        if not city_id or len(city_id) != 16 or not city_id.isdigit():
            return False
        return self.get_city_by_id(city_id) is not None

class RouteManager:
    """路线管理类，负责管理城市间的运输路线"""
    
    def __init__(self):
        """初始化路线管理器"""
        self.routes = {}  # 路线数据字典，key为"起点-终点"格式
        self.created_time = datetime.now().isoformat()
        self.version = "1.0"
        
        # 自动加载路线数据
        self.load_routes_data()
    
    def load_routes_data(self):
        """
        加载路线数据
        
        优先级：
        1. 从data/routes.json文件加载
        2. 如果文件不存在，使用默认路线数据
        """
        try:
            routes_file = "data/routes.json"
            
            if os.path.exists(routes_file):
                with open(routes_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                # 验证数据格式
                if isinstance(data, dict) and 'routes' in data:
                    self.routes = data['routes']
                    print(f"成功加载 {len(self.routes)} 条路线信息")
                else:
                    print("路线数据文件格式错误，使用默认数据")
                    self._load_default_routes()
            else:
                print("路线数据文件不存在，使用默认数据")
                self._load_default_routes()
                
        except Exception as e:
            print(f"加载路线数据失败: {e}")
            self._load_default_routes()
    
    def _load_default_routes(self):
        """加载默认路线数据，作为备用数据"""
        # 注意：此方法仅作为备用，实际数据应从data/routes.json加载
        self.routes = {
            "1100000000000000-3100000000000000": {
                "route_id": "8001100310000001",
                "origin_city_id": "1100000000000000",
                "destination_city_id": "3100000000000000",
                "origin": "北京",
                "destination": "上海",
                "distance": 1213,
                "duration": 12.5,
                "toll_fee": 580,
                "fuel_cost_per_km": 0.6,
                "difficulty": 0.6,  # 0-1数字，中等难度
                "road_type": "高速公路",
                "description": "京沪高速，全程高速公路"
            },
            "1100000000000000-4401000000000000": {
                "route_id": "8001100440100002",
                "origin_city_id": "1100000000000000",
                "destination_city_id": "4401000000000000",
                "origin": "北京",
                "destination": "广州",
                "distance": 2298,
                "duration": 23.0,
                "toll_fee": 1050,
                "fuel_cost_per_km": 0.6,
                "difficulty": 0.8,  # 困难
                "road_type": "高速公路",
                "description": "京港澳高速，路程较长"
            }
        }
        print(f"加载备用路线数据: {len(self.routes)} 条路线")
    
    def get_route_info(self, origin, destination):
        """
        获取路线信息
        
        Args:
            origin (str): 起点城市
            destination (str): 终点城市
            
        Returns:
            dict: 路线信息字典，如果路线不存在返回None
        """
        route_key = f"{origin}-{destination}"
        return self.routes.get(route_key)
    
    def get_all_routes(self):
        """
        获取所有路线信息
        
        Returns:
            dict: 所有路线信息字典
        """
        return self.routes.copy()
    
    def get_routes_from_city(self, city_name):
        """
        获取从指定城市出发的所有路线
        
        Args:
            city_name (str): 城市名称
            
        Returns:
            dict: 从该城市出发的路线字典
        """
        return {key: route for key, route in self.routes.items() 
                if route.get('origin') == city_name}
    
    def get_routes_to_city(self, city_name):
        """
        获取到达指定城市的所有路线
        
        Args:
            city_name (str): 城市名称
            
        Returns:
            dict: 到达该城市的路线字典
        """
        return {key: route for key, route in self.routes.items() 
                if route.get('destination') == city_name}
    
    def generate_route_id(self):
        """
        生成新16位路线ID
        
        Returns:
            str: 16位数字字符串
        """
        route_uuid = str(uuid.uuid4()).replace('-', '')[:16]
        route_id = ''.join([c if c.isdigit() else str(ord(c) % 10) for c in route_uuid])
        # 路线ID以80开头区分于城市ID
        return '80' + route_id[2:16].zfill(14)
    
    def calculate_distance(self, city1_coords, city2_coords):
        """
        计算两个城市间的直线距离（公里）
        
        Args:
            city1_coords (dict): 城市1的坐标 {"lat": 纬度, "lng": 经度}
            city2_coords (dict): 城市2的坐标
            
        Returns:
            float: 距离（公里）
        """
        import math
        
        lat1, lng1 = math.radians(city1_coords['lat']), math.radians(city1_coords['lng'])
        lat2, lng2 = math.radians(city2_coords['lat']), math.radians(city2_coords['lng'])
        
        dlat = lat2 - lat1
        dlng = lng2 - lng1
        
        # 使用Haversine公式计算球面距离
        a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlng/2)**2
        c = 2 * math.asin(math.sqrt(a))
        
        # 地球半径（公里）
        r = 6371
        
        distance = r * c
        # 道路距离通常比直线距离长1.2-1.5倍
        return distance * 1.3
    
    def calculate_difficulty(self, distance, region1, region2):
        """
        根据距离和地区计算路线难度
        
        Args:
            distance (float): 距离（公里）
            region1 (str): 起点地区
            region2 (str): 终点地区
            
        Returns:
            float: 难度值（0-1）
        """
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
        
        # 跨大区雾雾度调整
        if region1 != region2:
            base_difficulty += 0.05
        
        return min(0.95, max(0.05, base_difficulty))
    
    def get_nearest_cities(self, target_city_info, all_cities, count=5):
        """
        获取最近的城市
        
        Args:
            target_city_info (dict): 目标城市信息
            all_cities (dict): 所有城市信息
            count (int): 返回数量
            
        Returns:
            list: 最近的城市列表
        """
        target_coords = target_city_info['coordinates']
        distances = []
        
        for city_name, city_info in all_cities.items():
            if city_name != target_city_info['name']:
                distance = self.calculate_distance(target_coords, city_info['coordinates'])
                distances.append((distance, city_name, city_info))
        
        # 按距离排序并返回最近的城市
        distances.sort(key=lambda x: x[0])
        return [(city_name, city_info) for _, city_name, city_info in distances[:count]]
    
    def generate_routes_for_all_cities(self, cities_data):
        """
        为所有城市生成路线（每个城市与最近5个 + 随机15个）
        
        Args:
            cities_data (dict): 所有城市数据
            
        Returns:
            dict: 生成的路线数据
        """
        import random
        
        generated_routes = {}
        route_pairs = set()  # 用于记录已存在的路线对，避免重复
        
        print(f"开始为 {len(cities_data)} 个城市生成路线...")
        
        for city_name, city_info in cities_data.items():
            print(f"正在为 {city_name} 生成路线...")
            
            # 获取最近5个城市
            nearest_cities = self.get_nearest_cities(city_info, cities_data, 5)
            
            # 获取随机15个城市（排除已选的最近城市）
            remaining_cities = [(name, info) for name, info in cities_data.items() 
                              if name != city_name and name not in [nc[0] for nc in nearest_cities]]
            
            random_count = min(15, len(remaining_cities))
            random_cities = random.sample(remaining_cities, random_count) if remaining_cities else []
            
            # 合并目标城市列表
            target_cities = nearest_cities + random_cities
            
            # 为每个目标城市生成路线
            for target_name, target_info in target_cities:
                # 检查是否已存在相同的路线对（双向）
                pair1 = (city_info['city_id'], target_info['city_id'])
                pair2 = (target_info['city_id'], city_info['city_id'])
                
                if pair1 not in route_pairs and pair2 not in route_pairs:
                    # 生成路线
                    route = self.generate_single_route(city_info, target_info)
                    route_key = f"{city_info['city_id']}-{target_info['city_id']}"
                    generated_routes[route_key] = route
                    
                    # 记录路线对
                    route_pairs.add(pair1)
        
        print(f"路线生成完成，共生成 {len(generated_routes)} 条路线")
        return generated_routes
    
    def generate_single_route(self, origin_city, destination_city):
        """
        生成单条路线
        
        Args:
            origin_city (dict): 起点城市信息
            destination_city (dict): 终点城市信息
            
        Returns:
            dict: 路线信息
        """
        import random
        
        # 计算距离
        distance = self.calculate_distance(
            origin_city['coordinates'], 
            destination_city['coordinates']
        )
        
        # 计算难度
        difficulty = self.calculate_difficulty(
            distance, 
            origin_city['region'], 
            destination_city['region']
        )
        
        # 计算时间（根据距离和难度）
        base_speed = 80  # 基础速度（公里/小时）
        speed_factor = 1.0 - (difficulty * 0.3)  # 难度越高速度越慢
        duration = distance / (base_speed * speed_factor)
        
        # 计算过路费（根据距离）
        toll_fee = max(20, distance * 0.4 + random.uniform(-50, 50))
        
        # 燃油成本
        fuel_cost_per_km = 0.6 + (difficulty * 0.3)  # 难度越高油耗越高
        
        # 道路类型
        if distance > 500:
            road_type = "高速公路"
        elif distance > 200:
            road_type = "国道公路"
        else:
            road_type = "省道公路"
        
        return {
            "route_id": self.generate_route_id(),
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
        
    def save_routes_data(self, routes_data):
        """
        保存路线数据到文件
            
        Args:
            routes_data (dict): 路线数据字典
                
        Returns:
            bool: 保存是否成功
        """
        try:
            # 确保data目录存在
            if not os.path.exists('data'):
                os.makedirs('data')
                
            # 准备保存的数据结构
            save_data = {
                "version": "1.0",
                "description": "疯狂运输游戏路线数据库",
                "last_updated": datetime.now().isoformat(),
                "total_routes": len(routes_data),
                "routes": routes_data
            }
                
            # 保存到文件
            routes_file = "data/routes.json"
            with open(routes_file, 'w', encoding='utf-8') as f:
                json.dump(save_data, f, ensure_ascii=False, indent=2)
                
            print(f"成功保存 {len(routes_data)} 条路线数据到 {routes_file}")
            return True
                
        except Exception as e:
            print(f"保存路线数据失败: {e}")
            return False
        
    def generate_and_save_all_routes(self, cities_data):
        """
        生成并保存所有路线数据
            
        Args:
            cities_data (dict): 城市数据
                
        Returns:
            bool: 生成和保存是否成功
        """
        try:
            print("开始生成路线数据...")
                
            # 生成路线
            generated_routes = self.generate_routes_for_all_cities(cities_data)
                
            # 更新当前路线数据
            self.routes = generated_routes
                
            # 保存到文件
            success = self.save_routes_data(generated_routes)
                
            if success:
                print(f"路线生成和保存完成！共生成 {len(generated_routes)} 条路线")
                
            return success
                
        except Exception as e:
            print(f"生成和保存路线数据失败: {e}")
            return False
    
    def calculate_transport_cost(self, origin, destination, vehicle_fuel_consumption=0.12):
        """
        计算运输成本
        
        Args:
            origin (str): 起点城市
            destination (str): 终点城市
            vehicle_fuel_consumption (float): 车辆油耗（升/公里）
            
        Returns:
            dict: 运输成本详情，包括油费、过路费、总成本等
        """
        route = self.get_route_info(origin, destination)
        if not route:
            return None
        
        distance = route.get('distance', 0)
        toll_fee = route.get('toll_fee', 0)
        fuel_cost_per_km = route.get('fuel_cost_per_km', 0.6)
        
        # 计算燃油费用（基于车辆油耗）
        fuel_cost = distance * vehicle_fuel_consumption * fuel_cost_per_km
        
        # 总成本
        total_cost = fuel_cost + toll_fee
        
        return {
            "distance": distance,
            "fuel_cost": fuel_cost,
            "toll_fee": toll_fee,
            "total_cost": total_cost,
            "duration": route.get('duration', 0),
            "difficulty": route.get('difficulty', '未知')
        }

class CityRouteManager:
    """城市路线综合管理类，整合城市和路线管理功能"""
    
    def __init__(self):
        """初始化城市路线管理器"""
        self.city_manager = CityManager()
        self.route_manager = RouteManager()
        self.created_time = datetime.now().isoformat()
        self.version = "1.0"
        
        print("城市路线管理系统初始化完成")
    
    def get_city_info(self, city_name):
        """获取城市信息（代理方法）"""
        return self.city_manager.get_city_info(city_name)
    
    def get_route_info(self, origin, destination):
        """获取路线信息（代理方法）"""
        return self.route_manager.get_route_info(origin, destination)
    
    def get_all_cities(self):
        """获取所有城市信息（代理方法）"""
        return self.city_manager.get_all_cities()
    
    def get_all_routes(self):
        """获取所有路线信息（代理方法）"""
        return self.route_manager.get_all_routes()
    
    def get_city_names(self):
        """获取所有城市名称列表（代理方法）"""
        return self.city_manager.get_city_names()
    
    def calculate_transport_cost(self, origin, destination, vehicle_fuel_consumption=0.12):
        """计算运输成本（代理方法）"""
        return self.route_manager.calculate_transport_cost(origin, destination, vehicle_fuel_consumption)
    
    def generate_and_save_all_routes(self):
        """
        生成并保存所有路线数据（代理方法）
        
        Returns:
            bool: 生成和保存是否成功
        """
        cities_data = self.city_manager.get_all_cities()
        return self.route_manager.generate_and_save_all_routes(cities_data)
    
    def get_system_info(self):
        """
        获取系统信息
        
        Returns:
            dict: 系统信息字典
        """
        return {
            "cities_count": len(self.city_manager.cities),
            "routes_count": len(self.route_manager.routes),
            "version": self.version,
            "created_time": self.created_time,
            "city_manager_version": self.city_manager.version,
            "route_manager_version": self.route_manager.version
        }

# 全局单例实例（遵循项目规范）
_city_route_manager = None

def get_city_route_manager():
    """
    获取城市路线管理器单例
    
    Returns:
        CityRouteManager: 城市路线管理器实例
    """
    global _city_route_manager
    if _city_route_manager is None:
        _city_route_manager = CityRouteManager()
    return _city_route_manager

def reload_city_route_data():
    """
    重新加载城市路线数据
    
    Returns:
        bool: 重新加载是否成功
    """
    global _city_route_manager
    try:
        _city_route_manager = CityRouteManager()
        return True
    except Exception as e:
        print(f"重新加载城市路线数据失败: {e}")
        return False

# 便捷函数（遵循模块化设计规范）
def get_city_info(city_name):
    """获取城市信息的便捷函数"""
    manager = get_city_route_manager()
    return manager.get_city_info(city_name)

def get_route_info(origin, destination):
    """获取路线信息的便捷函数"""
    manager = get_city_route_manager()
    return manager.get_route_info(origin, destination)

def get_all_cities():
    """获取所有城市信息的便捷函数"""
    manager = get_city_route_manager()
    return manager.get_all_cities()

def get_city_names():
    """获取所有城市名称的便捷函数"""
    manager = get_city_route_manager()
    return manager.get_city_names()

def calculate_transport_cost(origin, destination, vehicle_fuel_consumption=0.12):
    """计算运输成本的便捷函数"""
    manager = get_city_route_manager()
    return manager.calculate_transport_cost(origin, destination, vehicle_fuel_consumption)

def get_city_by_id(city_id):
    """根据城市ID获取城市信息的便捷函数"""
    manager = get_city_route_manager()
    return manager.city_manager.get_city_by_id(city_id)

def validate_city_id(city_id):
    """验证城市ID的便捷函数"""
    manager = get_city_route_manager()
    return manager.city_manager.validate_city_id(city_id)

def generate_city_id():
    """
    生成新16位城市ID
    
    Returns:
        str: 16位数字字符串
    """
    city_uuid = str(uuid.uuid4()).replace('-', '')[:16]
    city_id = ''.join([c if c.isdigit() else str(ord(c) % 10) for c in city_uuid])
    return city_id[:16].zfill(16)

# 模块初始化函数
def initialize_city_route_system():
    """
    初始化城市路线系统
    
    Returns:
        bool: 初始化是否成功
    """
    try:
        manager = get_city_route_manager()
        info = manager.get_system_info()
        print("=" * 50)
        print("城市路线系统初始化完成")
        print(f"城市数量: {info['cities_count']}")
        print(f"路线数量: {info['routes_count']}")
        print(f"系统版本: {info['version']}")
        print("=" * 50)
        return True
    except Exception as e:
        print(f"城市路线系统初始化失败: {e}")
        return False

# 测试函数
if __name__ == "__main__":
    # 测试模块功能
    print("测试城市路线管理模块...")
    
    # 初始化系统
    success = initialize_city_route_system()
    if not success:
        print("系统初始化失败")
        exit(1)
    
    # 测试城市信息
    print("\n测试城市信息:")
    city_info = get_city_info("北京")
    if city_info:
        print(f"城市: {city_info['name']}")
        print(f"地区: {city_info['region']}")
        print(f"人口: {city_info['population']} 万")
        print(f"经济等级: {city_info['economic_level']}")
    
    # 测试路线信息
    print("\n测试路线信息:")
    route_info = get_route_info("北京", "上海")
    if route_info:
        print(f"路线: {route_info['origin']} → {route_info['destination']}")
        print(f"距离: {route_info['distance']} 公里")
        print(f"时长: {route_info['duration']} 小时")
        print(f"过路费: {route_info['toll_fee']} 元")
    
    # 测试成本计算
    print("\n测试成本计算:")
    cost_info = calculate_transport_cost("北京", "上海", 0.15)
    if cost_info:
        print(f"燃油费: {cost_info['fuel_cost']:.2f} 元")
        print(f"过路费: {cost_info['toll_fee']:.2f} 元")
        print(f"总成本: {cost_info['total_cost']:.2f} 元")
    
    print("\n模块测试完成!")
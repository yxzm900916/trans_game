# -*- coding: utf-8 -*-
"""
疯狂运输 - 市场订单管理模块
管理游戏中的市场订单信息和相关业务逻辑

@author: PRO
"""

import json
import os
import uuid
from datetime import datetime, timedelta
import random

class MarketOrder:
    """市场订单类，管理单个订单的所有信息"""
    
    def __init__(self, order_id=None, origin_city="", destination_city="", 
                 origin_city_id="", destination_city_id="",
                 total_distance=0.0, max_duration_hours=0, total_amount=0.0,
                 amount_per_km=0.0, cancel_penalty=0.0, overtime_penalty_per_km=0.0,
                 creation_time=None, close_time=None, status="待接单",
                 cargo_type="普通货物", cargo_weight_tons=0.0):
        """
        初始化市场订单
        
        Args:
            order_id (str): 订单ID（16位数字）
            origin_city (str): 起始城市
            destination_city (str): 目标城市
            origin_city_id (str): 起始城市ID（16位数字）
            destination_city_id (str): 目标城市ID（16位数字）
            total_distance (float): 订单总距离（公里）
            max_duration_hours (int): 最大允许时长（小时）
            total_amount (float): 订单总金额（元）
            amount_per_km (float): 每公里订单金额（元/公里）
            cancel_penalty (float): 订单取消罚金（元）
            overtime_penalty_per_km (float): 订单超时罚金（元/公里）
            creation_time (str): 订单创建时间
            close_time (str): 订单关闭时间
            status (str): 订单状态
            cargo_type (str): 货物类型
            cargo_weight_tons (float): 货物重量（吨）
        """
        self.order_id = order_id if order_id else self.generate_order_id()
        self.origin_city = origin_city
        self.destination_city = destination_city
        self.origin_city_id = origin_city_id
        self.destination_city_id = destination_city_id
        self.total_distance = float(total_distance)
        self.max_duration_hours = int(max_duration_hours)  # 改为小时单位
        self.total_amount = float(total_amount)
        self.amount_per_km = float(amount_per_km)
        self.cancel_penalty = float(cancel_penalty)
        self.overtime_penalty_per_km = float(overtime_penalty_per_km)
        self.cargo_type = str(cargo_type)  # 新增：货物类型
        self.cargo_weight_tons = float(cargo_weight_tons)  # 新增：货物重量（吨）
        self.creation_time = creation_time if creation_time else datetime.now().isoformat()
        # 设置订单关闭时间为创建时间之后的3小时
        if not close_time:
            creation_dt = datetime.fromisoformat(self.creation_time)
            close_dt = creation_dt + timedelta(hours=3)
            self.close_time = close_dt.isoformat()
        else:
            self.close_time = close_time
        self.status = status  # 状态：待接单、进行中、已完成、已取消、已超时
        
        # 验证数据
        self._validate_order_data()
    
    def generate_order_id(self):
        """
        生成16位订单ID
        
        Returns:
            str: 16位数字字符串，以90开头区分于城市和路线ID
        """
        order_uuid = str(uuid.uuid4()).replace('-', '')[:16]
        order_id = ''.join([c if c.isdigit() else str(ord(c) % 10) for c in order_uuid])
        # 订单ID以90开头区分于城市ID(1x开头)和路线ID(80开头)
        return '90' + order_id[2:16].zfill(14)
    
    def _validate_order_data(self):
        """验证订单数据的有效性"""
        if not self.order_id or len(self.order_id) != 16 or not self.order_id.isdigit():
            raise ValueError("订单ID必须是16位数字")
        
        if not self.order_id.startswith('90'):
            raise ValueError("订单ID必须以90开头")
        
        if self.total_distance <= 0:
            raise ValueError("订单总距离必须大于0")
        
        if self.max_duration_hours <= 0:
            raise ValueError("最大允许时长必须大于0")
        
        if self.total_amount <= 0:
            raise ValueError("订单总金额必须大于0")
        
        if self.amount_per_km <= 0:
            raise ValueError("每公里订单金额必须大于0")
        
        if self.cargo_weight_tons < 0:
            raise ValueError("货物重量不能为负数")
    
    def get_duration_hours(self):
        """
        获取最大允许时长（小时）
        
        Returns:
            int: 时长（小时）
        """
        return self.max_duration_hours
    
    def get_estimated_profit(self, vehicle_fuel_consumption=0.12, fuel_price_per_liter=6.5):
        """
        计算预估利润
        
        Args:
            vehicle_fuel_consumption (float): 车辆油耗（升/公里）
            fuel_price_per_liter (float): 油价（元/升）
            
        Returns:
            dict: 利润分析
        """
        fuel_cost = self.total_distance * vehicle_fuel_consumption * fuel_price_per_liter
        net_profit = self.total_amount - fuel_cost
        profit_margin = (net_profit / self.total_amount * 100) if self.total_amount > 0 else 0
        
        return {
            "total_revenue": self.total_amount,
            "fuel_cost": fuel_cost,
            "net_profit": net_profit,
            "profit_margin": profit_margin
        }
    
    def is_expired(self):
        """
        检查订单是否已过期
        
        Returns:
            bool: 是否过期
        """
        if not self.close_time:
            return False
        
        try:
            close_dt = datetime.fromisoformat(self.close_time)
            return datetime.now() > close_dt
        except (ValueError, TypeError):
            # 如果时间格式有问题，使用max_duration_hours作为备用方案
            if not self.creation_time:
                return False
            
            try:
                creation_dt = datetime.fromisoformat(self.creation_time)
                max_duration_dt = creation_dt + timedelta(hours=self.max_duration_hours)
                return datetime.now() > max_duration_dt
            except (ValueError, TypeError):
                return False
    
    def accept_order(self):
        """接受订单"""
        if self.status == "待接单":
            self.status = "进行中"
            return True
        return False
    
    def complete_order(self):
        """完成订单"""
        if self.status == "进行中":
            self.status = "已完成"
            self.close_time = datetime.now().isoformat()
            return True
        return False
    
    def cancel_order(self):
        """取消订单"""
        if self.status in ["待接单", "进行中"]:
            self.status = "已取消"
            self.close_time = datetime.now().isoformat()
            return True
        return False
    
    def to_dict(self):
        """
        将订单对象转换为字典
        
        Returns:
            dict: 订单数据字典
        """
        return {
            "order_id": self.order_id,
            "origin_city": self.origin_city,
            "destination_city": self.destination_city,
            "origin_city_id": self.origin_city_id,
            "destination_city_id": self.destination_city_id,
            "total_distance": self.total_distance,
            "max_duration_hours": self.max_duration_hours,
            "total_amount": self.total_amount,
            "amount_per_km": self.amount_per_km,
            "cancel_penalty": self.cancel_penalty,
            "overtime_penalty_per_km": self.overtime_penalty_per_km,
            "creation_time": self.creation_time,
            "close_time": self.close_time,
            "status": self.status,
            "cargo_type": self.cargo_type,
            "cargo_weight_tons": self.cargo_weight_tons
        }
    
    @classmethod
    def from_dict(cls, order_data):
        """
        从字典创建订单对象
        
        Args:
            order_data (dict): 订单数据字典
            
        Returns:
            MarketOrder: 订单对象
        """
        # 兼容旧数据：如果数据中有max_duration_minutes，转换为小时
        max_duration_hours = order_data.get("max_duration_hours")
        if max_duration_hours is None and "max_duration_minutes" in order_data:
            max_duration_hours = int(order_data["max_duration_minutes"] / 60)
        
        return cls(
            order_id=order_data.get("order_id"),
            origin_city=order_data.get("origin_city", ""),
            destination_city=order_data.get("destination_city", ""),
            origin_city_id=order_data.get("origin_city_id", ""),
            destination_city_id=order_data.get("destination_city_id", ""),
            total_distance=order_data.get("total_distance", 0.0),
            max_duration_hours=max_duration_hours or 0,
            total_amount=order_data.get("total_amount", 0.0),
            amount_per_km=order_data.get("amount_per_km", 0.0),
            cancel_penalty=order_data.get("cancel_penalty", 0.0),
            overtime_penalty_per_km=order_data.get("overtime_penalty_per_km", 0.0),
            creation_time=order_data.get("creation_time"),
            close_time=order_data.get("close_time"),
            status=order_data.get("status", "待接单"),
            cargo_type=order_data.get("cargo_type", "普通货物"),
            cargo_weight_tons=order_data.get("cargo_weight_tons", 0.0)
        )
    
    def __str__(self):
        """字符串表示"""
        return f"订单{self.order_id}: {self.origin_city}→{self.destination_city} ({self.total_distance}km, ¥{self.total_amount})"
    
    def __repr__(self):
        """详细字符串表示"""
        return f"MarketOrder(id={self.order_id}, route={self.origin_city}→{self.destination_city}, distance={self.total_distance}km, amount=¥{self.total_amount}, status={self.status})"

class MarketOrderManager:
    """市场订单管理器，负责管理所有市场订单"""
    
    def __init__(self):
        """初始化订单管理器"""
        self.orders = {}  # 订单字典，key为订单ID
        self.created_time = datetime.now().isoformat()
        self.version = "1.0"
        
        # 自动生成一些初始市场订单
        self.generate_initial_orders()
    
    def generate_initial_orders(self, count=10):
        """
        生成初始市场订单
        
        Args:
            count (int): 生成订单数量
        """
        try:
            # 导入城市路线模块获取城市和路线信息
            from city_route import get_city_route_manager
            
            city_route_manager = get_city_route_manager()
            cities = city_route_manager.get_all_cities()
            routes = city_route_manager.get_all_routes()
            
            if not cities or not routes:
                print("警告：城市或路线数据为空，无法生成市场订单")
                return
            
            city_names = list(cities.keys())
            
            # 生成随机订单
            for _ in range(count):
                # 随机选择起终点城市
                origin_city = random.choice(city_names)
                destination_city = random.choice([c for c in city_names if c != origin_city])
                
                # 尝试获取路线信息
                route_info = city_route_manager.get_route_info(origin_city, destination_city)
                
                if route_info:
                    # 基于路线信息生成订单
                    distance = route_info['distance']
                    difficulty = route_info['difficulty']
                    
                    # 基于距离和难度计算订单金额
                    base_rate = random.uniform(8.0, 15.0)  # 基础单价：8-15元/公里
                    difficulty_multiplier = 1.0 + (difficulty * 0.5)  # 难度加成
                    amount_per_km = base_rate * difficulty_multiplier
                    total_amount = distance * amount_per_km
                    
                    # 计算最大允许时长（改为小时单位）
                    base_speed = 60  # 基础速度60公里/小时
                    adjusted_speed = base_speed * (1.0 - difficulty * 0.3)  # 难度影响速度
                    travel_hours = distance / adjusted_speed
                    max_duration_hours = int(travel_hours * 1.5)  # 留出50%缓冲时间
                    
                    # 计算罚金
                    cancel_penalty = total_amount * random.uniform(0.1, 0.2)  # 10-20%取消罚金
                    overtime_penalty_per_km = amount_per_km * random.uniform(0.3, 0.5)  # 30-50%超时罚金
                    
                    # 随机生成货物类型和重量
                    cargo_types = ["普通货物", "电子产品", "建材", "食品", "服装"]
                    cargo_type = random.choice(cargo_types)
                    cargo_weight_tons = round(random.uniform(1.0, 20.0), 1)
                    
                    # 创建订单
                    order = MarketOrder(
                        origin_city=origin_city,
                        destination_city=destination_city,
                        origin_city_id=cities[origin_city]['city_id'],
                        destination_city_id=cities[destination_city]['city_id'],
                        total_distance=distance,
                        max_duration_hours=max_duration_hours,
                        total_amount=round(total_amount, 2),
                        amount_per_km=round(amount_per_km, 2),
                        cancel_penalty=round(cancel_penalty, 2),
                        overtime_penalty_per_km=round(overtime_penalty_per_km, 2),
                        cargo_type=cargo_type,
                        cargo_weight_tons=cargo_weight_tons
                    )
                    
                    self.orders[order.order_id] = order
                
            print(f"成功生成 {len(self.orders)} 个初始市场订单")
            
        except Exception as e:
            print(f"生成初始订单失败: {e}")
            # 生成一些默认订单作为备用
            self._generate_default_orders()
    
    def _generate_default_orders(self):
        """生成默认订单作为备用"""
        default_routes = [
            ("北京", "上海", "1100000000000000", "3100000000000000", 1213, 18),
            ("上海", "广州", "3100000000000000", "4401000000000000", 1463, 22),
            ("北京", "天津", "1100000000000000", "1200000000000000", 154, 3),
            ("广州", "深圳", "4401000000000000", "4403000000000000", 140, 3),
            ("上海", "杭州", "3100000000000000", "3301000000000000", 202, 4)
        ]
        
        cargo_types = ["普通货物", "电子产品", "建材", "食品"]
        
        for origin, destination, origin_id, dest_id, distance, duration_hours in default_routes:
            amount_per_km = random.uniform(10.0, 12.0)
            total_amount = distance * amount_per_km
            cargo_type = random.choice(cargo_types)
            cargo_weight_tons = round(random.uniform(2.0, 15.0), 1)
            
            order = MarketOrder(
                origin_city=origin,
                destination_city=destination,
                origin_city_id=origin_id,
                destination_city_id=dest_id,
                total_distance=distance,
                max_duration_hours=duration_hours,
                total_amount=round(total_amount, 2),
                amount_per_km=round(amount_per_km, 2),
                cancel_penalty=round(total_amount * 0.15, 2),
                overtime_penalty_per_km=round(amount_per_km * 0.4, 2),
                cargo_type=cargo_type,
                cargo_weight_tons=cargo_weight_tons
            )
            
            self.orders[order.order_id] = order
    
    def add_order(self, order):
        """
        添加订单
        
        Args:
            order (MarketOrder): 订单对象
            
        Returns:
            bool: 是否添加成功
        """
        if isinstance(order, MarketOrder):
            self.orders[order.order_id] = order
            return True
        return False
    
    def get_order(self, order_id):
        """
        获取订单
        
        Args:
            order_id (str): 订单ID
            
        Returns:
            MarketOrder: 订单对象，如果不存在返回None
        """
        return self.orders.get(order_id)
    
    def get_all_orders(self):
        """
        获取所有订单
        
        Returns:
            dict: 所有订单字典
        """
        return self.orders.copy()
    
    def get_available_orders(self):
        """
        获取可接受的订单（状态为"待接单"且未过期）
        
        Returns:
            dict: 可用订单字典
        """
        available_orders = {}
        for order_id, order in self.orders.items():
            if order.status == "待接单":
                # 检查订单是否过期
                if order.is_expired():
                    # 如果订单过期，自动将状态改为“已超时”
                    order.status = "已超时"
                    order.close_time = datetime.now().isoformat()
                else:
                    # 只有未过期的订单才加入可用列表
                    available_orders[order_id] = order
        return available_orders
    
    def get_orders_by_status(self, status):
        """
        根据状态获取订单
        
        Args:
            status (str): 订单状态
            
        Returns:
            dict: 指定状态的订单字典
        """
        return {order_id: order for order_id, order in self.orders.items() 
                if order.status == status}
    
    def remove_order(self, order_id):
        """
        移除订单
        
        Args:
            order_id (str): 订单ID
            
        Returns:
            bool: 是否移除成功
        """
        if order_id in self.orders:
            del self.orders[order_id]
            return True
        return False
    
    def clear_expired_orders(self):
        """
        清理过期的待接单订单，将过期订单状态改为“已超时”
        
        Returns:
            dict: 清理结果，包含清理数量和详细信息
        """
        expired_orders = []
        expired_order_details = []
        
        for order_id, order in self.orders.items():
            if order.status == "待接单" and order.is_expired():
                expired_orders.append(order_id)
                expired_order_details.append({
                    'order_id': order_id,
                    'route': f"{order.origin_city}→{order.destination_city}",
                    'amount': order.total_amount,
                    'close_time': order.close_time
                })
        
        # 将过期订单状态改为“已超时”，而不是直接删除
        for order_id in expired_orders:
            if order_id in self.orders:
                self.orders[order_id].status = "已超时"
                # 更新关闭时间为当前时间
                self.orders[order_id].close_time = datetime.now().isoformat()
        
        # 记录清理日志
        if expired_orders:
            print(f"市场订单失效清理: {len(expired_orders)} 个订单已超时")
            for detail in expired_order_details:
                print(f"  - 订单 {detail['order_id'][:8]}... ({detail['route']}) 金额¥{detail['amount']:.2f} 已超时")
        
        return {
            'expired_count': len(expired_orders),
            'expired_orders': expired_order_details,
            'total_orders_after_cleanup': len(self.orders)
        }
    
    def get_order_statistics(self):
        """
        获取订单统计信息
        
        Returns:
            dict: 统计信息
        """
        total_orders = len(self.orders)
        if total_orders == 0:
            return {
                "总订单数": 0,
                "待接单": 0,
                "进行中": 0,
                "已完成": 0,
                "已取消": 0,
                "已超时": 0,
                "平均订单金额": 0,
                "总订单金额": 0
            }
        
        status_count = {}
        total_amount = 0
        
        for order in self.orders.values():
            status = order.status
            status_count[status] = status_count.get(status, 0) + 1
            total_amount += order.total_amount
        
        avg_amount = total_amount / total_orders
        
        return {
            "总订单数": total_orders,
            "待接单": status_count.get("待接单", 0),
            "进行中": status_count.get("进行中", 0),
            "已完成": status_count.get("已完成", 0),
            "已取消": status_count.get("已取消", 0),
            "已超时": status_count.get("已超时", 0),
            "平均订单金额": round(avg_amount, 2),
            "总订单金额": round(total_amount, 2)
        }
    
    def to_dict(self):
        """
        将订单管理器转换为字典
        
        Returns:
            dict: 订单管理器数据
        """
        return {
            "version": self.version,
            "created_time": self.created_time,
            "orders": {order_id: order.to_dict() for order_id, order in self.orders.items()}
        }
    
    @classmethod
    def from_dict(cls, data):
        """
        从字典创建订单管理器
        
        Args:
            data (dict): 订单管理器数据
            
        Returns:
            MarketOrderManager: 订单管理器对象
        """
        manager = cls()
        manager.version = data.get("version", "1.0")
        manager.created_time = data.get("created_time", datetime.now().isoformat())
        
        # 清空默认生成的订单
        manager.orders = {}
        
        # 加载订单数据
        orders_data = data.get("orders", {})
        for order_id, order_dict in orders_data.items():
            try:
                order = MarketOrder.from_dict(order_dict)
                manager.orders[order_id] = order
            except Exception as e:
                print(f"加载订单 {order_id} 失败: {e}")
        
        return manager

# 全局单例实例（遵循项目规范）
_market_order_manager = None

def get_market_order_manager():
    """
    获取市场订单管理器单例
    
    Returns:
        MarketOrderManager: 市场订单管理器实例
    """
    global _market_order_manager
    if _market_order_manager is None:
        _market_order_manager = MarketOrderManager()
    return _market_order_manager

def reload_market_order_data():
    """
    重新加载市场订单数据
    
    Returns:
        bool: 重新加载是否成功
    """
    global _market_order_manager
    try:
        _market_order_manager = MarketOrderManager()
        return True
    except Exception as e:
        print(f"重新加载市场订单数据失败: {e}")
        return False

# 便捷函数（遵循模块化设计规范）
def create_market_order(origin_city, destination_city, origin_city_id="", destination_city_id="",
                       total_distance=0.0, max_duration_hours=0, total_amount=0.0, amount_per_km=0.0,
                       cancel_penalty=0.0, overtime_penalty_per_km=0.0, cargo_type="普通货物", cargo_weight_tons=0.0):
    """创建市场订单的便捷函数"""
    return MarketOrder(
        origin_city=origin_city,
        destination_city=destination_city,
        origin_city_id=origin_city_id,
        destination_city_id=destination_city_id,
        total_distance=total_distance,
        max_duration_hours=max_duration_hours,
        total_amount=total_amount,
        amount_per_km=amount_per_km,
        cancel_penalty=cancel_penalty,
        overtime_penalty_per_km=overtime_penalty_per_km,
        cargo_type=cargo_type,
        cargo_weight_tons=cargo_weight_tons
    )

def get_available_orders():
    """获取可用市场订单的便捷函数"""
    manager = get_market_order_manager()
    return manager.get_available_orders()

def accept_market_order(order_id):
    """接受市场订单的便捷函数"""
    manager = get_market_order_manager()
    order = manager.get_order(order_id)
    if order:
        return order.accept_order()
    return False

def complete_market_order(order_id):
    """完成市场订单的便捷函数"""
    manager = get_market_order_manager()
    order = manager.get_order(order_id)
    if order:
        return order.complete_order()
    return False

# ==================== 订单生成相关函数 ====================

def generate_random_order_for_city(origin_city, all_cities, city_route_manager):
    """
    为指定城市生成单个随机订单
    
    Args:
        origin_city (str): 起始城市名称
        all_cities (dict): 所有城市数据
        city_route_manager: 城市路线管理器
        
    Returns:
        bool: 是否生成成功
    """
    try:
        import random
        
        other_cities = [name for name in all_cities.keys() if name != origin_city]
        
        if not other_cities:
            return False
        
        # 随机选择目标城市
        destination_city = random.choice(other_cities)
        
        # 尝试生成订单
        return create_random_order_with_cities(origin_city, destination_city, all_cities, city_route_manager)
        
    except Exception as e:
        print(f"为城市 {origin_city} 生成单个订单失败: {e}")
        return False

def create_random_order_with_cities(origin_city, destination_city, cities, city_route_manager):
    """
    创建随机订单
    
    Args:
        origin_city (str): 起始城市
        destination_city (str): 目标城市
        cities (dict): 城市数据
        city_route_manager: 城市路线管理器
        
    Returns:
        bool: 是否创建成功
    """
    try:
        import random
        import math
        
        # 获取路线信息
        route_info = city_route_manager.get_route_info(origin_city, destination_city)
        
        if not route_info:
            # 如果没有直接路线，使用估算距离
            origin_coords = cities[origin_city]['coordinates']
            dest_coords = cities[destination_city]['coordinates']
            distance = calculate_estimated_distance(origin_coords, dest_coords)
            difficulty = random.uniform(0.3, 0.8)
        else:
            distance = route_info['distance']
            difficulty = route_info['difficulty']
        
        # 生成随机订单参数
        base_rate = random.uniform(8.0, 18.0)  # 基础单价：8-18元/公里
        difficulty_multiplier = 1.0 + (difficulty * 0.6)  # 难度加成
        time_bonus = random.uniform(0.9, 1.3)  # 时间紧急度加成
        
        amount_per_km = base_rate * difficulty_multiplier * time_bonus
        total_amount = distance * amount_per_km
        
        # 计算最大允许时长（改为小时）
        base_speed = random.uniform(50, 80)  # 基础速度变动
        adjusted_speed = base_speed * (1.0 - difficulty * 0.3)
        travel_hours = distance / adjusted_speed
        buffer_factor = random.uniform(1.2, 2.0)  # 缓冲时间因子
        max_duration_hours = int(travel_hours * buffer_factor)
        
        # 计算罚金
        cancel_penalty = total_amount * random.uniform(0.08, 0.25)  # 8-25%取消罚金
        overtime_penalty_per_km = amount_per_km * random.uniform(0.2, 0.6)  # 20-60%超时罚金
        
        # 随机生成货物类型和重量
        cargo_types = [
            "普通货物", "电子产品", "建材", "食品", "服装", 
            "化工品", "机械设备", "家具", "五金制品", "纺织品",
            "汽车配件", "日用品", "原材料", "药品", "图书"
        ]
        cargo_type = random.choice(cargo_types)
        
        # 根据距离和货物类型确定重量范围
        if cargo_type in ["电子产品", "药品", "图书"]:
            # 轻货物
            cargo_weight_tons = round(random.uniform(0.5, 8.0), 1)
        elif cargo_type in ["建材", "机械设备", "原材料"]:
            # 重货物
            cargo_weight_tons = round(random.uniform(10.0, 30.0), 1)
        else:
            # 普通货物
            cargo_weight_tons = round(random.uniform(2.0, 15.0), 1)
        
        # 创建订单对象（遵循数据结构规范）
        order = MarketOrder(
            origin_city=origin_city,
            destination_city=destination_city,
            origin_city_id=cities[origin_city]['city_id'],
            destination_city_id=cities[destination_city]['city_id'],
            total_distance=round(distance, 1),
            max_duration_hours=max_duration_hours,
            total_amount=round(total_amount, 2),
            amount_per_km=round(amount_per_km, 2),
            cancel_penalty=round(cancel_penalty, 2),
            overtime_penalty_per_km=round(overtime_penalty_per_km, 2),
            cargo_type=cargo_type,
            cargo_weight_tons=cargo_weight_tons
        )
        
        # 添加到市场订单管理器
        manager = get_market_order_manager()
        success = manager.add_order(order)
        
        if success:
            print(f"成功生成订单: {origin_city} → {destination_city}, 距离: {distance:.1f}km, 金额: ¥{total_amount:.2f}")
        
        return success
        
    except Exception as e:
        print(f"创建订单失败 ({origin_city} -> {destination_city}): {e}")
        return False

def calculate_estimated_distance(coord1, coord2):
    """
    计算两个坐标间的估算距离（公里）
    
    Args:
        coord1 (dict): 坐标1 {'lat': 纬度, 'lng': 经度}
        coord2 (dict): 坐标2 {'lat': 纬度, 'lng': 经度}
        
    Returns:
        float: 距离（公里）
    """
    import math
    import random
    
    lat1, lng1 = math.radians(coord1['lat']), math.radians(coord1['lng'])
    lat2, lng2 = math.radians(coord2['lat']), math.radians(coord2['lng'])
    
    dlat = lat2 - lat1
    dlng = lng2 - lng1
    
    # 使用Haversine公式计算球面距离
    a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlng/2)**2
    c = 2 * math.asin(math.sqrt(a))
    
    # 地球半径（公里）
    r = 6371
    
    distance = r * c
    # 道路距离通常比直线距离长20-50%
    return distance * random.uniform(1.2, 1.5)

def setup_hourly_order_schedules(cities):
    """
    为随机选择的城市设置每小时的订单生成计划
    
    Args:
        cities (dict): 城市数据
        
    Returns:
        dict: 订单生成计划
    """
    import random
    
    schedules = {}
    city_names = list(cities.keys())
    
    # 从所有城市中随机选择15个城市
    if len(city_names) > 15:
        selected_cities = random.sample(city_names, 15)
    else:
        selected_cities = city_names
    
    for city_name in selected_cities:
        # 生成5个随机时间点（0-3600秒内，代表1小时内的随机时刻）
        trigger_times = sorted([random.randint(0, 3600) for _ in range(5)])
        schedules[city_name] = {
            'trigger_times': trigger_times,
            'triggered_count': 0,
            'last_check_time': 0
        }
    
    print(f"已为 {len(selected_cities)} 个随机选择的城市设置订单生成计划，每城市将在本小时内随机触发5次")
    return schedules

def execute_order_generation_check(current_hour_schedules, all_cities, city_route_manager):
    """
    执行订单生成检查
    
    Args:
        current_hour_schedules (dict): 当前小时的订单生成计划
        all_cities (dict): 所有城市数据
        city_route_manager: 城市路线管理器
        
    Returns:
        int: 生成的订单数量
    """
    try:
        from datetime import datetime
        
        current_time = datetime.now()
        # 计算当前小时内的秒数
        current_hour_seconds = (current_time.minute * 60) + current_time.second
        
        orders_generated_this_check = 0
        
        for city_name, schedule in current_hour_schedules.items():
            # 检查该城市是否有需要触发的订单生成
            for i, trigger_time in enumerate(schedule['trigger_times']):
                # 如果当前时间已经超过触发时间，且还未触发过
                if (current_hour_seconds >= trigger_time and 
                    i >= schedule['triggered_count'] and
                    trigger_time > schedule['last_check_time']):
                    
                    # 生成一个订单
                    if generate_random_order_for_city(city_name, all_cities, city_route_manager):
                        schedule['triggered_count'] += 1
                        orders_generated_this_check += 1
                        print(f"为城市 {city_name} 生成第 {schedule['triggered_count']} 个订单")
            
            # 更新最后检查时间
            schedule['last_check_time'] = current_hour_seconds
        
        if orders_generated_this_check > 0:
            print(f"本次检查共生成 {orders_generated_this_check} 个新订单")
        
        return orders_generated_this_check
        
    except Exception as e:
        print(f"执行订单生成检查失败: {e}")
        return 0

def validate_order_data(order_data):
    """
    验证订单数据的有效性
    
    Args:
        order_data (dict): 订单数据字典
        
    Returns:
        tuple: (是否有效, 错误信息)
    """
    required_fields = ['order_id', 'total_distance', 'total_amount', 'amount_per_km']
    
    # 检查时长字段（支持新旧格式）
    has_duration = 'max_duration_hours' in order_data or 'max_duration_minutes' in order_data
    
    # 检查时长字段
    if not has_duration:
        return False, "缺少时长字段: max_duration_hours 或 max_duration_minutes"
    
    for field in required_fields:
        if field not in order_data:
            return False, f"缺少必要字段: {field}"
    
    # 验证订单ID格式
    order_id = order_data.get('order_id', '')
    if len(order_id) != 16 or not order_id.isdigit() or not order_id.startswith('90'):
        return False, "订单ID必须是16位数字且以90开头"
    
    # 验证数值字段为正数（支持新旧格式）
    numeric_fields = ['total_distance', 'total_amount', 'amount_per_km']
    
    # 添加时长字段验证
    if 'max_duration_hours' in order_data:
        numeric_fields.append('max_duration_hours')
    elif 'max_duration_minutes' in order_data:
        numeric_fields.append('max_duration_minutes')
    
    for field in numeric_fields:
        if field in order_data:
            value = order_data.get(field, 0)
            if value <= 0:
                return False, f"{field}必须大于0"
    
    return True, "数据验证通过"

# ===================== 订单生成系统 =====================

class OrderGenerationManager:
    """
    订单生成管理器
    负责管理订单的定时生成和随机触发机制
    """
    
    def __init__(self):
        """
        初始化订单生成管理器
        """
        from datetime import datetime
        
        self.game_start_time = datetime.now()
        self.last_order_generation_hour = 0
        self.current_hour_schedules = {}
        self.order_generation_timer = None
        self.game_interface = None  # 游戏界面引用
        
        print("订单生成管理器已初始化")
    
    def set_game_interface(self, game_interface):
        """
        设置游戏界面引用
        
        Args:
            game_interface: 游戏界面对象
        """
        self.game_interface = game_interface
    
    def start_order_generation_timer(self, window):
        """
        启动订单生成定时器
        
        Args:
            window: tkinter窗口对象
        """
        self.check_and_generate_orders()
        self.order_generation_timer = window.after(180000, lambda: self.start_order_generation_timer(window))  # 3分钟
        print("订单生成定时器已启动")
    
    def stop_order_generation_timer(self, window):
        """
        停止订单生成定时器
        
        Args:
            window: tkinter窗口对象
        """
        if self.order_generation_timer:
            window.after_cancel(self.order_generation_timer)
            self.order_generation_timer = None
            print("订单生成定时器已停止")
    
    def check_and_generate_orders(self):
        """
        检查并生成新订单
        """
        try:
            from datetime import datetime
            
            current_time = datetime.now()
            # 计算游戏运行时间（分钟）- 修改为按分钟计算，方便测试
            game_running_minutes = int((current_time - self.game_start_time).total_seconds() / 60)
            game_running_hours = int((current_time - self.game_start_time).total_seconds() / 3600)
            
            # 如果游戏运行超过2分钟，就开始订单生成（原来是1小时）
            if game_running_minutes >= 2 and not hasattr(self, 'initial_generation_done'):
                print(f"游戏运行 {game_running_minutes} 分钟，开始初始订单生成...")
                self.reset_hourly_order_schedules()
                self.initial_generation_done = True
                
                # 立即生成一些订单
                self.force_generate_initial_orders()
            
            # 如果进入了新的小时，重置城市订单生成计划
            if game_running_hours > self.last_order_generation_hour:
                print(f"游戏运行 {game_running_hours} 小时，开始新的订单生成周期...")
                self.reset_hourly_order_schedules()
                self.last_order_generation_hour = game_running_hours
            
            # 检查并执行随机订单生成
            self.execute_random_order_generation()
                
        except Exception as e:
            print(f"检查订单生成时发生错误: {e}")
    
    def force_generate_initial_orders(self):
        """
        强制生成初始订单（用于游戏开始时快速生成一些订单）
        """
        try:
            from city_route import get_city_route_manager
            
            city_route_manager = get_city_route_manager()
            cities = city_route_manager.get_all_cities()
            city_names = list(cities.keys())
            
            # 从所有城市中随机选择15个城市
            import random
            if len(city_names) > 15:
                selected_cities = random.sample(city_names, 15)
            else:
                selected_cities = city_names
            
            orders_generated = 0
            # 为选中的城市生成1-2个初始订单
            for city_name in selected_cities:
                num_orders = random.randint(1, 2)
                for _ in range(num_orders):
                    if generate_random_order_for_city(city_name, cities, city_route_manager):
                        orders_generated += 1
            
            if orders_generated > 0:
                print(f"强制生成了 {orders_generated} 个初始订单（来自 {len(selected_cities)} 个随机选择的城市）")
                print(f"参与生成的城市: {', '.join(selected_cities[:5])}{'...' if len(selected_cities) > 5 else ''}")
                # 通知游戏界面刷新
                if self.game_interface and hasattr(self.game_interface, 'refresh_market_orders'):
                    self.game_interface.refresh_market_orders()
                    
        except Exception as e:
            print(f"强制生成初始订单失败: {e}")
    
    def reset_hourly_order_schedules(self):
        """
        重置每小时的订单生成计划
        """
        try:
            # 获取所有城市
            from city_route import get_city_route_manager
            city_route_manager = get_city_route_manager()
            cities = city_route_manager.get_all_cities()
            city_names = list(cities.keys())
            
            # 从所有城市中随机选择15个城市生成订单
            import random
            if len(city_names) > 15:
                selected_cities = random.sample(city_names, 15)
            else:
                selected_cities = city_names
            
            # 为选中的城市生成随机的触发时间表（每小时5次）
            self.current_hour_schedules = {}
            
            for city_name in selected_cities:
                # 生成5个随机时间点（0-3600秒内，代表1小时内的随机时刻）
                trigger_times = sorted([random.randint(0, 3600) for _ in range(5)])
                self.current_hour_schedules[city_name] = {
                    'trigger_times': trigger_times,
                    'triggered_count': 0,
                    'last_check_time': 0
                }
            
            print(f"已为 {len(selected_cities)} 个随机选择的城市重置订单生成计划，每城市将在本小时内随机触发5次")
            print(f"本小时选中的城市: {', '.join(selected_cities[:5])}{'...' if len(selected_cities) > 5 else ''}")
            
        except Exception as e:
            print(f"重置订单生成计划失败: {e}")
    
    def execute_random_order_generation(self):
        """
        执行随机订单生成检查
        """
        try:
            from datetime import datetime
            from city_route import get_city_route_manager
            
            current_time = datetime.now()
            # 计算当前小时内的秒数
            current_hour_seconds = (current_time.minute * 60) + current_time.second
            
            # 获取所有城市
            city_route_manager = get_city_route_manager()
            cities = city_route_manager.get_all_cities()
            
            orders_generated_this_check = 0
            
            for city_name, schedule in self.current_hour_schedules.items():
                # 检查该城市是否有需要触发的订单生成
                for i, trigger_time in enumerate(schedule['trigger_times']):
                    # 如果当前时间已经超过触发时间，且还未触发过
                    if (current_hour_seconds >= trigger_time and 
                        i >= schedule['triggered_count'] and
                        trigger_time > schedule['last_check_time']):
                        
                        # 生成一个订单
                        if generate_random_order_for_city(city_name, cities, city_route_manager):
                            schedule['triggered_count'] += 1
                            orders_generated_this_check += 1
                            print(f"为城市 {city_name} 生成第 {schedule['triggered_count']} 个订单")
                
                # 更新最后检查时间
                schedule['last_check_time'] = current_hour_seconds
            
            # 如果生成了新订单，刷新界面
            if orders_generated_this_check > 0:
                print(f"本次检查共生成 {orders_generated_this_check} 个新订单")
                # 通知游戏界面刷新市场订单列表
                if self.game_interface and hasattr(self.game_interface, 'refresh_market_orders'):
                    self.game_interface.refresh_market_orders()
                
        except Exception as e:
            print(f"执行随机订单生成失败: {e}")

# 全局订单生成管理器实例
_order_generation_manager = None

def get_order_generation_manager():
    """
    获取全局订单生成管理器实例（单例模式）
    
    Returns:
        OrderGenerationManager: 订单生成管理器实例
    """
    global _order_generation_manager
    if _order_generation_manager is None:
        _order_generation_manager = OrderGenerationManager()
    return _order_generation_manager

# 模块初始化函数
def initialize_market_order_system():
    """
    初始化市场订单系统
    
    Returns:
        bool: 初始化是否成功
    """
    try:
        # 初始化订单管理器
        manager = get_market_order_manager()
        stats = manager.get_order_statistics()
        
        # 初始化订单生成管理器
        generation_manager = get_order_generation_manager()
        
        print("=" * 50)
        print("市场订单系统初始化完成")
        print(f"总订单数: {stats['总订单数']}")
        print(f"可用订单数: {stats['待接单']}")
        print(f"平均订单金额: ¥{stats['平均订单金额']}")
        print(f"系统版本: {manager.version}")
        print("=" * 50)
        return True
    except Exception as e:
        print(f"市场订单系统初始化失败: {e}")
        return False

# 测试函数
if __name__ == "__main__":
    # 测试模块功能
    print("测试市场订单管理模块...")
    
    # 初始化系统
    success = initialize_market_order_system()
    if not success:
        print("系统初始化失败")
        exit(1)
    
    # 测试订单创建
    print("\n测试订单创建:")
    test_order = create_market_order(
        origin_city="北京",
        destination_city="上海", 
        total_distance=1213.0,
        max_duration_hours=15,
        total_amount=15000.0,
        amount_per_km=12.37,
        cancel_penalty=1500.0,
        overtime_penalty_per_km=5.0
    )
    print(f"创建订单: {test_order}")
    
    # 测试订单管理
    print("\n测试订单管理:")
    manager = get_market_order_manager()
    available_orders = manager.get_available_orders()
    print(f"可用订单数量: {len(available_orders)}")
    
    if available_orders:
        first_order_id = list(available_orders.keys())[0]
        first_order = available_orders[first_order_id]
        print(f"第一个订单: {first_order}")
        
        # 测试利润计算
        profit_info = first_order.get_estimated_profit()
        print(f"利润分析: 收入¥{profit_info['total_revenue']:.2f}, "
              f"燃油成本¥{profit_info['fuel_cost']:.2f}, "
              f"净利润¥{profit_info['net_profit']:.2f}, "
              f"利润率{profit_info['profit_margin']:.1f}%")
    
    # 测试统计信息
    print("\n系统统计:")
    stats = manager.get_order_statistics()
    for key, value in stats.items():
        print(f"  {key}: {value}")
    
    print("\n模块测试完成!")
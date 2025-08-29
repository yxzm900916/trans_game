# -*- coding: utf-8 -*-
"""
疯狂运输 - 车辆管理模块
定义运输车辆的核心类和功能

还需要做数值计算的点
1.行驶会影响车况
2.保养可以提升车况
3.更新残值（保养后略有提升）
4.基于里程和车况计算折旧

@author: PRO
"""

import uuid
import json
import os
from datetime import datetime

class Vehicle:
    """运输车辆类，包含车辆的基本信息和状态数据"""
    
    def __init__(self, vehicle_id=None, purchase_time=None, condition=1.0, fuel_consumption=0.1, 
                 residual_value=0.0, max_power=100.0, remaining_fuel=50.0, total_mileage=0.0, 
                 last_maintenance_time=None, vehicle_brand="", vehicle_model="", 
                 original_price=0.0, fuel_tank_capacity=100.0, max_carrying_capacity_tons=10.0,
                 transportable_cargo_types=None):
        """
        初始化运输车辆
        
        Args:
            vehicle_id (str): 车辆ID，16位数字字符串
            purchase_time (str): 公司购入车辆的时间，ISO格式
            condition (float): 车况，0-1的数字，以百分比计数
            fuel_consumption (float): 每公里油耗，单位升/公里
            residual_value (float): 残值，车辆现在所值的金额
            max_power (float): 最大动力（马力或千瓦）
            remaining_fuel (float): 剩余油量（升）
            total_mileage (float): 总行驶里程（公里）
            last_maintenance_time (str): 最后一次保养时间，ISO格式
            vehicle_brand (str): 车辆品牌
            vehicle_model (str): 车辆型号
            original_price (float): 原始价格
            fuel_tank_capacity (float): 油箱容量（升）
            max_carrying_capacity_tons (float): 最大载重重量（吨）
            transportable_cargo_types (list): 可运输货物类型列表
        """
        self.vehicle_id = vehicle_id if vehicle_id else self.generate_vehicle_id()
        self.purchase_time = purchase_time if purchase_time else datetime.now().isoformat()
        self.condition = max(0.0, min(1.0, condition))  # 确保在0-1范围内
        self.fuel_consumption = max(0.0, fuel_consumption)  # 确保不为负数
        self.residual_value = max(0.0, residual_value)  # 确保不为负数
        self.max_power = max(0.0, max_power)  # 确保不为负数
        self.remaining_fuel = max(0.0, remaining_fuel)  # 确保不为负数
        self.total_mileage = max(0.0, total_mileage)  # 确保不为负数
        self.last_maintenance_time = last_maintenance_time if last_maintenance_time else self.purchase_time
        # 新增属性
        self.vehicle_brand = vehicle_brand
        self.vehicle_model = vehicle_model
        self.original_price = max(0.0, original_price)  # 确保不为负数
        self.fuel_tank_capacity = max(0.0, fuel_tank_capacity)  # 确保不为负数
        self.max_carrying_capacity_tons = max(0.0, max_carrying_capacity_tons)  # 确保不为负数
        # 设置默认可运输货物类型
        if transportable_cargo_types is None:
            self.transportable_cargo_types = ["普通货物"]  # 默认只能运输普通货物
        else:
            self.transportable_cargo_types = list(transportable_cargo_types)  # 确保是列表类型
        # 元数据
        self.created_time = datetime.now().isoformat()
        self.version = "1.2"
    
    def generate_vehicle_id(self):
        """生成16位车辆ID"""
        # 生成UUID并取前16位数字字符
        vehicle_uuid = str(uuid.uuid4()).replace('-', '')[:16]
        # 确保是16位数字，如果包含字母则用数字替换
        vehicle_id = ''.join([c if c.isdigit() else str(ord(c) % 10) for c in vehicle_uuid])
        return vehicle_id[:16].zfill(16)  # 确保是16位
    
    def update_condition(self, new_condition):
        """
        更新车况
        
        Args:
            new_condition (float): 新的车况值，0-1之间
            
        Returns:
            bool: 更新成功返回True
        """
        if 0.0 <= new_condition <= 1.0:
            self.condition = new_condition
            return True
        return False
    
    def add_fuel(self, fuel_amount):
        """
        加油
        
        Args:
            fuel_amount (float): 加油量（升）
            
        Returns:
            dict: 加油结果信息
        """
        if fuel_amount > 0:
            # 计算最大可加油量
            max_addable = self.fuel_tank_capacity - self.remaining_fuel
            if max_addable <= 0:
                return {
                    "success": False,
                    "message": "油箱已满，无法加油",
                    "actual_added": 0.0,
                    "remaining_fuel": self.remaining_fuel
                }
            
            # 实际加油量
            actual_added = min(fuel_amount, max_addable)
            self.remaining_fuel += actual_added
            
            return {
                "success": True,
                "message": f"成功加油{actual_added:.1f}升",
                "actual_added": actual_added,
                "remaining_fuel": self.remaining_fuel,
                "fuel_tank_capacity": self.fuel_tank_capacity
            }
        else:
            return {
                "success": False,
                "message": "加油量必须大于0",
                "actual_added": 0.0,
                "remaining_fuel": self.remaining_fuel
            }
    
    def consume_fuel(self, distance):
        """
        根据行驶距离消耗燃油
        
        Args:
            distance (float): 行驶距离（公里）
            
        Returns:
            bool: 燃油足够返回True，否则返回False
        """
        required_fuel = distance * self.fuel_consumption
        if self.remaining_fuel >= required_fuel:
            self.remaining_fuel -= required_fuel
            self.total_mileage += distance
            # 行驶会影响车况（轻微磨损）
            wear_factor = distance * 0.0001  # 每公里磨损0.01%
            self.condition = max(0.0, self.condition - wear_factor)
            return True
        return False
    
    def perform_maintenance(self, maintenance_cost=0.0):
        """
        执行保养
        
        Args:
            maintenance_cost (float): 保养费用
            
        Returns:
            dict: 保养结果信息
        """
        # 保养可以提升车况
        condition_improvement = min(0.1, 1.0 - self.condition)  # 最多提升10%
        self.condition = min(1.0, self.condition + condition_improvement)
        
        # 更新保养时间
        self.last_maintenance_time = datetime.now().isoformat()
        
        # 更新残值（保养后略有提升）
        if maintenance_cost > 0:
            self.residual_value += maintenance_cost * 0.3  # 保养费用的30%转为残值提升
        
        return {
            "success": True,
            "condition_improvement": condition_improvement,
            "new_condition": self.condition,
            "maintenance_time": self.last_maintenance_time,
            "cost": maintenance_cost
        }
    
    def calculate_depreciation(self):
        """
        计算车辆折旧
        
        Returns:
            float: 折旧率（0-1之间）
        """
        # 基于里程和车况计算折旧
        mileage_factor = min(0.5, self.total_mileage / 100000)  # 10万公里为基准
        condition_factor = (1.0 - self.condition) * 0.3
        time_factor = 0.1  # 时间因素（简化处理）
        
        depreciation_rate = mileage_factor + condition_factor + time_factor
        return min(0.9, depreciation_rate)  # 最大折旧90%
    
    def can_transport_cargo(self, cargo_type, cargo_weight_tons):
        """
        检查车辆是否能够运输指定类型和重量的货物
        
        Args:
            cargo_type (str): 货物类型
            cargo_weight_tons (float): 货物重量（吨）
            
        Returns:
            dict: 运输能力检查结果
        """
        result = {
            "can_transport": False,
            "reasons": [],
            "cargo_type_supported": False,
            "weight_supported": False
        }
        
        # 检查货物类型
        if cargo_type in self.transportable_cargo_types:
            result["cargo_type_supported"] = True
        else:
            result["reasons"].append(f"不支持运输{cargo_type}类型货物")
        
        # 检查载重能力
        if cargo_weight_tons <= self.max_carrying_capacity_tons:
            result["weight_supported"] = True
        else:
            result["reasons"].append(f"货物重量{cargo_weight_tons}吨超过最大载重{self.max_carrying_capacity_tons}吨")
        
        # 综合判断
        if result["cargo_type_supported"] and result["weight_supported"]:
            result["can_transport"] = True
            result["reasons"] = ["车辆可以运输此货物"]
        
        return result
    
    def get_vehicle_info(self):
        """
        获取车辆信息字典
        
        Returns:
            dict: 车辆详细信息
        """
        return {
            "车辆ID": self.vehicle_id,
            "车辆品牌": self.vehicle_brand,
            "车辆型号": self.vehicle_model,
            "原始价格": f"¥{self.original_price:.2f}",
            "购入时间": self.purchase_time[:19] if self.purchase_time else "未知",
            "车况": f"{self.condition*100:.1f}%",
            "每公里油耗": f"{self.fuel_consumption:.2f}升/公里",
            "残值": f"¥{self.residual_value:.2f}",
            "最大动力": f"{self.max_power:.1f}马力",
            "剩余油量": f"{self.remaining_fuel:.1f}升",
            "油箱容量": f"{self.fuel_tank_capacity:.1f}升",
            "总行驶里程": f"{self.total_mileage:.1f}公里",
            "最后保养时间": self.last_maintenance_time[:19] if self.last_maintenance_time else "未保养",
            "最大载重": f"{self.max_carrying_capacity_tons:.1f}吨",
            "可运输货物类型": ", ".join(self.transportable_cargo_types),
            "折旧率": f"{self.calculate_depreciation()*100:.1f}%",
            "创建时间": self.created_time,
            "版本": self.version
        }
    
    def to_dict(self):
        """
        将车辆对象转换为字典，用于JSON序列化
        
        Returns:
            dict: 车辆数据字典
        """
        return {
            "vehicle_id": self.vehicle_id,
            "vehicle_brand": self.vehicle_brand,
            "vehicle_model": self.vehicle_model,
            "original_price": self.original_price,
            "purchase_time": self.purchase_time,
            "condition": self.condition,
            "fuel_consumption": self.fuel_consumption,
            "residual_value": self.residual_value,
            "max_power": self.max_power,
            "remaining_fuel": self.remaining_fuel,
            "fuel_tank_capacity": self.fuel_tank_capacity,
            "total_mileage": self.total_mileage,
            "last_maintenance_time": self.last_maintenance_time,
            "max_carrying_capacity_tons": self.max_carrying_capacity_tons,
            "transportable_cargo_types": self.transportable_cargo_types,
            "created_time": self.created_time,
            "version": self.version
        }
    
    @classmethod
    def from_dict(cls, data):
        """
        从字典创建车辆对象
        
        Args:
            data (dict): 包含车辆数据的字典
            
        Returns:
            Vehicle: 车辆对象实例
        """
        # 向后兼容：为旧数据设置默认值
        max_carrying_capacity_tons = data.get("max_carrying_capacity_tons")
        if max_carrying_capacity_tons is None:
            # 根据车辆类型和动力估算载重能力
            max_power = data.get("max_power", 100.0)
            if max_power >= 400:  # 重型卡车
                max_carrying_capacity_tons = 30.0
            elif max_power >= 200:  # 中型卡车
                max_carrying_capacity_tons = 15.0
            elif max_power >= 100:  # 轻型卡车
                max_carrying_capacity_tons = 5.0
            else:  # 微型车
                max_carrying_capacity_tons = 2.0
        
        transportable_cargo_types = data.get("transportable_cargo_types")
        if transportable_cargo_types is None:
            # 根据车辆类型设置默认可运输货物类型
            vehicle_model = data.get("vehicle_model", "")
            category = data.get("category", "")
            
            if "牵引车" in vehicle_model or "牵引车" in category or data.get("max_power", 100) >= 400:
                # 重型牵引车可以运输大部分货物
                transportable_cargo_types = [
                    "普通货物", "建材", "机械设备", "原材料", 
                    "汽车配件", "五金制品", "化工品", "纺织品"
                ]
            elif "载货车" in vehicle_model or "中型" in category:
                # 中型载货车适合普通货物
                transportable_cargo_types = [
                    "普通货物", "电子产品", "服装", "家具", 
                    "日用品", "五金制品", "纺织品"
                ]
            elif "轻卡" in vehicle_model or "轻型" in category or "面包车" in vehicle_model:
                # 轻型车辆适合轻货物
                transportable_cargo_types = [
                    "普通货物", "电子产品", "食品", "服装", 
                    "日用品", "药品", "图书"
                ]
            else:
                # 默认只能运输普通货物
                transportable_cargo_types = ["普通货物"]
        
        return cls(
            vehicle_id=data.get("vehicle_id"),
            vehicle_brand=data.get("vehicle_brand", ""),
            vehicle_model=data.get("vehicle_model", ""),
            original_price=data.get("original_price", 0.0),
            purchase_time=data.get("purchase_time"),
            condition=data.get("condition", 1.0),
            fuel_consumption=data.get("fuel_consumption", 0.1),
            residual_value=data.get("residual_value", 0.0),
            max_power=data.get("max_power", 100.0),
            remaining_fuel=data.get("remaining_fuel", 50.0),
            fuel_tank_capacity=data.get("fuel_tank_capacity", 100.0),
            total_mileage=data.get("total_mileage", 0.0),
            last_maintenance_time=data.get("last_maintenance_time"),
            max_carrying_capacity_tons=max_carrying_capacity_tons,
            transportable_cargo_types=transportable_cargo_types
        )
    
    def save_to_file(self, save_name):
        """
        保存车辆数据到文件，遵循数据存储规范
        
        Args:
            save_name (str): 存档名称
            
        Returns:
            str: 保存的文件路径
            
        Raises:
            Exception: 保存失败时抛出异常
        """
        try:
            # 创建存档目录
            save_dir = "vehicles"
            if not os.path.exists(save_dir):
                os.makedirs(save_dir)
            
            # 生成文件名：存档名称.json（遵循数据存储规范）
            filename = f"{save_name}.json"
            filepath = os.path.join(save_dir, filename)
            
            # 保存数据，遵循数据存储规范：只保存必要字段
            save_data = {
                "save_name": save_name,
                "save_time": datetime.now().isoformat(),
                "description": f"车辆存档: {save_name}",
                "version": "1.0",
                "vehicle_data": self.to_dict()  # 车辆数据作为子字段
            }
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(save_data, f, ensure_ascii=False, indent=2)
            
            return filepath
            
        except Exception as e:
            raise Exception(f"保存车辆数据失败: {str(e)}")
    
    @classmethod
    def load_from_file(cls, filepath):
        """
        从文件加载车辆数据，包含数据验证机制
        
        Args:
            filepath (str): 存档文件路径
            
        Returns:
            tuple: (Vehicle对象, 存档信息字典)
            
        Raises:
            Exception: 加载失败时抛出异常
        """
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                save_data = json.load(f)
            
            # 数据验证，遵循数据存储规范
            required_fields = ['save_name', 'save_time', 'version']
            for field in required_fields:
                if field not in save_data:
                    raise ValueError(f"存档文件缺少必要字段：{field}")
            
            # 提取存档信息
            save_info = {
                "save_name": save_data.get("save_name", "未知存档"),
                "save_time": save_data.get("save_time", ""),
                "description": save_data.get("description", ""),
                "version": save_data.get("version", "1.0"),
                "filepath": filepath
            }
            
            # 创建车辆对象
            vehicle_data = save_data.get("vehicle_data", {})
            if vehicle_data:
                vehicle = cls.from_dict(vehicle_data)
            else:
                # 如果没有车辆数据，创建新车辆
                vehicle = cls()
            
            return vehicle, save_info
            
        except json.JSONDecodeError:
            raise Exception("存档文件格式错误，无法解析JSON数据")
        except FileNotFoundError:
            raise Exception("存档文件不存在")
        except Exception as e:
            raise Exception(f"加载车辆数据失败: {str(e)}")

class VehicleFleet:
    """车队管理类，管理公司的所有车辆"""
    
    def __init__(self):
        """初始化车队"""
        self.vehicles = {}  # 使用字典存储，key为vehicle_id
        self.created_time = datetime.now().isoformat()
    
    def add_vehicle(self, vehicle):
        """
        添加车辆到车队
        
        Args:
            vehicle (Vehicle): 车辆对象
            
        Returns:
            bool: 添加成功返回True
        """
        if isinstance(vehicle, Vehicle) and vehicle.vehicle_id not in self.vehicles:
            self.vehicles[vehicle.vehicle_id] = vehicle
            return True
        return False
    
    def remove_vehicle(self, vehicle_id):
        """
        从车队中移除车辆
        
        Args:
            vehicle_id (str): 车辆ID
            
        Returns:
            bool: 移除成功返回True
        """
        if vehicle_id in self.vehicles:
            del self.vehicles[vehicle_id]
            return True
        return False
    
    def get_vehicle(self, vehicle_id):
        """
        获取指定车辆
        
        Args:
            vehicle_id (str): 车辆ID
            
        Returns:
            Vehicle: 车辆对象，如果不存在返回None
        """
        return self.vehicles.get(vehicle_id)
    
    def get_all_vehicles(self):
        """
        获取所有车辆
        
        Returns:
            list: 车辆对象列表
        """
        return list(self.vehicles.values())
    
    def get_fleet_summary(self):
        """
        获取车队概况
        
        Returns:
            dict: 车队统计信息
        """
        if not self.vehicles:
            return {
                "车辆总数": 0,
                "平均车况": "0%",
                "总里程": "0公里",
                "总残值": "¥0.00",
                "需要保养车辆": 0
            }
        
        total_vehicles = len(self.vehicles)
        avg_condition = sum(v.condition for v in self.vehicles.values()) / total_vehicles
        total_mileage = sum(v.total_mileage for v in self.vehicles.values())
        total_value = sum(v.residual_value for v in self.vehicles.values())
        
        # 计算需要保养的车辆数量（车况低于70%）
        need_maintenance = sum(1 for v in self.vehicles.values() if v.condition < 0.7)
        
        return {
            "车辆总数": total_vehicles,
            "平均车况": f"{avg_condition*100:.1f}%",
            "总里程": f"{total_mileage:.1f}公里",
            "总残值": f"¥{total_value:.2f}",
            "需要保养车辆": need_maintenance
        }

def create_new_vehicle(vehicle_brand="", vehicle_model="", original_price=50000.0, 
                       fuel_consumption=0.12, max_power=150.0, fuel_tank_capacity=100.0,
                       condition=1.0, total_mileage=0.0, max_carrying_capacity_tons=10.0,
                       transportable_cargo_types=None):
    """
    创建新的运输车辆
    
    Args:
        vehicle_brand (str): 车辆品牌
        vehicle_model (str): 车辆型号
        original_price (float): 原始价格
        fuel_consumption (float): 每公里油耗
        max_power (float): 最大动力
        fuel_tank_capacity (float): 油箱容量
        condition (float): 车况（0-1）
        total_mileage (float): 总里程
        max_carrying_capacity_tons (float): 最大载重（吨）
        transportable_cargo_types (list): 可运输货物类型列表
        
    Returns:
        Vehicle: 新创建的车辆对象
    """
    # 如果没有指定可运输货物类型，根据车辆类型自动设置
    if transportable_cargo_types is None:
        if max_power >= 400:  # 重型车辆
            transportable_cargo_types = [
                "普通货物", "建材", "机械设备", "原材料", 
                "汽车配件", "五金制品", "化工品", "纺织品"
            ]
        elif max_power >= 200:  # 中型车辆
            transportable_cargo_types = [
                "普通货物", "电子产品", "服装", "家具", 
                "日用品", "五金制品", "纺织品"
            ]
        else:  # 轻型车辆
            transportable_cargo_types = [
                "普通货物", "电子产品", "食品", "服装", 
                "日用品", "药品", "图书"
            ]
    
    vehicle = Vehicle(
        vehicle_brand=vehicle_brand,
        vehicle_model=vehicle_model,
        original_price=original_price,
        condition=condition,
        fuel_consumption=fuel_consumption,
        residual_value=original_price * 0.8,  # 残值为原始价的80%
        max_power=max_power,
        remaining_fuel=fuel_tank_capacity * 0.5,  # 初始油量为油箱容量的50%
        fuel_tank_capacity=fuel_tank_capacity,
        total_mileage=total_mileage,
        max_carrying_capacity_tons=max_carrying_capacity_tons,
        transportable_cargo_types=transportable_cargo_types
    )
    
    return vehicle

def generate_vehicle_id():
    """
    生成16位车辆ID
    
    Returns:
        str: 16位数字字符串
    """
    vehicle_uuid = str(uuid.uuid4()).replace('-', '')[:16]
    vehicle_id = ''.join([c if c.isdigit() else str(ord(c) % 10) for c in vehicle_uuid])
    return vehicle_id[:16].zfill(16)

def validate_vehicle_data(vehicle_data):
    """
    验证车辆数据的有效性
    
    Args:
        vehicle_data (dict): 车辆数据字典
        
    Returns:
        tuple: (是否有效, 错误信息)
    """
    required_fields = ['vehicle_id', 'condition', 'fuel_consumption', 'residual_value']
    
    for field in required_fields:
        if field not in vehicle_data:
            return False, f"缺少必要字段: {field}"
    
    # 验证车辆ID格式
    vehicle_id = vehicle_data.get('vehicle_id', '')
    if len(vehicle_id) != 16 or not vehicle_id.isdigit():
        return False, "车辆ID必须是16位数字"
    
    # 验证车况范围
    condition = vehicle_data.get('condition', 0)
    if not (0 <= condition <= 1):
        return False, "车况必须在0-1之间"
    
    # 验证数值字段为非负数
    numeric_fields = ['fuel_consumption', 'residual_value', 'max_power', 'remaining_fuel', 
                      'total_mileage', 'original_price', 'fuel_tank_capacity']
    for field in numeric_fields:
        value = vehicle_data.get(field, 0)
        if value < 0:
            return False, f"{field}不能为负数"
    
    # 验证油箱容量和剩余油量的关系
    fuel_tank_capacity = vehicle_data.get('fuel_tank_capacity', 0)
    remaining_fuel = vehicle_data.get('remaining_fuel', 0)
    if fuel_tank_capacity > 0 and remaining_fuel > fuel_tank_capacity:
        return False, "剩余油量不能超过油箱容量"
    
    return True, "数据验证通过"

def load_purchasable_vehicles():
    """
    加载可购买的车辆列表
    
    Returns:
        list: 可购买车辆列表，每个元素是一个包含车辆信息的字典
    """
    try:
        vehicles_file = "data/purchasable_vehicles.json"
        
        # 检查文件是否存在
        if not os.path.exists(vehicles_file):
            print(f"警告：可购买车辆文件不存在：{vehicles_file}")
            return []
        
        with open(vehicles_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # 验证数据格式
        if not isinstance(data, dict) or 'vehicles' not in data:
            print("错误：可购买车辆文件格式错误")
            return []
        
        vehicles_list = data['vehicles']
        
        # 验证每个车辆数据
        valid_vehicles = []
        for vehicle_data in vehicles_list:
            if validate_purchasable_vehicle_data(vehicle_data):
                valid_vehicles.append(vehicle_data)
            else:
                print(f"警告：跳过无效的车辆数据：{vehicle_data.get('vehicle_brand', '')} {vehicle_data.get('vehicle_model', '')}")
        
        return valid_vehicles
        
    except json.JSONDecodeError:
        print("错误：可购买车辆文件JSON格式错误")
        return []
    except Exception as e:
        print(f"错误：加载可购买车辆失败：{str(e)}")
        return []

def validate_purchasable_vehicle_data(vehicle_data):
    """
    验证可购买车辆数据的有效性
    
    Args:
        vehicle_data (dict): 车辆数据字典
        
    Returns:
        bool: 是否有效
    """
    required_fields = ['vehicle_brand', 'vehicle_model', 'original_price', 'fuel_consumption', 
                      'max_power', 'fuel_tank_capacity']
    
    # 检查必需字段
    for field in required_fields:
        if field not in vehicle_data:
            return False
    
    # 检查数值字段
    numeric_fields = ['original_price', 'fuel_consumption', 'max_power', 'fuel_tank_capacity', 
                      'condition', 'total_mileage']
    for field in numeric_fields:
        if field in vehicle_data:
            try:
                value = float(vehicle_data[field])
                if value < 0:
                    return False
            except (ValueError, TypeError):
                return False
    
    return True

def create_vehicle_from_template(vehicle_template):
    """
    从模板创建车辆对象
    
    Args:
        vehicle_template (dict): 车辆模板数据
        
    Returns:
        Vehicle: 车辆对象
    """
    return create_new_vehicle(
        vehicle_brand=vehicle_template.get('vehicle_brand', ''),
        vehicle_model=vehicle_template.get('vehicle_model', ''),
        original_price=vehicle_template.get('original_price', 50000.0),
        fuel_consumption=vehicle_template.get('fuel_consumption', 0.12),
        max_power=vehicle_template.get('max_power', 150.0),
        fuel_tank_capacity=vehicle_template.get('fuel_tank_capacity', 100.0),
        condition=vehicle_template.get('condition', 1.0),
        total_mileage=vehicle_template.get('total_mileage', 0.0),
        max_carrying_capacity_tons=vehicle_template.get('max_carrying_capacity_tons'),
        transportable_cargo_types=vehicle_template.get('transportable_cargo_types')
    )
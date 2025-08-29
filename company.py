# -*- coding: utf-8 -*-
"""
疯狂运输 - 公司管理模块
定义运输公司的核心类和功能

@author: PRO
"""

import uuid
import json
import os
from datetime import datetime

# 导入车辆模块，使用安全导入机制
try:
    from vehicle import VehicleFleet  # type: ignore
except ImportError:
    # 如果车辆模块未成功导入，创建一个兼容的空类
    class VehicleFleet:
        def __init__(self):
            self.vehicles = {}
        
        def add_vehicle(self, vehicle):
            """添加车辆到车队"""
            if hasattr(vehicle, 'vehicle_id'):
                self.vehicles[vehicle.vehicle_id] = vehicle
                return True
            return False
        
        def remove_vehicle(self, vehicle_id):
            """从车队中移除车辆"""
            if vehicle_id in self.vehicles:
                del self.vehicles[vehicle_id]
                return True
            return False
        
        def get_vehicle(self, vehicle_id):
            """获取指定车辆"""
            return self.vehicles.get(vehicle_id)
        
        def get_fleet_summary(self):
            """获取车队概况"""
            return {"车辆总数": 0, "平均车况": "0%", "总里程": "0公里", "总残值": "¥0.00", "需要保养车辆": 0}

class TransportCompany:
    """运输公司类，包含公司的基本信息和业务数据"""
    
    def __init__(self, company_id=None, company_name="", current_city="", vehicles=None, orders=None, money=0.0):
        """
        初始化运输公司
        
        Args:
            company_id (str): 公司ID，16位数字字符串
            company_name (str): 公司名称
            current_city (str): 当前所在城市
            vehicles (list): 拥有的车辆列表，每辆车用16位数字表示
            orders (list): 接过的订单列表，每个订单用16位数字表示
            money (float): 现有金额
        """
        self.company_id = company_id if company_id else self.generate_company_id()
        self.company_name = company_name
        self.current_city = current_city
        self.vehicles = vehicles if vehicles else []  # 保持原有的车辆ID列表
        self.orders = orders if orders else []
        self.money = money
        
        # 初始化车队管理
        self.vehicle_fleet = VehicleFleet()
        
        self.created_time = datetime.now().isoformat()
        self.version = "1.0"
    
    def generate_company_id(self):
        """生成16位公司ID"""
        # 生成UUID并取前16位数字字符
        company_uuid = str(uuid.uuid4()).replace('-', '')[:16]
        # 确保是16位数字，如果包含字母则用数字替换
        company_id = ''.join([c if c.isdigit() else str(ord(c) % 10) for c in company_uuid])
        return company_id[:16].zfill(16)  # 确保是16位
    
    def add_vehicle(self, vehicle_id):
        """
        添加车辆
        
        Args:
            vehicle_id (str): 车辆ID，16位数字字符串
            
        Returns:
            bool: 添加成功返回True，失败返回False
        """
        if len(vehicle_id) == 16 and vehicle_id.isdigit() and vehicle_id not in self.vehicles:
            self.vehicles.append(vehicle_id)
            return True
        return False
    
    def remove_vehicle(self, vehicle_id):
        """
        移除车辆
        
        Args:
            vehicle_id (str): 车辆ID
            
        Returns:
            bool: 移除成功返回True，失败返回False
        """
        if vehicle_id in self.vehicles:
            self.vehicles.remove(vehicle_id)
            return True
        return False
    
    def add_order(self, order_id):
        """
        添加订单
        
        Args:
            order_id (str): 订单ID，16位数字字符串
            
        Returns:
            bool: 添加成功返回True，失败返回False
        """
        if len(order_id) == 16 and order_id.isdigit() and order_id not in self.orders:
            self.orders.append(order_id)
            return True
        return False
    
    def remove_order(self, order_id):
        """
        移除订单
        
        Args:
            order_id (str): 订单ID
            
        Returns:
            bool: 移除成功返回True，失败返回False
        """
        if order_id in self.orders:
            self.orders.remove(order_id)
            return True
        return False
    
    def update_money(self, amount):
        """
        更新金额
        
        Args:
            amount (float): 变化金额，正数为增加，负数为减少
        """
        self.money += amount
        if self.money < 0:
            self.money = 0  # 确保金额不为负数
    
    def purchase_vehicle(self, vehicle, purchase_price):
        """
        购买车辆
        
        Args:
            vehicle: 车辆对象
            purchase_price (float): 购买价格
            
        Returns:
            bool: 购买成功返回True
        """
        if self.money >= purchase_price:
            # 检查车辆ID是否已存在
            if vehicle.vehicle_id not in self.vehicles:
                # 扣除购买费用
                self.money -= purchase_price
                
                # 添加车辆ID到列表
                self.vehicles.append(vehicle.vehicle_id)
                
                # 添加车辆到车队
                self.vehicle_fleet.add_vehicle(vehicle)
                
                return True
        return False
    
    def sell_vehicle(self, vehicle_id, sell_price):
        """
        出售车辆
        
        Args:
            vehicle_id (str): 车辆ID
            sell_price (float): 出售价格
            
        Returns:
            bool: 出售成功返回True
        """
        if vehicle_id in self.vehicles:
            # 从车辆列表中移除
            self.vehicles.remove(vehicle_id)
            
            # 从车队中移除
            self.vehicle_fleet.remove_vehicle(vehicle_id)
            
            # 增加资金
            self.money += sell_price
            
            return True
        return False
    
    def get_vehicle_fleet_summary(self):
        """
        获取车队概况
        
        Returns:
            dict: 车队统计信息
        """
        return self.vehicle_fleet.get_fleet_summary()
    
    def get_company_info(self):
        """
        获取公司信息字典
        
        Returns:
            dict: 公司详细信息
        """
        fleet_summary = self.get_vehicle_fleet_summary()
        
        return {
            "公司ID": self.company_id,
            "公司名称": self.company_name,
            "当前城市": self.current_city,
            "拥有车辆数量": len(self.vehicles),
            "车辆列表": self.vehicles,
            "车队概况": fleet_summary,
            "订单数量": len(self.orders),
            "订单列表": self.orders,
            "现有金额": f"¥{self.money:.2f}",
            "创建时间": self.created_time,
            "版本": self.version
        }
    
    def to_dict(self):
        """
        将公司对象转换为字典，用于JSON序列化，包含车辆详细信息和市场订单数据
        
        Returns:
            dict: 公司数据字典
        """
        # 获取车辆详细信息
        vehicles_detail = {}
        if hasattr(self, 'vehicle_fleet') and self.vehicle_fleet:
            for vehicle_id in self.vehicles:
                vehicle = self.vehicle_fleet.get_vehicle(vehicle_id)
                if vehicle:
                    vehicles_detail[vehicle_id] = vehicle.to_dict()
        
        # 获取市场订单数据
        market_orders_data = {}
        try:
            from market_order import get_market_order_manager
            market_manager = get_market_order_manager()
            market_orders_data = market_manager.to_dict()
        except Exception as e:
            print(f"警告：无法获取市场订单数据用于保存: {e}")
        
        return {
            "company_id": self.company_id,
            "company_name": self.company_name,
            "current_city": self.current_city,
            "vehicles": self.vehicles,
            "vehicles_detail": vehicles_detail,  # 车辆详细信息
            "orders": self.orders,
            "money": self.money,
            "created_time": self.created_time,
            "version": self.version,
            "market_orders": market_orders_data  # 新增：市场订单数据
        }
    
    @classmethod
    def from_dict(cls, data):
        """
        从字典创建公司对象，包含车辆详细信息的加载
        
        Args:
            data (dict): 包含公司数据的字典
            
        Returns:
            TransportCompany: 公司对象实例
        """
        # 创建公司对象
        company = cls(
            company_id=data.get("company_id"),
            company_name=data.get("company_name", ""),
            current_city=data.get("current_city", ""),
            vehicles=data.get("vehicles", []),
            orders=data.get("orders", []),
            money=data.get("money", 0.0)
        )
        
        # 加载车辆详细信息
        vehicles_detail = data.get("vehicles_detail", {})
        if vehicles_detail and hasattr(company, 'vehicle_fleet'):
            # 导入Vehicle类（避免循环导入）
            try:
                from vehicle import Vehicle
                for vehicle_id, vehicle_data in vehicles_detail.items():
                    # 从字典创建车辆对象
                    vehicle = Vehicle.from_dict(vehicle_data)
                    # 添加到车队
                    company.vehicle_fleet.add_vehicle(vehicle)
            except ImportError:
                print("警告：无法导入Vehicle模块，跳过车辆详细信息加载")
        
        # 加载市场订单数据
        market_orders_data = data.get("market_orders", {})
        if market_orders_data:
            try:
                from market_order import get_market_order_manager, MarketOrderManager
                # 从字典创建市场订单管理器
                market_manager = MarketOrderManager.from_dict(market_orders_data)
                # 更新全局市场订单管理器
                import market_order
                market_order._market_order_manager = market_manager
                print(f"成功加载 {len(market_manager.orders)} 个市场订单")
            except Exception as e:
                print(f"警告：无法加载市场订单数据: {e}")
        
        return company
    
    def save_to_file(self, save_name):
        """
        保存公司数据到文件，遵循数据存储规范
        
        Args:
            save_name (str): 存档名称
            
        Returns:
            str: 保存的文件路径
            
        Raises:
            Exception: 保存失败时抛出异常
        """
        try:
            # 创建存档目录
            save_dir = "saves"
            if not os.path.exists(save_dir):
                os.makedirs(save_dir)
            
            # 生成文件名：存档名称.json（遵循数据存储规范）
            filename = f"{save_name}.json"
            filepath = os.path.join(save_dir, filename)
            
            # 保存数据，遵循数据存储规范：只保存必要字段
            save_data = {
                "save_name": save_name,
                "save_time": datetime.now().isoformat(),
                "description": f"疯狂运输公司存档: {save_name}",
                "version": "1.0",
                "company_data": self.to_dict()  # 公司数据作为子字段
            }
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(save_data, f, ensure_ascii=False, indent=2)
            
            return filepath
            
        except Exception as e:
            raise Exception(f"保存公司数据失败: {str(e)}")
    
    @classmethod
    def load_from_file(cls, filepath):
        """
        从文件加载公司数据，包含数据验证机制
        
        Args:
            filepath (str): 存档文件路径
            
        Returns:
            tuple: (TransportCompany对象, 存档信息字典)
            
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
            
            # 创建公司对象
            company_data = save_data.get("company_data", {})
            if company_data:
                company = cls.from_dict(company_data)
            else:
                # 如果没有公司数据，创建新公司
                company = cls()
            
            return company, save_info
            
        except json.JSONDecodeError:
            raise Exception("存档文件格式错误，无法解析JSON数据")
        except FileNotFoundError:
            raise Exception("存档文件不存在")
        except Exception as e:
            raise Exception(f"加载公司数据失败: {str(e)}")

def create_new_company(company_name="", city_name="北京", initial_money=10000.0):
    """
    创建新的运输公司
    
    Args:
        company_name (str): 公司名称
        city_name (str): 初始城市名称
        initial_money (float): 初始资金
        
    Returns:
        TransportCompany: 新创建的公司对象
    """
    company = TransportCompany(
        company_name=company_name,
        current_city=city_name,
        money=initial_money
    )
    
    # 初始化一些基础数据
    # 可以在这里添加初始车辆或其他游戏设定
    
    return company

def generate_vehicle_id():
    """
    生成16位车辆ID
    
    Returns:
        str: 16位数字字符串
    """
    vehicle_uuid = str(uuid.uuid4()).replace('-', '')[:16]
    vehicle_id = ''.join([c if c.isdigit() else str(ord(c) % 10) for c in vehicle_uuid])
    return vehicle_id[:16].zfill(16)

def generate_order_id():
    """
    生成16位订单ID
    
    Returns:
        str: 16位数字字符串
    """
    order_uuid = str(uuid.uuid4()).replace('-', '')[:16]
    order_id = ''.join([c if c.isdigit() else str(ord(c) % 10) for c in order_uuid])
    return order_id[:16].zfill(16)

def generate_save_filename(company_name, save_dir="saves"):
    """
    根据公司名称生成存档文件名，如果名称重复则添加顺序数字
    
    Args:
        company_name (str): 公司名称
        save_dir (str): 存档目录
        
    Returns:
        str: 生成的文件名（不包含路径）
    """
    try:
        # 创建存档目录（如果不存在）
        if not os.path.exists(save_dir):
            os.makedirs(save_dir)
        
        # 处理公司名称，移除非法字符
        safe_name = company_name.strip()
        if not safe_name:
            safe_name = "运输公司"
        
        # 移除文件名中的非法字符
        invalid_chars = ['<', '>', ':', '"', '/', '\\', '|', '?', '*']
        for char in invalid_chars:
            safe_name = safe_name.replace(char, '_')
        
        # 检查文件是否存在，如果存在则添加顺序数字
        base_filename = safe_name
        filename = f"{base_filename}.json"
        counter = 1
        
        while os.path.exists(os.path.join(save_dir, filename)):
            filename = f"{base_filename}_{counter}.json"
            counter += 1
        
        return filename
        
    except Exception as e:
        # 如果生成失败，使用默认名称
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return f"运输公司_{timestamp}.json"
# -*- coding: utf-8 -*-
"""
疯狂运输 - 游戏主界面模块
运输公司经营游戏的核心界面

@author: PRO
"""

import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
import os
import random
from datetime import datetime, timedelta

# 导入公司和车辆模块
from company import TransportCompany
from vehicle import Vehicle, VehicleFleet, load_purchasable_vehicles, create_vehicle_from_template
# 导入市场订单模块
from market_order import get_market_order_manager, MarketOrder, get_order_generation_manager
# 导入城市路线模块
from city_route import get_city_route_manager

class GameMainInterface:
    """游戏主界面类，包含市场订单、运营订单、车辆列表和操作按钮"""
    
    def __init__(self, parent, company, main_gui=None):
        """
        初始化游戏主界面
        
        Args:
            parent: 父窗口
            company (TransportCompany): 当前公司对象
            main_gui: 主界面GUI对象的引用，用于退出时返回主界面
        """
        self.parent = parent
        self.company = company
        self.main_gui = main_gui  # 保存主界面引用
        self.window = None
        
        # 获取市场订单管理器
        self.market_order_manager = get_market_order_manager()
        
        # 获取城市路线管理器
        self.city_route_manager = get_city_route_manager()
        
        # 获取订单生成管理器
        self.order_generation_manager = get_order_generation_manager()
        self.order_generation_manager.set_game_interface(self)
        
        # 创建主界面窗口
        self.create_main_window()
        
        # 创建界面布局
        self.create_interface_layout()
        
        # 初始化数据显示
        self.refresh_all_data()
        
        # 启动订单生成定时器
        self.start_order_generation_timer()
        
        # 启动时间更新定时器
        self.start_time_update_timer()
    
    def create_main_window(self):
        """创建主界面窗口"""
        self.window = tk.Toplevel(self.parent) if self.parent else tk.Tk()
        self.window.title(f"疯狂运输 - {self.company.company_name}")
        self.window.geometry("1200x800")
        self.window.resizable(True, True)
        
        # 设置窗口样式
        self.window.configure(bg="#2c3e50")
        
        # 设置窗口居中
        self.center_window()
        
        # 绑定窗口关闭事件
        self.window.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def center_window(self):
        """将窗口居中显示，遵循对话框居中规范"""
        try:
            # 检查窗口是否存在
            if not self.window:
                print("警告：窗口对象不存在，无法居中")
                return
                
            self.window.update_idletasks()
            width = 1200
            height = 800
            
            # 使用安全的方式获取屏幕尺寸
            try:
                screen_width = self.window.winfo_screenwidth()
                screen_height = self.window.winfo_screenheight()
            except (AttributeError, tk.TclError):
                # 如果获取屏幕尺寸失败，使用默认屏幕尺寸
                screen_width = 1920
                screen_height = 1080
            
            x = (screen_width // 2) - (width // 2)
            y = (screen_height // 2) - (height // 2)
            self.window.geometry(f"{width}x{height}+{x}+{y}")
        except Exception as e:
            # 如果居中失败，使用默认位置
            print(f"警告：窗口居中失败，使用默认位置：{e}")
            if self.window:
                try:
                    self.window.geometry("1200x800+100+100")
                except Exception as geo_e:
                    print(f"警告：设置默认位置也失败：{geo_e}")
    
    def create_interface_layout(self):
        """创建界面布局"""
        # 主容器框架
        main_frame = tk.Frame(self.window, bg="#2c3e50")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 顶部标题栏
        self.create_header(main_frame)
        
        # 主内容区域
        content_frame = tk.Frame(main_frame, bg="#2c3e50")
        content_frame.pack(fill=tk.BOTH, expand=True, pady=(10, 0))
        
        # 左侧区域（订单和车辆列表）
        left_frame = tk.Frame(content_frame, bg="#34495e", relief="raised", bd=2)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        # 右侧区域（操作按钮）
        right_frame = tk.Frame(content_frame, bg="#34495e", relief="raised", bd=2)
        right_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=(0, 0))
        
        # 创建左侧内容
        self.create_left_panel(left_frame)
        
        # 创建右侧内容
        self.create_right_panel(right_frame)
    
    def create_header(self, parent):
        """创建顶部标题栏"""
        header_frame = tk.Frame(parent, bg="#34495e", height=80, relief="raised", bd=2)
        header_frame.pack(fill=tk.X)
        header_frame.pack_propagate(False)
        
        # 公司信息区域
        info_frame = tk.Frame(header_frame, bg="#34495e")
        info_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # 公司名称
        company_label = tk.Label(
            info_frame,
            text=f"公司：{self.company.company_name}",
            font=("SimHei", 16, "bold"),
            fg="#ecf0f1",
            bg="#34495e"
        )
        company_label.pack(side=tk.LEFT)
        
        # 公司资金
        self.money_label = tk.Label(
            info_frame,
            text=f"资金：¥{self.company.money:.2f}",
            font=("SimHei", 14),
            fg="#2ecc71",
            bg="#34495e"
        )
        self.money_label.pack(side=tk.LEFT, padx=(30, 0))
        
        # 当前城市
        city_label = tk.Label(
            info_frame,
            text=f"城市：{self.company.current_city}",
            font=("SimHei", 14),
            fg="#3498db",
            bg="#34495e"
        )
        city_label.pack(side=tk.LEFT, padx=(30, 0))
        
        # 时间显示
        self.time_label = tk.Label(
            info_frame,
            text=f"时间：{datetime.now().strftime('%Y-%m-%d %H:%M')}",
            font=("SimHei", 12),
            fg="#95a5a6",
            bg="#34495e"
        )
        self.time_label.pack(side=tk.RIGHT)
    
    def create_left_panel(self, parent):
        """创建左侧面板（订单和车辆列表）"""
        # 市场订单区域（左上）
        market_frame = tk.LabelFrame(
            parent,
            text="📋 市场订单",
            font=("SimHei", 12, "bold"),
            fg="#ecf0f1",
            bg="#34495e",
            relief="groove",
            bd=2
        )
        market_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(10, 5))
        
        self.create_market_orders_list(market_frame)
        
        # 运营订单区域（左中）
        operation_frame = tk.LabelFrame(
            parent,
            text="🚛 运营中订单",
            font=("SimHei", 12, "bold"),
            fg="#ecf0f1",
            bg="#34495e",
            relief="groove",
            bd=2
        )
        operation_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        self.create_operation_orders_list(operation_frame)
        
        # 车辆列表区域（左下）
        vehicles_frame = tk.LabelFrame(
            parent,
            text="🚚 公司车辆",
            font=("SimHei", 12, "bold"),
            fg="#ecf0f1",
            bg="#34495e",
            relief="groove",
            bd=2
        )
        vehicles_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(5, 10))
        
        self.create_vehicles_list(vehicles_frame)
    
    def create_market_orders_list(self, parent):
        """创建市场订单列表"""
        # 创建带滚动条的列表框
        list_frame = tk.Frame(parent, bg="#34495e")
        list_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 滚动条
        scrollbar_market = tk.Scrollbar(list_frame)
        scrollbar_market.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 列表框
        self.market_orders_listbox = tk.Listbox(
            list_frame,
            yscrollcommand=scrollbar_market.set,
            font=("SimHei", 9),
            bg="#ecf0f1",
            fg="#2c3e50",
            selectbackground="#3498db",
            selectforeground="white",
            height=8
        )
        self.market_orders_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_market.config(command=self.market_orders_listbox.yview)
        
        # 双击事件绑定
        self.market_orders_listbox.bind('<Double-Button-1>', self.on_market_order_double_click)
    
    def refresh_market_orders(self):
        """刷新市场订单列表"""
        # 清空列表
        self.market_orders_listbox.delete(0, tk.END)
        
        try:
            # 获取可用的市场订单
            available_orders = self.market_order_manager.get_available_orders()
            
            if not available_orders:
                self.market_orders_listbox.insert(tk.END, "⚠️ 暂无可用市场订单")
                return
            
            # 显示订单信息
            for order_id, order in available_orders.items():
                # 格式化订单信息
                order_display = self.format_market_order_display(order)
                self.market_orders_listbox.insert(tk.END, order_display)
                
        except Exception as e:
            print(f"刷新市场订单失败: {e}")
            self.market_orders_listbox.insert(tk.END, "❌ 加载订单失败")
    
    def format_market_order_display(self, order):
        """
        格式化市场订单显示信息
        展示信息包括：订单id，起始城市，结束城市，总距离，总金额，每公里金额，最大允许时长，订单状态，创建时间，失效时间，货物类型，货物重量
        """
        try:
            # 订单ID（显示前8位）
            order_id_short = order.order_id[:8] + "..."
            
            # 路线信息
            route = f"{order.origin_city}→{order.destination_city}"
            
            # 距离和金额
            distance = f"{order.total_distance:.0f}km"
            amount = f"¥{order.total_amount:.0f}"
            amount_per_km = f"¥{order.amount_per_km:.1f}/km"
            
            # 时长（直接显示小时）
            duration_hours = order.max_duration_hours
            if duration_hours >= 24:
                duration_str = f"{duration_hours//24}天{duration_hours%24}h"
            else:
                duration_str = f"{duration_hours}h"
            
            # 格式化时间显示
            creation_time_str = "未知"
            close_time_str = "未知"
            
            if order.creation_time:
                try:
                    creation_dt = datetime.fromisoformat(order.creation_time)
                    creation_time_str = creation_dt.strftime('%m-%d %H:%M')
                except:
                    creation_time_str = order.creation_time[:16] if len(order.creation_time) > 16 else order.creation_time
            
            if order.close_time:
                try:
                    close_dt = datetime.fromisoformat(order.close_time)
                    close_time_str = close_dt.strftime('%m-%d %H:%M')
                except:
                    close_time_str = order.close_time[:16] if len(order.close_time) > 16 else order.close_time
            
            # 货物信息
            cargo_info = f"{order.cargo_type} {order.cargo_weight_tons}t"
            
            # 状态显示
            status_icon = {
                "待接单": "📄",
                "进行中": "🚚",
                "已完成": "✅",
                "已取消": "❌",
                "已超时": "⏰"
            }.get(order.status, "📄")
            
            # 组装显示文本（分三行显示）
            line1 = f"{status_icon} {order_id_short} | {route} | {distance} | {amount}"
            line2 = f"   {amount_per_km} | 时限{duration_str} | {cargo_info} | {order.status}"
            line3 = f"   创建:{creation_time_str} | 失效:{close_time_str}"
            
            return f"{line1}\n{line2}\n{line3}"
            
        except Exception as e:
            print(f"格式化订单显示失败: {e}")
            return f"❌ 订单数据错误: {order.order_id[:8]}..."
    
    def on_market_order_double_click(self, event):
        """市场订单双击事件处理"""
        selection = self.market_orders_listbox.curselection()
        if selection:
            try:
                # 获取选中的订单
                available_orders = list(self.market_order_manager.get_available_orders().values())
                if selection[0] < len(available_orders):
                    selected_order = available_orders[selection[0]]
                    self.show_order_details(selected_order)
            except Exception as e:
                print(f"获取订单详情失败: {e}")
    
    def show_order_details(self, order):
        """显示订单详细信息"""
        # 格式化时间显示
        creation_time_str = "未知"
        close_time_str = "未知"
        
        if order.creation_time:
            try:
                creation_dt = datetime.fromisoformat(order.creation_time)
                creation_time_str = creation_dt.strftime('%Y-%m-%d %H:%M:%S')
            except:
                creation_time_str = order.creation_time
        
        if order.close_time:
            try:
                close_dt = datetime.fromisoformat(order.close_time)
                close_time_str = close_dt.strftime('%Y-%m-%d %H:%M:%S')
            except:
                close_time_str = order.close_time
        
        details = (
            f"订单详情\n"
            f"\n订单ID: {order.order_id}"
            f"\n起始城市: {order.origin_city} (ID: {order.origin_city_id})"
            f"\n目标城市: {order.destination_city} (ID: {order.destination_city_id})"
            f"\n总距离: {order.total_distance:.1f} 公里"
            f"\n总金额: ¥{order.total_amount:.2f}"
            f"\n每公里金额: ¥{order.amount_per_km:.2f}/km"
            f"\n最大时长: {order.max_duration_hours} 小时"
            f"\n取消罚金: ¥{order.cancel_penalty:.2f}"
            f"\n超时罚金: ¥{order.overtime_penalty_per_km:.2f}/km"
            f"\n货物类型: {order.cargo_type}"
            f"\n货物重量: {order.cargo_weight_tons} 吨"
            f"\n创建时间: {creation_time_str}"
            f"\n失效时间: {close_time_str}"
            f"\n订单状态: {order.status}"
        )
        
        messagebox.showinfo("订单详情", details)
    
    def create_operation_orders_list(self, parent):
        """创建运营中订单列表"""
        # 创建带滚动条的列表框
        list_frame = tk.Frame(parent, bg="#34495e")
        list_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 滚动条
        scrollbar_operation = tk.Scrollbar(list_frame)
        scrollbar_operation.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 列表框
        self.operation_orders_listbox = tk.Listbox(
            list_frame,
            yscrollcommand=scrollbar_operation.set,
            font=("SimHei", 10),
            bg="#ecf0f1",
            fg="#2c3e50",
            selectbackground="#e67e22",
            selectforeground="white",
            height=6
        )
        self.operation_orders_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_operation.config(command=self.operation_orders_listbox.yview)
        
        # 添加示例数据（后续会替换为真实数据）
        if len(self.company.orders) == 0:
            # 如果没有运营订单，显示提示信息
            self.operation_orders_listbox.insert(tk.END, "暂无运营中的订单")
        else:
            # 显示实际的运营订单
            for order_id in self.company.orders:
                self.operation_orders_listbox.insert(tk.END, f"运营订单#{order_id}")
    
    def create_vehicles_list(self, parent):
        """创建车辆列表"""
        # 创建带滚动条的列表框
        list_frame = tk.Frame(parent, bg="#34495e")
        list_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 滚动条
        scrollbar_vehicles = tk.Scrollbar(list_frame)
        scrollbar_vehicles.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 列表框
        self.vehicles_listbox = tk.Listbox(
            list_frame,
            yscrollcommand=scrollbar_vehicles.set,
            font=("SimHei", 10),
            bg="#ecf0f1",
            fg="#2c3e50",
            selectbackground="#27ae60",
            selectforeground="white",
            height=6
        )
        self.vehicles_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_vehicles.config(command=self.vehicles_listbox.yview)
        
        # 显示车辆信息
        self.refresh_vehicles_list()
    
    def create_right_panel(self, parent):
        """创建右侧操作按钮面板"""
        # 设置右侧面板宽度
        parent.config(width=250)
        
        # 按钮容器
        buttons_frame = tk.Frame(parent, bg="#34495e")
        buttons_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # 标题
        title_label = tk.Label(
            buttons_frame,
            text="🎮 游戏操作",
            font=("SimHei", 14, "bold"),
            fg="#ecf0f1",
            bg="#34495e"
        )
        title_label.pack(pady=(0, 20))
        
        # 订单操作按钮组
        order_group = tk.LabelFrame(
            buttons_frame,
            text="订单操作",
            font=("SimHei", 11, "bold"),
            fg="#ecf0f1",
            bg="#34495e",
            relief="groove",
            bd=1
        )
        order_group.pack(fill=tk.X, pady=(0, 15))
        
        # 接受订单按钮
        self.accept_order_btn = self.create_operation_button(
            order_group,
            "📋 接受订单",
            "#27ae60",
            "#2ecc71",
            self.accept_order
        )
        
        # 放弃订单按钮
        self.abandon_order_btn = self.create_operation_button(
            order_group,
            "❌ 放弃订单",
            "#e74c3c",
            "#ec7063",
            self.abandon_order
        )
        
        # 车辆操作按钮组
        vehicle_group = tk.LabelFrame(
            buttons_frame,
            text="车辆操作",
            font=("SimHei", 11, "bold"),
            fg="#ecf0f1",
            bg="#34495e",
            relief="groove",
            bd=1
        )
        vehicle_group.pack(fill=tk.X, pady=(0, 15))
        
        # 购买车辆按钮
        self.buy_vehicle_btn = self.create_operation_button(
            vehicle_group,
            "🚚 购买车辆",
            "#3498db",
            "#5dade2",
            self.buy_vehicle
        )
        
        # 出售车辆按钮
        self.sell_vehicle_btn = self.create_operation_button(
            vehicle_group,
            "💰 出售车辆",
            "#f39c12",
            "#f7c02b",
            self.sell_vehicle
        )
        
        # 游戏操作按钮组
        game_group = tk.LabelFrame(
            buttons_frame,
            text="游戏操作",
            font=("SimHei", 11, "bold"),
            fg="#ecf0f1",
            bg="#34495e",
            relief="groove",
            bd=1
        )
        game_group.pack(fill=tk.X, pady=(0, 15))
        
        # 保存游戏按钮
        self.save_game_btn = self.create_operation_button(
            game_group,
            "💾 保存游戏",
            "#9b59b6",
            "#bb7cbf",
            self.save_game
        )
        
        # 退出游戏按钮
        self.exit_game_btn = self.create_operation_button(
            game_group,
            "🚪 退出游戏",
            "#95a5a6",
            "#b2bec3",
            self.exit_game
        )
    
    def create_operation_button(self, parent, text, bg_color, hover_color, command):
        """
        创建操作按钮，遵循GUI规范
        
        Args:
            parent: 父容器
            text: 按钮文本
            bg_color: 背景颜色
            hover_color: 悬停颜色
            command: 按钮命令
            
        Returns:
            tk.Button: 创建的按钮对象
        """
        button = tk.Button(
            parent,
            text=text,
            command=command,
            font=("SimHei", 11, "bold"),
            fg="white",
            bg=bg_color,
            activebackground=hover_color,
            activeforeground="white",
            relief="raised",  # 立体效果
            bd=3,            # 边框宽度
            width=20,
            height=2,        # 按照规范设置按钮尺寸
            cursor="hand2"   # 悬停光标
        )
        button.pack(fill=tk.X, pady=5, padx=10)
        
        # 按钮悬停效果
        def on_enter(e):
            button.config(bg=hover_color)
        
        def on_leave(e):
            button.config(bg=bg_color)
        
        button.bind("<Enter>", on_enter)
        button.bind("<Leave>", on_leave)
        
        return button
    
    def refresh_all_data(self):
        """刷新所有数据显示"""
        self.refresh_company_info()
        self.refresh_market_orders()  # 刷新市场订单
        self.refresh_vehicles_list()
        self.refresh_orders_list()
    
    def refresh_company_info(self):
        """刷新公司信息显示"""
        if hasattr(self, 'money_label'):
            self.money_label.config(text=f"资金：¥{self.company.money:.2f}")
        
        # 更新时间显示
        if hasattr(self, 'time_label'):
            current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            self.time_label.config(text=f"时间：{current_time}")
    
    def refresh_vehicles_list(self):
        """刷新车辆列表显示，展示详细的车辆信息"""
        if hasattr(self, 'vehicles_listbox'):
            self.vehicles_listbox.delete(0, tk.END)
            
            if len(self.company.vehicles) == 0:
                self.vehicles_listbox.insert(tk.END, "暂无车辆，请购买车辆")
            else:
                # 获取车队信息
                if hasattr(self.company, 'vehicle_fleet'):
                    fleet_summary = self.company.vehicle_fleet.get_fleet_summary()
                    summary_text = f"🚛 车队概况 | 总数：{fleet_summary['车辆总数']} | 平均车况：{fleet_summary['平均车况']} | 总残值：{fleet_summary['总残值']}"
                    self.vehicles_listbox.insert(tk.END, summary_text)
                    self.vehicles_listbox.insert(tk.END, "=" * 80)
                
                # 显示每辆车的详细信息
                for i, vehicle_id in enumerate(self.company.vehicles, 1):
                    if hasattr(self.company, 'vehicle_fleet'):
                        vehicle = self.company.vehicle_fleet.get_vehicle(vehicle_id)
                        if vehicle:
                            # 格式化购入时间
                            purchase_time = "未知"
                            if vehicle.purchase_time:
                                try:
                                    from datetime import datetime
                                    dt = datetime.fromisoformat(vehicle.purchase_time.replace('Z', '+00:00'))
                                    purchase_time = dt.strftime('%Y-%m-%d')
                                except:
                                    purchase_time = vehicle.purchase_time[:10]
                            
                            # 构建详细的车辆信息显示
                            # 第一行：基本信息（品牌、型号、ID）
                            line1 = f"🚗 [{i}] {vehicle.vehicle_brand} {vehicle.vehicle_model} | ID: {vehicle_id[:8]}..."
                            self.vehicles_listbox.insert(tk.END, line1)
                            
                            # 第二行：财务信息（原价、残值、购入时间）
                            line2 = f"    💰 原价：¥{vehicle.original_price:.0f} | 残值：¥{vehicle.residual_value:.0f} | 购入：{purchase_time}"
                            self.vehicles_listbox.insert(tk.END, line2)
                            
                            # 第三行：车况和性能信息
                            line3 = f"    ⚙️ 车况：{vehicle.condition*100:.1f}% | 动力：{vehicle.max_power:.0f}马力 | 油耗：{vehicle.fuel_consumption:.2f}L/km"
                            self.vehicles_listbox.insert(tk.END, line3)
                            
                            # 第四行：油量和里程信息
                            fuel_percentage = (vehicle.remaining_fuel / vehicle.fuel_tank_capacity * 100) if vehicle.fuel_tank_capacity > 0 else 0
                            line4 = f"    ⛽ 油量：{vehicle.remaining_fuel:.1f}L/{vehicle.fuel_tank_capacity:.1f}L ({fuel_percentage:.0f}%) | 里程：{vehicle.total_mileage:.0f}km"
                            self.vehicles_listbox.insert(tk.END, line4)
                            
                            # 第五行：最大载重和可运输货物类型
                            cargo_types_display = '、'.join(vehicle.transportable_cargo_types[:3])  # 只显示前3种，避免太长
                            if len(vehicle.transportable_cargo_types) > 3:
                                cargo_types_display += f"等{len(vehicle.transportable_cargo_types)}种"
                            line5 = f"    📦 载重：{vehicle.max_carrying_capacity_tons:.1f}吨 | 可运输：{cargo_types_display}"
                            self.vehicles_listbox.insert(tk.END, line5)
                            
                            # 添加分隔线（最后一辆车除外）
                            if i < len(self.company.vehicles):
                                self.vehicles_listbox.insert(tk.END, "    " + "-" * 60)
                    else:
                        # 如果没有车队管理，显示简单信息
                        self.vehicles_listbox.insert(tk.END, f"🚗 [{i}] 车辆#{vehicle_id}")
    
    def refresh_orders_list(self):
        """刷新订单列表显示"""
        if hasattr(self, 'operation_orders_listbox'):
            self.operation_orders_listbox.delete(0, tk.END)
            
            if len(self.company.orders) == 0:
                self.operation_orders_listbox.insert(tk.END, "暂无运营中的订单")
            else:
                for order_id in self.company.orders:
                    self.operation_orders_listbox.insert(tk.END, f"运营订单#{order_id}")
    
    # ==================== 订单生成相关方法 ====================
    
    def start_order_generation_timer(self):
        """启动订单生成定时器"""
        self.order_generation_manager.start_order_generation_timer(self.window)
    
    def start_time_update_timer(self):
        """启动时间更新定时器"""
        if not self.window:
            print("警告：窗口对象不存在，无法启动时间更新定时器")
            return
            
        self.update_time_display()
        # 每30秒更新一次时间和公司信息
        try:
            self.time_update_timer = self.window.after(30000, self.start_time_update_timer)
        except Exception as e:
            print(f"警告：启动时间更新定时器失败：{e}")
    
    def update_time_display(self):
        """更新时间显示和公司信息，同时清理过期的市场订单"""
        try:
            # 更新时间显示
            if hasattr(self, 'time_label') and self.time_label:
                current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                self.time_label.config(text=f"时间：{current_time}")
            
            # 更新公司资金显示
            if hasattr(self, 'money_label') and self.money_label:
                self.money_label.config(text=f"资金：¥{self.company.money:.2f}")
            
            # 清理过期的市场订单（每次时间更新时检查）
            if hasattr(self, 'market_order_manager') and self.market_order_manager:
                cleanup_result = self.market_order_manager.clear_expired_orders()
                if cleanup_result['expired_count'] > 0:
                    print(f"ℹ️ 市场订单失效通知: {cleanup_result['expired_count']} 个订单已超时并移除")
            
            # 定期刷新市场订单列表（每次时间更新时也刷新订单）
            if hasattr(self, 'refresh_market_orders'):
                self.refresh_market_orders()
                
        except Exception as e:
            print(f"更新时间显示失败: {e}")
    
    # ==================== 按钮事件处理方法（暂时只实现占位功能）====================
    
    def accept_order(self):
        """接受订单（占位方法）"""
        messagebox.showinfo("功能提示", "接受订单功能正在开发中...")
    
    def abandon_order(self):
        """放弃订单（占位方法）"""
        messagebox.showinfo("功能提示", "放弃订单功能正在开发中...")
    
    def buy_vehicle(self):
        """购买车辆功能"""
        try:
            # 加载可购买的车辆列表
            vehicles_list = load_purchasable_vehicles()
            
            if not vehicles_list:
                messagebox.showwarning("无车辆数据", "未找到可购买的车辆数据！\n\n请检查 data/purchasable_vehicles.json 文件是否存在。")
                return
            
            # 创建车辆选择对话框
            vehicle_dialog = VehicleSelectionDialog(self.window, vehicles_list)
            selected_vehicle_data = vehicle_dialog.get_result()
            
            if selected_vehicle_data:
                # 创建车辆对象
                vehicle = create_vehicle_from_template(selected_vehicle_data)
                purchase_price = selected_vehicle_data['original_price']
                
                # 检查公司资金
                if self.company.money < purchase_price:
                    messagebox.showwarning(
                        "资金不足", 
                        f"购买车辆需要¥{purchase_price:.2f}\n"
                        f"但公司当前资金仅有¥{self.company.money:.2f}\n\n"
                        f"资金不足，无法购买！"
                    )
                    return
                
                # 确认购买
                # 获取载重和货物类型信息
                max_carrying_capacity = selected_vehicle_data.get('max_carrying_capacity_tons', 10.0)
                transportable_cargo_types = selected_vehicle_data.get('transportable_cargo_types', ['普通货物'])
                cargo_types_display = '、'.join(transportable_cargo_types[:3])  # 只显示前3种
                if len(transportable_cargo_types) > 3:
                    cargo_types_display += f"等{len(transportable_cargo_types)}种"
                
                confirm_msg = (
                    f"确认购买以下车辆吗？\n\n"
                    f"车辆品牌：{selected_vehicle_data['vehicle_brand']}\n"
                    f"车辆型号：{selected_vehicle_data['vehicle_model']}\n"
                    f"购买价格：¥{purchase_price:.2f}\n"
                    f"油耗：{selected_vehicle_data['fuel_consumption']:.2f}升/公里\n"
                    f"动力：{selected_vehicle_data['max_power']:.1f}马力\n"
                    f"油箱：{selected_vehicle_data['fuel_tank_capacity']:.1f}升\n"
                    f"最大载重：{max_carrying_capacity:.1f}吨\n"
                    f"可运输货物：{cargo_types_display}\n\n"
                    f"购买后剩余资金：¥{self.company.money - purchase_price:.2f}"
                )
                
                result = messagebox.askyesno("确认购买", confirm_msg)
                
                if result:
                    # 执行购买
                    success = self.company.purchase_vehicle(vehicle, purchase_price)
                    
                    if success:
                        # 购买成功
                        messagebox.showinfo(
                            "购买成功", 
                            f"车辆购买成功！\n\n"
                            f"车辆ID：{vehicle.vehicle_id}\n"
                            f"车辆品牌：{vehicle.vehicle_brand}\n"
                            f"车辆型号：{vehicle.vehicle_model}\n"
                            f"支付金额：¥{purchase_price:.2f}\n"
                            f"剩余资金：¥{self.company.money:.2f}\n\n"
                            f"车辆已加入您的车队！"
                        )
                        
                        # 刷新界面数据
                        self.refresh_all_data()
                    else:
                        messagebox.showerror("购买失败", "车辆购买失败，请重试！")
                
        except Exception as e:
            messagebox.showerror("购买失败", f"购买车辆时发生错误：\n{str(e)}")
    
    def sell_vehicle(self):
        """出售车辆（占位方法）"""
        messagebox.showinfo("功能提示", "出售车辆功能正在开发中...")
    
    def save_game(self):
        """保存游戏，弹窗让用户输入存档文件名"""
        try:
            # 获取当前存档文件名作为默认值
            default_filename = f"{self.company.company_name}_游戏存档"
            print(f"[DEBUG] GameMainInterface.save_game: 生成默认文件名: '{default_filename}'")
            
            # 创建存档文件名输入对话框
            save_dialog = SaveGameDialog(self.window, default_filename)
            filename = save_dialog.get_result()
            print(f"[DEBUG] GameMainInterface.save_game: 从对话框获取的文件名: '{filename}'")
            
            if filename:  # 用户没有取消
                # 保存游戏
                print(f"[DEBUG] GameMainInterface.save_game: 正在使用文件名 '{filename}' 保存游戏")
                filepath = self.company.save_to_file(filename)
                messagebox.showinfo("保存成功", f"游戏已保存到：\n{filepath}")
            else:
                print(f"[DEBUG] GameMainInterface.save_game: 用户取消了保存操作")
            # 如果filename为None，说明用户取消了保存，不做任何操作
            
        except Exception as e:
            messagebox.showerror("保存失败", f"保存游戏时发生错误：\n{str(e)}")
    
    def exit_game(self):
        """退出游戏，支持返回主界面或完全退出"""
        result = messagebox.askyesnocancel(
            "退出确认",
            "是否保存游戏后退出？\n\n点击'是'保存并退出\n点击'否'直接退出\n点击'取消'继续游戏",
            icon='warning'
        )
        
        if result is True:  # 保存并退出
            # 使用与save_game相同的对话框逻辑
            try:
                # 获取当前存档文件名作为默认值
                default_filename = f"{self.company.company_name}_自动存档"
                
                # 创建存档文件名输入对话框
                save_dialog = SaveGameDialog(self.window, default_filename)
                filename = save_dialog.get_result()
                
                if filename:  # 用户没有取消
                    # 保存游戏
                    self.company.save_to_file(filename)
                    messagebox.showinfo("保存成功", "游戏已自动保存")
                    self._exit_to_main_or_quit()
                else:
                    # 用户取消了保存，不退出游戏
                    return
            except Exception as e:
                messagebox.showerror("保存失败", f"自动保存失败：\n{str(e)}")
                # 保存失败时也不退出，让用户决定是否再次尝试
                return
        elif result is False:  # 直接退出
            self._exit_to_main_or_quit()
        # result is None 表示取消，不做任何操作
    
    def _exit_to_main_or_quit(self):
        """退出到主界面或完全退出程序"""
        # 先销毁游戏窗口
        if self.window:
            try:
                self.window.destroy()
            except Exception as e:
                print(f"警告：销毁游戏窗口失败：{e}")
        
        # 如果有主界面引用，显示主界面
        if self.main_gui and hasattr(self.main_gui, 'root'):
            try:
                # 显示主界面
                self.main_gui.root.deiconify()
                self.main_gui.root.lift()
                self.main_gui.root.focus_force()
                # 清除游戏界面引用
                self.main_gui.game_interface = None
            except Exception as e:
                print(f"显示主界面失败：{e}")
                # 如果无法显示主界面，退出程序
                if hasattr(self.main_gui, 'root'):
                    self.main_gui.root.quit()
        else:
            # 没有主界面引用，完全退出程序
            if self.parent:
                self.parent.quit()
            else:
                import sys
                sys.exit(0)
    
    def on_closing(self):
        """窗口关闭事件处理"""
        self.exit_game()
    
    def show(self):
        """显示游戏界面"""
        if self.window:
            self.window.deiconify()  # 显示窗口
            self.window.lift()       # 置顶窗口
            self.window.focus_force() # 强制获取焦点
    
    def hide(self):
        """隐藏游戏界面"""
        if self.window:
            self.window.withdraw()
    
    def destroy(self):
        """销毁游戏界面"""
        # 停止订单生成定时器
        if hasattr(self, 'order_generation_manager') and self.order_generation_manager:
            self.order_generation_manager.stop_order_generation_timer(self.window)
        
        # 停止时间更新定时器
        if hasattr(self, 'time_update_timer') and self.time_update_timer and self.window:
            try:
                self.window.after_cancel(self.time_update_timer)
            except Exception as e:
                print(f"警告：取消时间更新定时器失败：{e}")
            self.time_update_timer = None
            print("时间更新定时器已停止")
        
        if self.window:
            try:
                self.window.destroy()
            except Exception as e:
                print(f"警告：销毁窗口失败：{e}")
            self.window = None

class SaveGameDialog:
    """存档文件名输入对话框"""
    
    def __init__(self, parent, default_filename=""):
        """
        初始化存档文件名输入对话框
        
        Args:
            parent: 父窗口
            default_filename (str): 默认文件名
        """
        self.parent = parent
        self.default_filename = default_filename
        self.result = None
        
        # 创建对话框窗口
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("保存游戏")
        self.dialog.geometry("450x250")
        self.dialog.resizable(False, False)
        
        # 设置为模态窗口
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # 绑定窗口关闭事件
        self.dialog.protocol("WM_DELETE_WINDOW", self.cancel)
        
        # 居中显示
        self.center_dialog()
        
        # 创建界面
        self.create_widgets()
    
    def center_dialog(self):
        """将对话框居中显示，遵循对话框居中规范"""
        try:
            self.dialog.update_idletasks()
            width = 450
            height = 250
            
            # 使用安全的方式获取屏幕尺寸
            try:
                screen_width = self.dialog.winfo_screenwidth()
                screen_height = self.dialog.winfo_screenheight()
            except Exception:
                # 如果获取失败，使用默认屏幕尺寸
                screen_width = 1920
                screen_height = 1080
            
            x = (screen_width // 2) - (width // 2)
            y = (screen_height // 2) - (height // 2)
            self.dialog.geometry(f"{width}x{height}+{x}+{y}")
        except Exception as e:
            # 如果居中失败，使用默认位置
            print(f"警告：对话框居中失败，使用默认位置：{e}")
            self.dialog.geometry("450x250+100+100")
    
    def create_widgets(self):
        """创建对话框控件"""
        # 主框架
        main_frame = tk.Frame(self.dialog, bg="#ecf0f1", padx=30, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 标题
        title_label = tk.Label(
            main_frame, 
            text="💾 保存游戏存档", 
            font=("SimHei", 16, "bold"), 
            fg="#2c3e50", 
            bg="#ecf0f1"
        )
        title_label.pack(pady=(0, 20))
        
        # 提示信息
        info_label = tk.Label(
            main_frame,
            text="请输入存档文件名：",
            font=("SimHei", 12),
            fg="#2c3e50",
            bg="#ecf0f1"
        )
        info_label.pack(anchor="w", pady=(0, 8))
        
        # 文件名输入框
        # 确保default_filename不为空
        if not self.default_filename:
            self.default_filename = "新游戏存档"
        
        # 创建StringVar并设置默认值
        self.filename_var = tk.StringVar()
        self.filename_var.set(self.default_filename)
        
        self.filename_entry = tk.Entry(
            main_frame,
            textvariable=self.filename_var,
            font=("SimHei", 12),
            width=35,
            relief="solid",
            bd=1
        )
        self.filename_entry.pack(fill=tk.X, pady=(0, 8))
        
        # 确保Entry框显示默认值
        self.filename_entry.delete(0, tk.END)
        self.filename_entry.insert(0, self.default_filename)
        
        # 设置焦点并全选文字
        self.filename_entry.focus_set()
        self.filename_entry.select_range(0, tk.END)
        
        # 绑定回车键事件
        self.filename_entry.bind('<Return>', lambda e: self.save_game())
        
        # 注意事项
        note_label = tk.Label(
            main_frame,
            text="注意：文件名不需要包含.json后缀，系统会自动添加。",
            font=("SimHei", 9),
            fg="#7f8c8d",
            bg="#ecf0f1",
            wraplength=380
        )
        note_label.pack(pady=(0, 15))
        
        # 按钮框架
        btn_frame = tk.Frame(main_frame, bg="#ecf0f1")
        btn_frame.pack(fill=tk.X)
        
        # 按钮容器，用于居中
        button_container = tk.Frame(btn_frame, bg="#ecf0f1")
        button_container.pack()
        
        # 保存按钮（遵循GUI规范）
        save_btn = tk.Button(
            button_container,
            text="💾 保存",
            command=self.save_game,
            bg="#4CAF50",  # 遵循规范的绿色
            fg="white",
            font=("SimHei", 12, "bold"),
            width=12,
            height=2,
            relief="raised",
            bd=3,
            cursor="hand2"
        )
        save_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        # 取消按钮
        cancel_btn = tk.Button(
            button_container,
            text="取消",
            command=self.cancel,
            bg="#f44336",  # 遵循规范的红色
            fg="white",
            font=("SimHei", 12, "bold"),
            width=12,
            height=2,
            relief="raised",
            bd=3,
            cursor="hand2"
        )
        cancel_btn.pack(side=tk.LEFT)
        
        # 按钮悬停效果
        def on_save_enter(e):
            save_btn.config(bg="#66BB6A")
        def on_save_leave(e):
            save_btn.config(bg="#4CAF50")
        
        def on_cancel_enter(e):
            cancel_btn.config(bg="#EF5350")
        def on_cancel_leave(e):
            cancel_btn.config(bg="#f44336")
        
        save_btn.bind("<Enter>", on_save_enter)
        save_btn.bind("<Leave>", on_save_leave)
        cancel_btn.bind("<Enter>", on_cancel_enter)
        cancel_btn.bind("<Leave>", on_cancel_leave)
    
    def save_game(self):
        """保存游戏"""
        # 获取文件名，使用多种方式确保获取成功
        filename_from_var = self.filename_var.get().strip()
        filename_from_entry = self.filename_entry.get().strip()
        
        # 优先使用StringVar的值，如果为空则使用Entry直接获取的值
        filename = filename_from_var if filename_from_var else filename_from_entry
        
        print(f"[DEBUG] SaveGameDialog.save_game:")
        print(f"  - 默认文件名: '{self.default_filename}'")
        print(f"  - StringVar获取: '{filename_from_var}'")
        print(f"  - Entry直接获取: '{filename_from_entry}'")
        print(f"  - 最终使用文件名: '{filename}'")
        
        # 验证文件名
        if not filename:
            messagebox.showerror("错误", "请输入存档文件名！")
            self.filename_entry.focus_set()
            return
        
        # 检查文件名合法性（遵循存档文件命名规范）
        import re
        # 移除非法字符，替换为安全字符
        safe_filename = re.sub(r'[<>:"/\|?*]', '_', filename)
        if safe_filename != filename:
            result = messagebox.askyesno(
                "文件名调整",
                f"文件名包含非法字符，将自动调整为：\n{safe_filename}\n\n是否继续保存？"
            )
            if not result:
                self.filename_entry.focus_set()
                return
            filename = safe_filename
        
        self.result = filename
        print(f"[DEBUG] SaveGameDialog: 设置结果文件名: '{filename}'")
        self.dialog.destroy()
    
    def cancel(self):
        """取消保存"""
        self.result = None
        self.dialog.destroy()
    
    def get_result(self):
        """获取结果"""
        self.dialog.wait_window()
        return self.result

class VehicleSelectionDialog:
    """车辆选择对话框"""
    
    def __init__(self, parent, vehicles_list):
        """
        初始化车辆选择对话框
        
        Args:
            parent: 父窗口
            vehicles_list: 可购买车辆列表
        """
        self.parent = parent
        self.vehicles_list = vehicles_list
        self.result = None
        self.selected_vehicle = None
        
        # 创建对话框窗口
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("选择购买车辆")
        self.dialog.geometry("800x600")
        self.dialog.resizable(True, True)
        
        # 设置为模态窗口
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # 绑定窗口关闭事件
        self.dialog.protocol("WM_DELETE_WINDOW", self.cancel)
        
        # 居中显示
        self.center_dialog()
        
        # 创建界面
        self.create_widgets()
    
    def center_dialog(self):
        """将对话框居中显示，遵循对话框居中规范"""
        try:
            self.dialog.update_idletasks()
            width = 800
            height = 600
            
            # 使用安全的方式获取屏幕尺寸
            try:
                screen_width = self.dialog.winfo_screenwidth()
                screen_height = self.dialog.winfo_screenheight()
            except Exception:
                # 如果获取失败，使用默认屏幕尺寸
                screen_width = 1920
                screen_height = 1080
            
            x = (screen_width // 2) - (width // 2)
            y = (screen_height // 2) - (height // 2)
            self.dialog.geometry(f"{width}x{height}+{x}+{y}")
        except Exception as e:
            # 如果居中失败，使用默认位置
            print(f"警告：对话框居中失败，使用默认位置：{e}")
            self.dialog.geometry("800x600+100+100")
    
    def create_widgets(self):
        """创建对话框控件"""
        # 主框架
        main_frame = tk.Frame(self.dialog, bg="#ecf0f1", padx=20, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 标题
        title_label = tk.Label(
            main_frame, 
            text="选择要购买的车辆", 
            font=("SimHei", 16, "bold"), 
            fg="#2c3e50", 
            bg="#ecf0f1"
        )
        title_label.pack(pady=(0, 20))
        
        # 车辆列表框架
        list_frame = tk.Frame(main_frame, bg="#ecf0f1")
        list_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 20))
        
        # 滚动条
        scrollbar = tk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 车辆列表
        self.vehicles_listbox = tk.Listbox(
            list_frame,
            yscrollcommand=scrollbar.set,
            font=("SimHei", 10),
            bg="white",
            fg="#2c3e50",
            selectbackground="#3498db",
            selectforeground="white",
            height=15
        )
        self.vehicles_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.vehicles_listbox.yview)
        
        # 绑定选择事件
        self.vehicles_listbox.bind('<<ListboxSelect>>', self.on_vehicle_select)
        self.vehicles_listbox.bind('<Double-Button-1>', self.on_double_click)
        
        # 填充车辆数据
        self.populate_vehicles_list()
        
        # 车辆详细信息框架
        info_frame = tk.Frame(main_frame, bg="#ecf0f1")
        info_frame.pack(fill=tk.X, pady=(0, 20))
        
        # 车辆详细信息标签
        self.info_label = tk.Label(
            info_frame,
            text="请选择一辆车查看详细信息",
            font=("SimHei", 11),
            fg="#7f8c8d",
            bg="#ecf0f1",
            justify=tk.LEFT,
            anchor="w"
        )
        self.info_label.pack(fill=tk.X)
        
        # 按钮框架
        btn_frame = tk.Frame(main_frame, bg="#ecf0f1")
        btn_frame.pack(fill=tk.X)
        
        # 按钮容器，用于居中
        button_container = tk.Frame(btn_frame, bg="#ecf0f1")
        button_container.pack()
        
        # 购买按钮（遵循SUI规范）
        self.buy_btn = tk.Button(
            button_container,
            text="购买车辆",
            command=self.buy_vehicle,
            bg="#4CAF50",  # 遵循规范的绿色
            fg="white",
            font=("SimHei", 12, "bold"),
            width=12,
            height=2,
            relief="raised",
            bd=3,
            cursor="hand2",
            state="disabled"  # 初始状态为禁用
        )
        self.buy_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        cancel_btn = tk.Button(
            button_container,
            text="取消",
            command=self.cancel,
            bg="#f44336",  # 遵循规范的红色
            fg="white",
            font=("SimHei", 12, "bold"),
            width=12,
            height=2,
            relief="raised",
            bd=3,
            cursor="hand2"
        )
        cancel_btn.pack(side=tk.LEFT)
        
        # 按钮悬停效果
        def on_buy_enter(e):
            if self.buy_btn['state'] != 'disabled':
                self.buy_btn.config(bg="#66BB6A")
        def on_buy_leave(e):
            if self.buy_btn['state'] != 'disabled':
                self.buy_btn.config(bg="#4CAF50")
        
        def on_cancel_enter(e):
            cancel_btn.config(bg="#EF5350")
        def on_cancel_leave(e):
            cancel_btn.config(bg="#f44336")
        
        self.buy_btn.bind("<Enter>", on_buy_enter)
        self.buy_btn.bind("<Leave>", on_buy_leave)
        cancel_btn.bind("<Enter>", on_cancel_enter)
        cancel_btn.bind("<Leave>", on_cancel_leave)
    
    def populate_vehicles_list(self):
        """填充车辆列表"""
        for i, vehicle_data in enumerate(self.vehicles_list):
            display_text = f"{vehicle_data['vehicle_brand']} {vehicle_data['vehicle_model']} - ¥{vehicle_data['original_price']:.0f}"
            self.vehicles_listbox.insert(tk.END, display_text)
    
    def on_vehicle_select(self, event):
        """车辆选择事件"""
        selection = self.vehicles_listbox.curselection()
        if selection:
            index = selection[0]
            self.selected_vehicle = self.vehicles_list[index]
            self.update_vehicle_info()
            self.buy_btn.config(state="normal")
    
    def on_double_click(self, event):
        """双击事件，直接购买"""
        if self.selected_vehicle:
            self.buy_vehicle()
    
    def update_vehicle_info(self):
        """更新车辆详细信息"""
        if self.selected_vehicle:
            # 获取载重信息
            max_carrying_capacity = self.selected_vehicle.get('max_carrying_capacity_tons', 10.0)
            
            # 获取可运输货物类型
            transportable_cargo_types = self.selected_vehicle.get('transportable_cargo_types', ['普通货物'])
            cargo_types_display = '、'.join(transportable_cargo_types[:4])  # 只显示前4种，避免太长
            if len(transportable_cargo_types) > 4:
                cargo_types_display += f"等{len(transportable_cargo_types)}种"
            
            info_text = (
                f"车辆品牌：{self.selected_vehicle['vehicle_brand']}\n"
                f"车辆型号：{self.selected_vehicle['vehicle_model']}\n"
                f"购买价格：¥{self.selected_vehicle['original_price']:.2f}\n"
                f"油耗：{self.selected_vehicle['fuel_consumption']:.2f}升/公里\n"
                f"最大动力：{self.selected_vehicle['max_power']:.1f}马力\n"
                f"油箱容量：{self.selected_vehicle['fuel_tank_capacity']:.1f}升\n"
                f"最大载重：{max_carrying_capacity:.1f}吨\n"
                f"可运输货物：{cargo_types_display}\n"
                f"类别：{self.selected_vehicle.get('category', '未分类')}\n"
                f"描述：{self.selected_vehicle.get('description', '无描述')}"
            )
            self.info_label.config(text=info_text, fg="#2c3e50")
    
    def buy_vehicle(self):
        """购买车辆"""
        if self.selected_vehicle:
            self.result = self.selected_vehicle
            self.dialog.destroy()
    
    def cancel(self):
        """取消选择"""
        self.result = None
        self.dialog.destroy()
    
    def get_result(self):
        """获取结果"""
        self.dialog.wait_window()
        return self.result

def create_game_interface(parent, company, main_gui=None):
    """
    创建游戏主界面
    
    Args:
        parent: 父窗口
        company (TransportCompany): 公司对象
        main_gui: 主界面GUI对象的引用，用于退出时返回主界面
        
    Returns:
        GameMainInterface: 游戏主界面对象
    """
    return GameMainInterface(parent, company, main_gui)

# 测试用的主函数
if __name__ == "__main__":
    # 创建测试数据
    from company import create_new_company
    
    # 创建测试公司
    test_company = create_new_company("测试运输公司", "北京", 50000.0)
    
    # 创建主窗口
    root = tk.Tk()
    root.withdraw()  # 隐藏主窗口
    
    # 创建游戏界面
    game_interface = create_game_interface(root, test_company)
    
    # 运行测试
    root.mainloop()
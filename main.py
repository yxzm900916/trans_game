# -*- coding: utf-8 -*-
"""
疯狂运输 - 运输公司经营游戏
主界面GUI实现

@author: PRO
"""

import tkinter as tk
from tkinter import messagebox
from tkinter import filedialog
from tkinter import ttk  # 新增：用于下拉框组件
import os
import json
from datetime import datetime

# 导入公司模块
from company import TransportCompany, create_new_company
# 导入车辆模块
from vehicle import Vehicle, VehicleFleet, create_new_vehicle
# 导入游戏主界面模块
from game_interface import create_game_interface
# 导入城市路线模块
from city_route import get_city_route_manager, initialize_city_route_system, get_city_names
# 导入市场订单模块
from market_order import get_market_order_manager, initialize_market_order_system

class CompanyCreationDialog:
    """公司创建对话框"""
    def __init__(self, parent):
        self.parent = parent
        self.result = None
        
        # 创建对话框窗口
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("创建运输公司")
        self.dialog.geometry("400x300")  # 增加高度以适应新的输入框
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
        
        # 设置焦点
        self.name_entry.focus_set()
    
    def center_dialog(self):
        """将对话框居中显示，遵循对话框居中规范"""
        try:
            self.dialog.update_idletasks()
            width = 400
            height = 300  # 更新高度
            # 使用安全的方式获取屏幕尺寸，遵循GUI组件安全访问规范
            try:
                screen_width = self.dialog.winfo_screenwidth()
                screen_height = self.dialog.winfo_screenheight()
            except (AttributeError, tk.TclError):
                # 如果获取屏幕尺寸失败，使用默认屏幕尺寸
                screen_width = 1920
                screen_height = 1080
            
            x = (screen_width // 2) - (width // 2)
            y = (screen_height // 2) - (height // 2)
            self.dialog.geometry(f"{width}x{height}+{x}+{y}")
        except Exception as e:
            # 如果居中失败，使用默认位置
            print(f"警告：对话框居中失败，使用默认位置：{e}")
            self.dialog.geometry("400x300+100+100")  # 更新默认尺寸
    
    def create_widgets(self):
        """创建对话框控件"""
        # 主框架
        main_frame = tk.Frame(self.dialog, bg="#ecf0f1", padx=30, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 标题
        title_label = tk.Label(
            main_frame, 
            text="创建新的运输公司", 
            font=("SimHei", 16, "bold"), 
            fg="#2c3e50", 
            bg="#ecf0f1"
        )
        title_label.pack(pady=(0, 20))
        
        # 公司名称输入框架
        name_frame = tk.Frame(main_frame, bg="#ecf0f1")
        name_frame.pack(fill=tk.X, pady=(0, 15))
        
        tk.Label(
            name_frame, 
            text="公司名称:", 
            font=("SimHei", 12), 
            fg="#2c3e50", 
            bg="#ecf0f1"
        ).pack(side=tk.LEFT)
        
        self.name_var = tk.StringVar(value="疯狂运输公司")
        self.name_entry = tk.Entry(
            name_frame, 
            textvariable=self.name_var, 
            font=("SimHei", 12), 
            width=20,
            relief="solid",
            bd=1
        )
        self.name_entry.pack(side=tk.LEFT, padx=(10, 0))
        
        # 城市选择框架
        city_frame = tk.Frame(main_frame, bg="#ecf0f1")
        city_frame.pack(fill=tk.X, pady=(0, 15))
        
        tk.Label(
            city_frame, 
            text="初始城市:", 
            font=("SimHei", 12), 
            fg="#2c3e50", 
            bg="#ecf0f1"
        ).pack(side=tk.LEFT)
        
        # 使用下拉框选择城市（集成城市路线模块）
        try:
            from city_route import get_city_names
            available_cities = get_city_names()
            if not available_cities:
                available_cities = ["北京", "上海", "广州", "深圳"]  # 默认城市列表
        except Exception as e:
            print(f"获取城市列表失败，使用默认列表：{e}")
            available_cities = ["北京", "上海", "广州", "深圳"]
        
        self.city_var = tk.StringVar(value="北京")
        self.city_combobox = ttk.Combobox(
            city_frame,
            textvariable=self.city_var,
            values=available_cities,
            font=("SimHei", 12),
            width=18,
            state="readonly"  # 只读，防止用户输入无效城市
        )
        self.city_combobox.pack(side=tk.LEFT, padx=(10, 0))
        
        # 初始资金框架
        money_frame = tk.Frame(main_frame, bg="#ecf0f1")
        money_frame.pack(fill=tk.X, pady=(0, 20))
        
        tk.Label(
            money_frame, 
            text="初始资金:", 
            font=("SimHei", 12), 
            fg="#2c3e50", 
            bg="#ecf0f1"
        ).pack(side=tk.LEFT)
        
        self.money_var = tk.StringVar(value="10000")
        self.money_entry = tk.Entry(
            money_frame, 
            textvariable=self.money_var, 
            font=("SimHei", 12), 
            width=20,
            relief="solid",
            bd=1
        )
        self.money_entry.pack(side=tk.LEFT, padx=(10, 0))
        
        tk.Label(
            money_frame, 
            text="元", 
            font=("SimHei", 12), 
            fg="#2c3e50", 
            bg="#ecf0f1"
        ).pack(side=tk.LEFT, padx=(5, 0))
        
        # 按钮框架
        btn_frame = tk.Frame(main_frame, bg="#ecf0f1")
        btn_frame.pack(fill=tk.X)
        
        # 按钮容器，用于居中
        button_container = tk.Frame(btn_frame, bg="#ecf0f1")
        button_container.pack()
        
        # 创建按钮（遵循GUI规范）
        create_btn = tk.Button(
            button_container,
            text="创建公司",
            command=self.create_company,
            bg="#4CAF50",  # 遵循规范的绿色
            fg="white",
            font=("SimHei", 12, "bold"),
            width=12,
            height=2,
            relief="raised",
            bd=3,
            cursor="hand2"
        )
        create_btn.pack(side=tk.LEFT, padx=(0, 10))
        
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
        def on_create_enter(e):
            create_btn.config(bg="#66BB6A")
        def on_create_leave(e):
            create_btn.config(bg="#4CAF50")
        
        def on_cancel_enter(e):
            cancel_btn.config(bg="#EF5350")
        def on_cancel_leave(e):
            cancel_btn.config(bg="#f44336")
        
        create_btn.bind("<Enter>", on_create_enter)
        create_btn.bind("<Leave>", on_create_leave)
        cancel_btn.bind("<Enter>", on_cancel_enter)
        cancel_btn.bind("<Leave>", on_cancel_leave)
        
        # 绑定回车键
        self.dialog.bind('<Return>', lambda e: self.create_company())
    
    def create_company(self):
        """创建公司"""
        company_name = self.name_var.get().strip()
        city = self.city_var.get().strip()
        money_str = self.money_var.get().strip()
        
        # 验证输入
        if not company_name:
            messagebox.showerror("错误", "请输入公司名称！")
            self.name_entry.focus_set()
            return
        
        # 验证城市选择（使用城市路线系统验证）
        if not city:
            messagebox.showerror("错误", "请选择初始城市！")
            self.city_combobox.focus_set()
            return
        
        # 验证城市是否存在于系统中
        try:
            from city_route import get_city_info
            city_info = get_city_info(city)
            if not city_info:
                messagebox.showerror("错误", f"城市'{city}'不存在于系统中，请选择有效城市！")
                self.city_combobox.focus_set()
                return
        except Exception as e:
            print(f"城市验证失败，跳过验证：{e}")
        
        try:
            money = float(money_str)
            if money < 0:
                raise ValueError("金额不能为负数")
        except ValueError:
            messagebox.showerror("错误", "请输入有效的初始资金金额！")
            self.money_entry.select_range(0, tk.END)
            self.money_entry.focus_set()
            return
        
        self.result = {
            'company_name': company_name,
            'city': city,
            'money': money
        }
        self.dialog.destroy()
    
    def cancel(self):
        """取消创建"""
        self.result = None
        self.dialog.destroy()
    
    def get_result(self):
        """获取结果"""
        self.dialog.wait_window()
        return self.result

class TransportGameGUI:
    """疯狂运输游戏主界面"""
    
    def __init__(self):
        # 初始化城市路线系统（遵循模块化开发配置要求）
        self.city_route_manager = None
        self._initialize_city_route_system()
        
        # 初始化市场订单系统（遵循模块化开发配置要求）
        self.market_order_manager = None
        self._initialize_market_order_system()
        
        # 创建主窗口
        self.root = tk.Tk()
        self.root.title("疯狂运输 - 运输公司经营游戏")
        self.root.geometry("550x550")  # 按照规范设置窗口尺寸
        self.root.resizable(False, False)
        
        # 初始化游戏状态
        self.current_user = None  # 当前用户状态，遵循初始化规范
        self.current_company = None  # 当前公司对象
        self.game_interface = None  # 游戏主界面对象
        
        # 设置窗口样式
        self.root.configure(bg="#2c3e50")  # 深蓝灰色背景
        
        # 设置窗口居中
        self.center_window()
        
        # 创建界面元素
        self.create_widgets()
    
    def _initialize_city_route_system(self):
        """
        初始化城市路线系统
        遵循模块化开发配置要求，在游戏启动时加载城市和路线信息
        """
        try:
            print("正在初始化城市路线系统...")
            success = initialize_city_route_system()
            if success:
                self.city_route_manager = get_city_route_manager()
                print("城市路线系统初始化成功")
            else:
                print("城市路线系统初始化失败，使用默认设置")
                self.city_route_manager = get_city_route_manager()  # 获取默认管理器
        except Exception as e:
            print(f"城市路线系统初始化出错：{e}")
            self.city_route_manager = None
    
    def _initialize_market_order_system(self):
        """
        初始化市场订单系统
        遵循模块化开发配置要求，在游戏启动时加载市场订单信息
        """
        try:
            print("正在初始化市场订单系统...")
            success = initialize_market_order_system()
            if success:
                self.market_order_manager = get_market_order_manager()
                print("市场订单系统初始化成功")
            else:
                print("市场订单系统初始化失败，使用默认设置")
                self.market_order_manager = get_market_order_manager()  # 获取默认管理器
        except Exception as e:
            print(f"市场订单系统初始化出错：{e}")
            self.market_order_manager = None
    
    def center_window(self):
        """将窗口居中显示"""
        try:
            self.root.update_idletasks()
            width = self.root.winfo_width()
            height = self.root.winfo_height()
            # 使用安全的方式获取屏幕尺寸，遵循GUI组件安全访问规范
            try:
                screen_width = self.root.winfo_screenwidth()
                screen_height = self.root.winfo_screenheight()
            except (AttributeError, tk.TclError):
                # 使用默认屏幕尺寸作为后备方案
                screen_width = 1920
                screen_height = 1080
            
            x = (screen_width // 2) - (width // 2)
            y = (screen_height // 2) - (height // 2)
            self.root.geometry(f"{width}x{height}+{x}+{y}")
        except Exception as e:
            # 如果居中失败，使用默认位置
            print(f"警告：窗口居中失败，使用默认位置：{e}")
            self.root.geometry("550x550+100+100")
    
    def create_widgets(self):
        """创建美观的界面控件"""
        
        # 顶部标题区域
        header_frame = tk.Frame(self.root, bg="#34495e", height=120)
        header_frame.pack(fill=tk.X, padx=0, pady=0)
        header_frame.pack_propagate(False)
        
        # 游戏标题
        title_label = tk.Label(
            header_frame, 
            text="疯狂运输", 
            font=("SimHei", 28, "bold"), 
            fg="#ecf0f1",
            bg="#34495e"
        )
        title_label.pack(pady=(25, 5))
        
        # 副标题
        subtitle_label = tk.Label(
            header_frame, 
            text="运输公司经营游戏", 
            font=("SimHei", 14), 
            fg="#bdc3c7",
            bg="#34495e"
        )
        subtitle_label.pack()
        
        # 主内容区域
        main_frame = tk.Frame(self.root, bg="#2c3e50")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=30, pady=30)
        
        # 按钮区域
        button_container = tk.Frame(main_frame, bg="#2c3e50")
        button_container.pack(expand=True, fill=tk.BOTH)
        
        # 创建按钮数据（文本、颜色、图标等）
        buttons_data = [
            {
                "text": "🎮 新建游戏",
                "command": self.new_game,
                "bg": "#27ae60",
                "hover_bg": "#2ecc71",
                "description": "开始新的运输公司经营之旅"
            },
            {
                "text": "💾 读取存档",
                "command": self.load_game,
                "bg": "#3498db",
                "hover_bg": "#5dade2",
                "description": "继续之前的游戏进度"
            },
            {
                "text": "🚪 退出游戏",
                "command": self.quit_game,
                "bg": "#e74c3c",
                "hover_bg": "#ec7063",
                "description": "退出疯狂运输游戏"
            }
        ]
        
        # 创建按钮
        for i, btn_data in enumerate(buttons_data):
            self.create_modern_button(
                button_container, 
                btn_data["text"], 
                btn_data["command"],
                btn_data["bg"],
                btn_data["hover_bg"],
                btn_data["description"],
                row=i
            )
        
        # 底部信息
        footer_frame = tk.Frame(self.root, bg="#34495e", height=40)
        footer_frame.pack(fill=tk.X, side=tk.BOTTOM)
        footer_frame.pack_propagate(False)
        
        footer_label = tk.Label(
            footer_frame, 
            text="疯狂运输 v1.0 - 运输公司经营游戏", 
            font=("SimHei", 9), 
            fg="#95a5a6", 
            bg="#34495e"
        )
        footer_label.pack(pady=12)
    
    def create_modern_button(self, parent, text, command, bg_color, hover_color, description, row):
        """创建现代化按钮，遵循GUI界面交互规范"""
        # 按钮容器
        btn_frame = tk.Frame(parent, bg="#2c3e50")
        btn_frame.pack(fill=tk.X, pady=8)
        
        # 主按钮 - 遵循按钮规范：立体效果、合适尺寸、悬停效果
        button = tk.Button(
            btn_frame,
            text=text,
            command=command,
            font=("SimHei", 14, "bold"),
            fg="white",
            bg=bg_color,
            activebackground=hover_color,
            activeforeground="white",
            relief="raised",  # 立体效果
            bd=3,             # 边框宽度
            width=25,
            height=2,         # 按照规范设置按钮尺寸
            cursor="hand2"    # 悬停光标
        )
        button.pack(side=tk.LEFT, padx=(0, 15))
        
        # 描述文字
        desc_label = tk.Label(
            btn_frame,
            text=description,
            font=("SimHei", 10),
            fg="#bdc3c7",
            bg="#2c3e50",
            justify=tk.LEFT
        )
        desc_label.pack(side=tk.LEFT, fill=tk.X, expand=True, pady=(5, 0))
        
        # 按钮悬停效果
        def on_enter(e):
            button.config(bg=hover_color)
        
        def on_leave(e):
            button.config(bg=bg_color)
        
        button.bind("<Enter>", on_enter)
        button.bind("<Leave>", on_leave)
    
    def new_game(self):
        """新建游戏功能"""
        # 提供确认机制，遵循GUI交互规范
        if self.current_company is not None:
            # 如果已有公司，提醒用户保存
            result = messagebox.askyesno(
                "新建游戏", 
                "您当前已经有一个运输公司在运营中。\n\n开始新游戏将会替换当前公司数据。\n\n确定要继续吗？",
                icon='warning'
            )
            if not result:
                return
        
        # 显示公司创建对话框
        company_dialog = CompanyCreationDialog(self.root)
        company_info = company_dialog.get_result()
        
        if company_info:
            # 创建新公司
            self.current_company = create_new_company(
                company_name=company_info['company_name'],
                city_name=company_info['city'],
                initial_money=company_info['money']
            )
            
            # 自动保存公司数据到文件
            try:
                from company import generate_save_filename
                filename = generate_save_filename(company_info['company_name'])
                filepath = self.current_company.save_to_file(filename[:-5])  # 移除.json后缀
                
                # 显示成功信息
                company_data = self.current_company.get_company_info()
                success_msg = (
                    f"恭喜！您的运输公司已成立！\n\n"
                    f"公司名称：{company_data['公司名称']}\n"
                    f"公司ID：{company_data['公司ID']}\n"
                    f"初始城市：{company_data['当前城市']}\n"
                    f"初始资金：{company_data['现有金额']}\n\n"
                    f"公司数据已自动保存到：\n{filepath}\n\n"
                    f"现在您可以开始经营您的运输帝国了！"
                )
                
                messagebox.showinfo("公司成立成功", success_msg)
                
                # 启动游戏主界面
                self.start_game_interface()
                
            except Exception as e:
                # 如果保存失败，仍然显示公司创建成功，但提示保存错误
                company_data = self.current_company.get_company_info()
                error_msg = (
                    f"公司创建成功！\n\n"
                    f"公司名称：{company_data['公司名称']}\n"
                    f"公司ID：{company_data['公司ID']}\n\n"
                    f"但是自动保存失败：{str(e)}\n\n"
                    f"您可以后续手动保存游戏进度。"
                )
                
                messagebox.showwarning("部分成功", error_msg)
                
                # 启动游戏主界面
                self.start_game_interface()
    
    def load_game(self):
        """读取存档功能"""
        try:
            # 检查存档目录，遵循数据存储规范
            save_dir = "saves"
            if not os.path.exists(save_dir):
                messagebox.showwarning(
                    "无存档", 
                    "未找到存档目录！\n\n请先进行游戏并保存进度，或者开始新游戏。"
                )
                return
            
            # 打开文件选择对话框
            filepath = filedialog.askopenfilename(
                title="选择存档文件",
                initialdir=save_dir,
                filetypes=[
                    ("JSON存档文件", "*.json"),
                    ("所有文件", "*.*")
                ]
            )
            
            if not filepath:
                return  # 用户取消了选择
            
            # 加载存档信息，包含数据验证机制
            company, save_info = TransportCompany.load_from_file(filepath)
            
            if company and save_info:
                # 显示确认对话框
                company_data = company.get_company_info()
                confirm_msg = (
                    f"存档信息：\n\n"
                    f"存档名称：{save_info.get('save_name', '未知')}\n"
                    f"保存时间：{save_info.get('save_time', '未知')[:19] if save_info.get('save_time') else '未知'}\n"
                    f"描述：{save_info.get('description', '无')}\n\n"
                    f"公司信息：\n"
                    f"公司名称：{company_data['公司名称']}\n"
                    f"公司ID：{company_data['公司ID']}\n"
                    f"当前城市：{company_data['当前城市']}\n"
                    f"现有资金：{company_data['现有金额']}\n"
                    f"车辆数量：{company_data['拥有车辆数量']}辆\n"
                    f"订单数量：{company_data['订单数量']}个\n\n"
                    f"确定要加载这个存档吗？"
                )
                
                result = messagebox.askyesno("确认加载", confirm_msg)
                
                if result:
                    self.current_company = company
                    messagebox.showinfo("加载成功", "存档加载成功！\n\n欢迎回到您的运输公司！")
                    
                    # 启动游戏主界面
                    self.start_game_interface()
            
        except Exception as e:
            # 错误处理机制，提供用户友好的错误提示
            messagebox.showerror("加载失败", f"无法加载存档文件：\n{str(e)}")
    
    def quit_game(self):
        """退出游戏功能，提供确认机制"""
        # 遵循GUI交互规范，提供明确的确认/取消机制
        result = messagebox.askyesno(
            "退出确认", 
            "确定要退出疯狂运输游戏吗？\n\n未保存的游戏进度将会丢失。",
            icon='warning'
        )
        
        if result:
            # 如果游戏界面存在，先关闭它
            if self.game_interface:
                self.game_interface.destroy()
            self.root.quit()
            self.root.destroy()
    
    def start_game_interface(self):
        """启动游戏主界面"""
        if self.current_company is None:
            messagebox.showerror("错误", "没有当前公司，无法启动游戏界面！")
            return
        
        try:
            # 如果已经有游戏界面，先关闭它
            if self.game_interface:
                self.game_interface.destroy()
            
            # 创建新的游戏主界面，传递主界面引用
            self.game_interface = create_game_interface(self.root, self.current_company, self)
            
            # 隐藏主菜单界面
            self.root.withdraw()
            
            # 显示游戏界面
            self.game_interface.show()
            
        except Exception as e:
            messagebox.showerror("启动失败", f"启动游戏界面失败：\n{str(e)}")
    
    def run(self):
        """运行GUI界面"""
        self.root.mainloop()

def main():
    """主函数"""
    # 创建并运行疯狂运输游戏GUI
    game = TransportGameGUI()
    game.run()

if __name__ == "__main__":
    main()
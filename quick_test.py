#!/usr/bin/env python3
# -*- coding: utf-8 -*-

# 简单测试脚本
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 测试to_dict方法
try:
    from company import create_new_company
    from vehicle import create_new_vehicle
    
    # 创建公司
    company = create_new_company("测试", "北京", 100000)
    
    # 创建车辆
    vehicle = create_new_vehicle("测试品牌", "测试型号", 50000)
    
    # 购买车辆
    result = company.purchase_vehicle(vehicle, 50000)
    print(f"Purchase result: {result}")
    
    # 检查to_dict
    data = company.to_dict()
    has_vehicles_detail = 'vehicles_detail' in data
    print(f"Has vehicles_detail: {has_vehicles_detail}")
    
    if has_vehicles_detail:
        print(f"Vehicles detail count: {len(data['vehicles_detail'])}")
        for vid, vdata in data['vehicles_detail'].items():
            print(f"Vehicle: {vid[:8]}... {vdata.get('vehicle_brand', 'N/A')}")
    
    # 测试保存
    filepath = company.save_to_file("test_save")
    print(f"Saved to: {filepath}")
    
    # 检查文件内容
    import json
    with open(filepath, 'r', encoding='utf-8') as f:
        saved_data = json.load(f)
    
    company_data = saved_data.get('company_data', {})
    has_saved_vehicles_detail = 'vehicles_detail' in company_data
    print(f"File has vehicles_detail: {has_saved_vehicles_detail}")
    
    if has_saved_vehicles_detail:
        print("SUCCESS: Vehicles detail saved to file")
    else:
        print("FAILED: Vehicles detail not saved")
        
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
    
input("Press Enter to exit...")
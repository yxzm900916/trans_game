import json
from company import create_new_company
from vehicle import create_new_vehicle

# 创建测试数据
company = create_new_company("测试公司", "北京", 100000)
vehicle = create_new_vehicle("东风", "天锦", 50000)

print("Before purchase:")
print(f"Company vehicles: {len(company.vehicles)}")
print(f"Fleet vehicles: {len(company.vehicle_fleet.vehicles)}")

# 购买车辆
result = company.purchase_vehicle(vehicle, 50000)
print(f"Purchase success: {result}")

print("After purchase:")
print(f"Company vehicles: {len(company.vehicles)}")
print(f"Fleet vehicles: {len(company.vehicle_fleet.vehicles)}")

# 测试to_dict
company_data = company.to_dict()
vehicles_detail = company_data.get('vehicles_detail', {})
print(f"to_dict has vehicles_detail: {len(vehicles_detail)} vehicles")

# 保存测试
try:
    filepath = company.save_to_file("test_with_vehicle")
    print(f"Saved to: {filepath}")
    
    # 读取并验证
    with open(filepath, 'r', encoding='utf-8') as f:
        saved_data = json.load(f)
    
    saved_vehicles_detail = saved_data['company_data'].get('vehicles_detail', {})
    print(f"File contains {len(saved_vehicles_detail)} vehicles detail")
    
    if saved_vehicles_detail:
        for vid, vdata in saved_vehicles_detail.items():
            print(f"  Vehicle {vid[:8]}... {vdata['vehicle_brand']} {vdata['vehicle_model']}")
        print("SUCCESS: Vehicle details saved!")
    else:
        print("FAILED: No vehicle details in file")
        
except Exception as e:
    print(f"Error: {e}")
import json
import os

print("开始诊断...")

# 检查文件是否存在
print(f"当前目录: {os.getcwd()}")
print(f"cities.json 存在: {os.path.exists('data/cities.json')}")

# 尝试读取城市文件
try:
    with open("data/cities.json", 'r', encoding='utf-8') as f:
        cities_data = json.load(f)
    print(f"成功读取城市文件，包含 {len(cities_data.get('cities', {}))} 个城市")
except Exception as e:
    print(f"读取城市文件失败: {e}")

# 测试写入
try:
    test_data = {"test": "data"}
    with open("data/test.json", 'w', encoding='utf-8') as f:
        json.dump(test_data, f)
    print("测试写入成功")
    
    # 删除测试文件
    if os.path.exists("data/test.json"):
        os.remove("data/test.json")
        print("测试文件已删除")
except Exception as e:
    print(f"测试写入失败: {e}")

print("诊断完成")
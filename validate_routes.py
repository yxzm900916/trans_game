import json

try:
    # 验证路线文件
    with open("data/routes.json", 'r', encoding='utf-8') as f:
        routes_data = json.load(f)
    
    print(f"Routes file loaded successfully!")
    print(f"Total routes: {routes_data.get('total_routes', 0)}")
    print(f"Version: {routes_data.get('version', 'unknown')}")
    
    routes = routes_data.get('routes', {})
    if routes:
        first_route_key = list(routes.keys())[0]
        first_route = routes[first_route_key]
        print(f"First route example:")
        print(f"  {first_route['origin']} -> {first_route['destination']}")
        print(f"  Distance: {first_route['distance']}km")
        print(f"  Difficulty: {first_route['difficulty']}")
        print(f"  Route ID: {first_route['route_id']}")
    
    print("Routes file validation: SUCCESS")

except Exception as e:
    print(f"Routes file validation: FAILED - {e}")

try:
    # 验证城市路线模块
    from city_route import get_city_route_manager
    
    manager = get_city_route_manager()
    info = manager.get_system_info()
    
    print(f"City-Route manager loaded successfully!")
    print(f"Cities: {info['cities_count']}")
    print(f"Routes: {info['routes_count']}")
    
    print("City-Route module validation: SUCCESS")

except Exception as e:
    print(f"City-Route module validation: FAILED - {e}")

print("Validation complete.")
import math

def make_vehicle(name, battery, arrival, departure):
    return {"name": name, "battery": battery,
            "arrival_minute": arrival, "departure_minute": departure,
            "waiting_min": 0, "plugged": False,
            "left": False, "final_battery": None}

def make_fleet():
    return [
        make_vehicle("Van-1", 40, 300, 480),
        make_vehicle("Van-2", 45, 300, 500),
        make_vehicle("Van-3", 20, 330, 390),   # urgent newcomer
        make_vehicle("Van-4", 30, 330, 450),
    ]


def find_most_urgent(fleet):
    most_urgent = None
    low=+math.inf
    for v in fleet:
        if(v["battery"]<low):
            low=v["battery"]
            most_urgent = v
    return most_urgent

def get_urgent(fleet):
    
    urgent = []
    for v in fleet:
        if(v["battery"] < 30 and v["departure_minute"] < 480):
            urgent.append(v["name"])
    return urgent

print(get_urgent(make_fleet()))
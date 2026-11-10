import math

fleet = [
    {"name": "Van-1", "battery": 25, "departure_hour": 7, "waiting_min": 30},
    {"name": "Van-2", "battery": 80, "departure_hour": 9, "waiting_min": 5},
    {"name": "Van-3", "battery": 10, "departure_hour": 6, "waiting_min": 60},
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
        if(v["battery"] < 30 and v["departure_hour"] < 8):
            urgent.append(v["name"])
    return urgent

print(get_urgent(fleet))
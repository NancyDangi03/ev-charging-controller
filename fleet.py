import random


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

def make_random_fleet(seed, n=8):
    rng = random.Random(seed)
    fleet = []
    for i in range(n):
        battery = rng.randint(10, 60)
        arrival = rng.randint(300, 420)
        stay = rng.randint(60, 240)
        departure = arrival + stay
        fleet.append(make_vehicle("V-" + str(i + 1), battery, arrival, departure))
    return fleet
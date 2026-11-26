TARGET = 80        # policy: stop charging a vehicle when it reaches this %
SLOW_ABOVE = 80    # physics: above this %, charging slows down


def charge_one_minute(battery, power_fraction=1.0):
    # power_fraction: 1.0 = full speed, 0.5 = half speed
    if battery < SLOW_ABOVE:
        rate = 0.5
    else:
        rate = 0.2
    return min(100, battery + rate * power_fraction)


def minutes_to_reach(start, target):
    # returns how many minutes of charging it takes to get from start to target
    if target > 100:
        return None  # impossible, the battery is capped at 100
    minutes = 0
    while start < target:
        start = charge_one_minute(start)
        minutes = minutes + 1
    return minutes
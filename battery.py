TARGET = 80        # policy: stop charging a vehicle when it reaches this %
SLOW_ABOVE = 80    # physics: above this %, charging slows down


def charge_one_minute(battery):
    # returns the new battery % after ONE minute of charging
    if battery < SLOW_ABOVE:
        rate = 0.5
    else:
        rate = 0.2
    return min(100, battery + rate)


def minutes_to_reach(start, target):
    # returns how many minutes of charging it takes to get from start to target
    if target > 100:
        return None  # impossible, the battery is capped at 100
    minutes = 0
    while start < target:
        start = charge_one_minute(start)
        minutes = minutes + 1
    return minutes
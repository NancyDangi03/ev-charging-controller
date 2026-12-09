from battery import TARGET

LOW_LINE = 50   # below this, we assume the van can't do its trip

# lower total cost = better day. These three numbers are the "dials".
DEFAULT_WEIGHTS = dict(low=5.0, shortfall=1.0, wait=0.3)


def day_parts(fleet):
    # measure a finished day (every van must have a final_battery)
    low_depth = 0     # how far below LOW_LINE the vans ended, added up
    shortfall = 0     # how far below TARGET the vans ended, added up
    vans_low = 0      # how many vans ended below LOW_LINE
    total_wait = 0
    for v in fleet:
        low_depth += max(0, LOW_LINE - v["final_battery"])
        shortfall += max(0, TARGET - v["final_battery"])
        if v["final_battery"] < LOW_LINE:
            vans_low += 1
        total_wait += v["waiting_min"]
    return dict(low_depth=low_depth, shortfall=shortfall,
                vans_low=vans_low, avg_wait=total_wait / len(fleet))


def day_cost(fleet, weights=DEFAULT_WEIGHTS):
    p = day_parts(fleet)
    return (weights["low"] * p["low_depth"]
            + weights["shortfall"] * p["shortfall"]
            + weights["wait"] * p["avg_wait"])
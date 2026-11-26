from battery import TARGET
from controller import run_one_minute, finish_day
from fleet import make_random_fleet


def clock(minute):
    # 300 -> "05:00"
    return "%02d:%02d" % (minute // 60, minute % 60)


def run_with_history(seed, rule, num_chargers, limit_kw, share_mode, start=300, end=700):
    # runs one simulated day and records every minute, so the dashboard can draw it
    fleet = make_random_fleet(seed)
    start_battery = {v["name"]: v["battery"] for v in fleet}
    rows = []
    for minute in range(start, end):
        run_one_minute(fleet, minute, num_chargers,
                       station_limit_kw=limit_kw, share_mode=share_mode, **rule)
        row = {"minute": minute, "station_kw": sum(v["kw_now"] for v in fleet)}
        for v in fleet:
            here = v["arrival_minute"] <= minute and not v["left"]
            row[v["name"]] = v["battery"] if here else None   # blank when not at the station
        rows.append(row)
    finish_day(fleet)
    return fleet, rows, start_battery


def vans_table(fleet, start_battery):
    table = []
    for v in fleet:
        short = max(0, TARGET - v["final_battery"])
        table.append({"Van": v["name"],
                      "Arrives": clock(v["arrival_minute"]),
                      "Leaves": clock(v["departure_minute"]),
                      "Start %": round(start_battery[v["name"]]),
                      "Final %": round(v["final_battery"], 1),
                      "Waited (min)": v["waiting_min"],
                      "Short by": round(short, 1)})
    return table
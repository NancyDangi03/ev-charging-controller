from battery import TARGET
from controller import run_one_minute, finish_day
from fleet import make_random_fleet
from scoring import priority_score


def clock(minute):
    # 300 -> "05:00"
    return "%02d:%02d" % (minute // 60, minute % 60)


def status_of(v, minute):
    if minute < v["arrival_minute"]:
        return "not here yet"
    if v["left"]:
        return "left"
    if v["kw_now"] > 0:
        return "charging"
    if v["battery"] >= TARGET:
        return "done (80%+)"
    return "waiting"


def run_with_history(seed, rule, num_chargers, limit_kw, share_mode, start=300, end=700):
    # runs one simulated day and records every minute:
    #   rows = battery and power per minute (for the charts)
    #   log  = what the controller saw and decided each minute (for "inspect a minute")
    fleet = make_random_fleet(seed)
    start_battery = {v["name"]: v["battery"] for v in fleet}
    rows = []
    log = {}
    for minute in range(start, end):
        seen = {}                                    # what the controller sees at the START of the minute
        for v in fleet:
            here = v["arrival_minute"] <= minute < v["departure_minute"] and not v["left"]
            score = priority_score(v, minute, rule["stick_bonus"]) if here and v["battery"] < TARGET else None
            seen[v["name"]] = (v["battery"], score)
        run_one_minute(fleet, minute, num_chargers,
                       station_limit_kw=limit_kw, share_mode=share_mode, **rule)
        row = {"minute": minute, "station_kw": sum(v["kw_now"] for v in fleet)}
        entries = []
        for v in fleet:
            here = v["arrival_minute"] <= minute and not v["left"]
            row[v["name"]] = v["battery"] if here else None   # blank when not at the station
            battery, score = seen[v["name"]]
            entries.append({"Van": v["name"],
                            "Battery % (start of minute)": round(battery, 1),
                            "Score": None if score is None else round(score, 1),
                            "Status": status_of(v, minute)})
        log[minute] = entries
        rows.append(row)
    finish_day(fleet)
    return fleet, rows, start_battery, log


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
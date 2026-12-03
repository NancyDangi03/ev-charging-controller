from battery import TARGET
from controller import run_day, run_one_minute, finish_day
from fleet import make_vehicle, make_random_fleet
from scoring import rank_fcfs, rank_fleet

# Each rule is a "slip of paper": the names match the inputs of run_day
RULES = {
    "FCFS": dict(sticky=True, stick_bonus=0, rank_function=rank_fcfs),
    "Sticky (score)": dict(sticky=True, stick_bonus=0, rank_function=rank_fleet),
    "Re-rank": dict(sticky=False, stick_bonus=0, rank_function=rank_fleet),
    "Hybrid (30)": dict(sticky=False, stick_bonus=30, rank_function=rank_fleet),
}


def summarize(fleet):
    under_target = 0
    shortfall = 0
    total_waiting_time = 0
    for v in fleet:
        total_waiting_time += v["waiting_min"]        # every vehicle counts
        if v["final_battery"] < TARGET:
            under_target += 1
            shortfall += TARGET - v["final_battery"]
    avg_waiting_time = total_waiting_time / len(fleet)
    return under_target, shortfall, avg_waiting_time

def worst_case(fleet):
    lowest = min(v["final_battery"] for v in fleet)
    under_50 = sum(1 for v in fleet if v["final_battery"] < 50)
    return lowest, under_50


def average_results(rule_kwargs, num_chargers, runs=100, start=300, end=700):
    total_under = 0
    total_shortfall = 0
    total_wait = 0
    total_lowest = 0
    total_under_50 = 0
    for seed in range(runs):
        fleet = make_random_fleet(seed)
        run_day(fleet, start, end, num_chargers, **rule_kwargs)
        under, shortfall, wait = summarize(fleet)
        total_under += under
        total_shortfall += shortfall
        total_wait += wait
        lowest, under_50 = worst_case(fleet)
        total_lowest += lowest
        total_under_50 += under_50
    return (round(total_under / runs, 2),
            round(total_shortfall / runs, 1),
            round(total_wait / runs, 1),
            round(total_lowest / runs, 1),
            round(total_under_50 / runs, 2))



def count_plug_changes(bonus):
    # 3 identical vans, 1 charger: counts how often the plug changes hands
    fleet = [make_vehicle("Van-5", 40, 300, 600),
             make_vehicle("Van-6", 40, 300, 600),
             make_vehicle("Van-7", 40, 300, 600)]
    previous = set()
    changes = 0
    for minute in range(300, 620):
        run_one_minute(fleet, minute, 1, sticky=False, stick_bonus=bonus)
        now = {v["name"] for v in fleet if v["plugged"]}
        if previous and now != previous:
            changes += 1
        previous = now
    finish_day(fleet)
    return changes, [round(v["final_battery"], 1) for v in fleet]

def sweep(plug_options, limit_options, runs=100):
    table = []
    for plugs in plug_options:
        for limit in limit_options:
            for name, rule in RULES.items():
                under, shortfall, wait, lowest, under_50 = average_results(
                    dict(rule, station_limit_kw=limit, share_mode="equal"), plugs, runs)
                table.append({"Plugs": plugs,
                              "Limit (kW)": "none" if limit is None else limit,
                              "Rule": name, "Vans under 80%": under,
                              "Shortfall": shortfall, "Avg wait (min)": wait,
                              "Lowest battery": lowest})
    return table
from fleet import make_fleet, make_vehicle, make_random_fleet
from controller import run_day, run_one_minute, finish_day
from scoring import rank_fcfs, rank_fleet
from battery import TARGET

START = 300
END = 700
NUM_CHARGERS = 2

# Compare the hybrid bonus values on the same fleet
for bonus in (0, 30, 60, 100, 1000):
    fleet = run_day(make_fleet(), START, END, NUM_CHARGERS, sticky=False, stick_bonus=bonus)
    print(bonus, [round(v["final_battery"], 1) for v in fleet])

# Pure sticky rule for comparison
fleet = run_day(make_fleet(), START, END, NUM_CHARGERS, sticky=True, stick_bonus=0)
print("sticky", [round(v["final_battery"], 1) for v in fleet])

# Short run: vehicles still present at the end must not crash
fleet = run_day(make_fleet(), START, 400, NUM_CHARGERS, sticky=False, stick_bonus=0)
print("short run", [round(v["final_battery"], 1) for v in fleet])

def count_plug_changes(bonus):
    fleet = [make_vehicle("Van-5", 40, 300, 600),
            make_vehicle("Van-6", 40, 300, 600),
            make_vehicle("Van-7", 40, 300, 600),]          # your turn: build the 3 identical vans with make_vehicle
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

for bonus in (0, 30, 100, 1000):
    print(bonus, count_plug_changes(bonus))

fleet = run_day(make_fleet(), START, END, NUM_CHARGERS, sticky=True, stick_bonus=0, rank_function=rank_fcfs)
print("FCFS", [round(v["final_battery"], 1) for v in fleet])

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

fleet = run_day(make_fleet(), START, END, NUM_CHARGERS, sticky=True, stick_bonus=0, rank_function=rank_fcfs)
print("FCFS  ", summarize(fleet))

fleet = run_day(make_fleet(), START, END, NUM_CHARGERS, sticky=False, stick_bonus=30)
print("Hybrid", summarize(fleet))

def average_results(rule_kwargs, num_chargers, runs=100):
    total_under = 0
    total_shortfall = 0
    total_wait = 0
    for seed in range(runs):
        fleet = make_random_fleet(seed)
        run_day(fleet, 300, 700, num_chargers, **rule_kwargs)
        under, shortfall, wait = summarize(fleet)
        total_under += under
        total_shortfall += shortfall
        total_wait += wait
    return (round(total_under / runs, 2),
            round(total_shortfall / runs, 1),
            round(total_wait / runs, 1))

fcfs_rule   = dict(sticky=True,  stick_bonus=0,  rank_function=rank_fcfs)
hybrid_rule = dict(sticky=False, stick_bonus=30, rank_function=rank_fleet)

print("FCFS  ", average_results(fcfs_rule, 3))
print("Hybrid", average_results(hybrid_rule, 3))
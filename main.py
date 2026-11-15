from fleet import make_fleet, make_vehicle
from controller import run_day, run_one_minute, finish_day
from scoring import rank_fcfs
from battery import TARGET

START = 300
END = 619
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
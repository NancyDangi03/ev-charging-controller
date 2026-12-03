from fleet import make_fleet
from controller import run_day
from experiments import RULES, summarize, average_results, count_plug_changes
from scoring import make_rank_smart, rank_fleet, rank_fcfs
from power import share_power
import pandas as pd
from experiments import sweep

START = 300
END = 700

print("--- 4-van demo, 2 chargers (under 80%, shortfall, avg wait) ---")
for name, rule in RULES.items():
    fleet = run_day(make_fleet(), START, END, 2, **rule)
    print(name, summarize(fleet))

print("--- 100 random fleets, 3 chargers ---")
print("rule | under 80% | shortfall | avg wait | avg lowest battery | avg vans under 50%")
for name, rule in RULES.items():
    under, shortfall, wait, lowest, under_50 = average_results(rule, 3)
    print(name, "|", under, "|", shortfall, "|", wait, "|", lowest, "|", under_50)

print("--- Plug changes: 3 identical vans, 1 charger ---")
for bonus in (0, 30, 100, 1000):
    print(bonus, count_plug_changes(bonus))

for penalty in (0, 25, 50, 100):
    rule = dict(sticky=False, stick_bonus=30, rank_function=make_rank_smart(penalty))

hybrid_equal = dict(sticky=False, stick_bonus=30, rank_function=rank_fleet,
                    station_limit_kw=14, share_mode="equal")
hybrid_priority = dict(hybrid_equal, share_mode="priority")

print("Hybrid, 14 kW, equal   ", average_results(hybrid_equal, 3))
print("Hybrid, 14 kW, priority", average_results(hybrid_priority, 3))

fcfs_equal = dict(sticky=True, stick_bonus=0, rank_function=rank_fcfs,
                  station_limit_kw=14, share_mode="equal")
fcfs_priority = dict(fcfs_equal, share_mode="priority")
print("FCFS, 14 kW, equal   ", average_results(fcfs_equal, 3))
print("FCFS, 14 kW, priority", average_results(fcfs_priority, 3))

table = pd.DataFrame(sweep((2, 3, 4), (None, 14)))
print(table.to_string(index=False))

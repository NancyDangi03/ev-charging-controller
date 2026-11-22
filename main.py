from fleet import make_fleet
from controller import run_day
from experiments import RULES, summarize, average_results, count_plug_changes

START = 300
END = 700

print("--- 4-van demo, 2 chargers (under 80%, shortfall, avg wait) ---")
for name, rule in RULES.items():
    fleet = run_day(make_fleet(), START, END, 2, **rule)
    print(name, summarize(fleet))

print("--- 100 random fleets, 3 chargers (under 80%, shortfall, avg wait) ---")
for name, rule in RULES.items():
    print(name, average_results(rule, 3))

print("--- Plug changes: 3 identical vans, 1 charger ---")
for bonus in (0, 30, 100, 1000):
    print(bonus, count_plug_changes(bonus))
from fleet import make_fleet
from controller import run_day

START = 300
END = 520
NUM_CHARGERS = 2

# Compare the hybrid bonus values on the same fleet
for bonus in (0, 30, 60, 100, 1000):
    fleet = run_day(make_fleet(), START, END, NUM_CHARGERS, sticky=False, stick_bonus=bonus)
    print(bonus, [round(v["final_battery"], 1) for v in fleet])

# Pure sticky rule for comparison
fleet = run_day(make_fleet(), START, END, NUM_CHARGERS, sticky=True, stick_bonus=0)
print("sticky", [round(v["final_battery"], 1) for v in fleet])

# Short run: vehicles still present at the end must not crash
fleet = run_day(make_fleet(), START, 400, NUM_CHARGERS, sticky=False, stick_bonus=30)
print("short run", [round(v["final_battery"], 1) for v in fleet])
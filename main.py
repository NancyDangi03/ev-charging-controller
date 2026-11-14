from battery import charge_one_minute, minutes_to_reach
from scoring import priority_score, score_of
from fleet import make_fleet
from scoring import slack_minutes, rank_fleet, get_in_trouble
from controller import run_one_minute





for bonus in (0, 30, 60, 100, 1000):
    fleet = make_fleet()
    for minute in range(300, 520):
        run_one_minute(fleet, minute, 2, sticky=False, stick_bonus=bonus)
    print(bonus, [round(v["final_battery"], 1) for v in fleet])
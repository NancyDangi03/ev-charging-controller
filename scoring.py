from battery import minutes_to_reach, TARGET

def priority_score(v, now_minute, stick_bonus=0):
    hours_left = max((v["departure_minute"] - now_minute) / 60, 0.25)
    score = (100 - v["battery"]) + (100 / hours_left) + v["waiting_min"] * 0.1
    if v["plugged"]:
        score = score + stick_bonus
    return score

def rank_fleet(fleet, now_minute, stick_bonus=0):
    def score(v):
        return priority_score(v, now_minute, stick_bonus)
    return sorted(fleet, key=score, reverse=True)

def score_of(v):
    return priority_score(v, 0)

def slack_minutes(v, now_time, target=80):
    needed = minutes_to_reach(v["battery"], target)
    available = v["departure_minute"] - now_time
    return available - needed

def get_in_trouble(fleet, now_minute):
    in_trouble = []
    for v in fleet:
        here = v["arrival_minute"] <= now_minute and not v["left"]
        if here and v["battery"] < TARGET and slack_minutes(v, now_minute) <= 0:
            in_trouble.append(v["name"])
    return in_trouble


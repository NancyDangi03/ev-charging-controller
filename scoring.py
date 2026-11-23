from battery import minutes_to_reach, TARGET


def priority_score(v, now_minute, stick_bonus=0):
    # higher score = more urgent
    hours_left = max((v["departure_minute"] - now_minute) / 60, 0.25)
    score = (100 - v["battery"]) + (100 / hours_left) + v["waiting_min"] * 0.1
    if v["plugged"]:
        score = score + stick_bonus   # head start for the vehicle already on a plug
    return score


def rank_fleet(fleet, now_minute, stick_bonus=0):
    def score(v):
        return priority_score(v, now_minute, stick_bonus)
    return sorted(fleet, key=score, reverse=True)

def rank_fcfs(fleet, now_minute, stick_bonus=0):
    def arrival(v):
        return v["arrival_minute"]
    return sorted(fleet, key=arrival)


def slack_minutes(v, now_minute, target=TARGET):
    # spare minutes if charging started right now (negative = will leave under-charged)
    needed = minutes_to_reach(v["battery"], target)
    available = v["departure_minute"] - now_minute
    return available - needed


def get_in_trouble(fleet, now_minute):
    in_trouble = []
    for v in fleet:
        here = v["arrival_minute"] <= now_minute and not v["left"]
        if here and v["battery"] < TARGET and slack_minutes(v, now_minute) <= 0:
            in_trouble.append(v["name"])
    return in_trouble

def make_rank_smart(penalty):
    def rank_smart(fleet, now_minute, stick_bonus=0):
        def score(v):
            s = priority_score(v, now_minute, stick_bonus)
            if slack_minutes(v, now_minute) < 0:
                s = s - penalty
            return s
        return sorted(fleet, key=score, reverse=True)
    return rank_smart
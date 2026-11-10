def priority_score(v, now_hour):
    hours_left = max(v["departure_hour"] - now_hour, 0.25)   # never less than 15 minutes
    return (100 - v["battery"]) + (20 / hours_left) + v["waiting_min"]*0.1

def score_of(v):
    return priority_score(v, 0)
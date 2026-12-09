"""Step 4: practice games.

Makes many random days. For each one it records:
  - simple facts known BEFORE the day starts (the "features")
  - the three score-card dials the owner picked
  - which rule won, and the cost of every rule (so we can measure "extra cost" later)
Saves everything to training_data.csv.

Run:  python make_training_data.py
"""
import csv
import random

from fleet import make_vehicle
from selector import choose_option
from menu import DEFAULT_MENU
from battery import TARGET, FAST_RATE
from power import PLUG_KW

START, END = 300, 700
N_DAYS = 3000

LIMIT_CHOICES = [None, 10, 14, 21]       # station power limit in kW
WEIGHT_CHOICES = dict(low=[0.5, 1, 2, 5],
                      shortfall=[0.5, 1, 2],
                      wait=[0.1, 0.3, 1, 3])


def make_scenario(seed):
    # one random day: a fleet, how many plugs, a power limit, and the owner's dials
    rng = random.Random(seed)
    n_vans = rng.randint(4, 12)
    plugs = rng.randint(2, 4)
    limit = rng.choice(LIMIT_CHOICES)
    low_batt = rng.randint(5, 40)             # how empty the emptiest vans can start
    high_batt = rng.randint(low_batt + 15, 70)
    arrive_window = rng.randint(30, 150)      # how spread out the arrivals are
    min_stay = rng.randint(40, 120)
    max_stay = rng.randint(min_stay + 30, 260)
    fleet = []
    for i in range(n_vans):
        arrival = START + rng.randint(0, arrive_window)
        departure = min(arrival + rng.randint(min_stay, max_stay), END - 1)
        fleet.append(make_vehicle("V-%d" % (i + 1), rng.randint(low_batt, high_batt),
                                  arrival, departure))
    weights = {k: rng.choice(v) for k, v in WEIGHT_CHOICES.items()}
    return fleet, plugs, limit, weights


def describe(fleet, plugs, limit, weights):
    # the facts the AI is allowed to see (nothing from the future simulation!)
    batteries = [v["battery"] for v in fleet]
    stays = [v["departure_minute"] - v["arrival_minute"] for v in fleet]
    usable_plugs = plugs if limit is None else min(plugs, limit / PLUG_KW)
    demand = sum(max(0, TARGET - b) for b in batteries)              # % points needed
    capacity = usable_plugs * FAST_RATE * (END - START)              # % points deliverable
    return {
        "n_vans": len(fleet), "plugs": plugs,
        "usable_plugs": round(usable_plugs, 2),
        "vans_per_plug": round(len(fleet) / usable_plugs, 2),
        "avg_battery": round(sum(batteries) / len(fleet), 1),
        "min_battery": min(batteries),
        "avg_stay": round(sum(stays) / len(stays), 1),
        "min_stay": min(stays),
        "squeeze": round(demand / capacity, 3),    # >1 means not enough energy for everyone
        "w_low": weights["low"], "w_shortfall": weights["shortfall"], "w_wait": weights["wait"],
    }


def main():
    rows = []
    for seed in range(N_DAYS):
        fleet, plugs, limit, weights = make_scenario(seed)
        row = {"seed": seed}
        row.update(describe(fleet, plugs, limit, weights))
        best, costs = choose_option(fleet, plugs, limit, weights=weights)
        row["best"] = best
        for name, c in costs.items():
            row["cost_" + name] = round(c, 2)
        rows.append(row)
        if (seed + 1) % 500 == 0:
            print("made %d / %d days" % (seed + 1, N_DAYS))
    with open("training_data.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    print("saved training_data.csv with", len(rows), "rows")


if __name__ == "__main__":
    main()
# Does a wider menu help? Compare: wide menu vs small menu vs "always Hybrid".
from collections import Counter
from fleet import make_random_fleet
from selector import choose_option
from menu import SMALL_MENU, WIDE_MENU

SCENARIOS = [
    ("easy day:   4 vans, 3 plugs, no limit", 4, 3, None),
    ("busy day:   8 vans, 3 plugs, 14 kW",    8, 3, 14),
    ("packed day: 12 vans, 3 plugs, 14 kW",  12, 3, 14),
    ("roomy day:  8 vans, 4 plugs, no limit", 8, 4, None),
]
RUNS = 200

for label, n_vans, plugs, limit in SCENARIOS:
    wide_total = small_total = hybrid_total = 0
    picks = Counter()
    for seed in range(RUNS):
        fleet = make_random_fleet(seed, n_vans)
        name, costs = choose_option(fleet, plugs, limit, menu=WIDE_MENU)
        small_name, small_costs = choose_option(fleet, plugs, limit, menu=SMALL_MENU)
        wide_total += costs[name]
        small_total += small_costs[small_name]
        hybrid_total += costs["Hybrid(30) | equal"]
        picks[name] += 1
    print("\n" + label)
    print("  average cost -> wide menu: %.1f | small menu: %.1f | always Hybrid(30): %.1f"
          % (wide_total / RUNS, small_total / RUNS, hybrid_total / RUNS))
    print("  most-picked options:", picks.most_common(4))
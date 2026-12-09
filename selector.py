import copy

from controller import run_day
from menu import DEFAULT_MENU
from objective import day_cost, DEFAULT_WEIGHTS

TIE_MARGIN = 0.01   # "almost the same" = within 1% of the best cost


def choose_option(fleet, num_chargers, station_limit_kw=None, menu=DEFAULT_MENU,
                  start=300, end=700, weights=DEFAULT_WEIGHTS):
    # play the day on paper once per menu option, on COPIES so the real fleet is untouched
    costs = {}
    for name, option in menu.items():
        pretend = copy.deepcopy(fleet)
        run_day(pretend, start, end, num_chargers, station_limit_kw=station_limit_kw, **option)
        costs[name] = day_cost(pretend, weights)
    cheapest = min(costs.values())
    for name in menu:                       # menu order = calmest first
        if costs[name] <= cheapest * (1 + TIE_MARGIN):
            return name, costs
"""Charging-speed sensitivity check.

Question: do the conclusions (Hybrid beats FCFS on shortfall and worst-off vans,
at the cost of more waiting, with far fewer plug swaps than pure Re-rank) still
hold if the assumed charging speed is wrong?

Run:  python sensitivity_check.py
"""
import pandas as pd

from battery import make_step_rate, use_rate_model, FAST_RATE, SLOW_RATE
from experiments import RULES, average_results, count_plug_changes

SPEEDS = (0.3, 0.5, 0.7)   # %/min below 80%
LIMITS = (None, 14)        # station power limit in kW
PLUGS = 3
RUNS = 500
SLOW_RATIO = SLOW_RATE / FAST_RATE   # keep the 80%+ speed at the same fraction (0.4) of the fast speed


def run_all(runs=RUNS):
    rows = []
    swaps = []
    for fast in SPEEDS:
        slow = round(fast * SLOW_RATIO, 3)
        with use_rate_model(make_step_rate(fast, slow)):
            for limit in LIMITS:
                for name, rule in RULES.items():
                    under, shortfall, wait, lowest, under_50 = average_results(
                        dict(rule, station_limit_kw=limit, share_mode="equal"), PLUGS, runs)
                    rows.append({"Speed (%/min)": fast, "Slow (%/min)": slow,
                                 "Limit (kW)": "none" if limit is None else limit,
                                 "Rule": name, "Vans under 80%": under,
                                 "Shortfall": shortfall, "Avg wait (min)": wait,
                                 "Lowest battery": lowest, "Vans under 50%": under_50})
            for label, bonus in (("Re-rank", 0), ("Hybrid (30)", 30)):
                changes, _ = count_plug_changes(bonus)
                swaps.append({"Speed (%/min)": fast, "Rule": label, "Plug changes": changes})
    return pd.DataFrame(rows), pd.DataFrame(swaps)


def verdicts(table, swaps):
    # one line per (speed, limit): do the headline conclusions still hold?
    print("\n=== Do the conclusions hold? (Hybrid (30) vs FCFS) ===")
    for (speed, limit), grp in table.groupby(["Speed (%/min)", "Limit (kW)"], sort=False):
        f = grp[grp["Rule"] == "FCFS"].iloc[0]
        h = grp[grp["Rule"] == "Hybrid (30)"].iloc[0]
        cut = (1 - h["Shortfall"] / f["Shortfall"]) * 100 if f["Shortfall"] else float("nan")
        print("speed %.1f, limit %s: shortfall %.1f -> %.1f (%.0f%% cut) | lowest %.1f -> %.1f | "
              "under 50%%: %.2f -> %.2f | wait %.1f -> %.1f | shortfall better: %s, worst-off better: %s"
              % (speed, limit, f["Shortfall"], h["Shortfall"], cut,
                 f["Lowest battery"], h["Lowest battery"],
                 f["Vans under 50%"], h["Vans under 50%"],
                 f["Avg wait (min)"], h["Avg wait (min)"],
                 h["Shortfall"] < f["Shortfall"], h["Lowest battery"] > f["Lowest battery"]))
    print("\n=== Plug changes (3 identical vans, 1 charger) ===")
    print(swaps.to_string(index=False))


if __name__ == "__main__":
    table, swaps = run_all()
    print(table.to_string(index=False))
    verdicts(table, swaps)
    table.to_csv("sensitivity_results.csv", index=False)
    swaps.to_csv("sensitivity_plug_changes.csv", index=False)
    print("\nSaved sensitivity_results.csv and sensitivity_plug_changes.csv")
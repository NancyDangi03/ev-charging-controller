"""The smart controller's brain: look at a day, pick a rule.

Uses the models made by train_selector.py (selector_model.joblib, explainer_tree.joblib).
"""
import os

import joblib
import pandas as pd

from fleet import make_random_fleet
from make_training_data import describe
from selector import choose_option

CALM_MARGIN = 2.0   # same "prefer the calmer rule when nearly tied" margin as train_selector.py

FRIENDLY = {   # plain-English names for the facts the AI looks at
    "n_vans": "number of vans", "plugs": "number of plugs",
    "usable_plugs": "plugs the power limit really allows",
    "vans_per_plug": "vans per usable plug", "avg_battery": "average starting battery (%)",
    "min_battery": "lowest starting battery (%)", "avg_stay": "average stay (min)",
    "min_stay": "shortest stay (min)", "squeeze": "squeeze (energy needed / energy available)",
    "w_low": "owner dial: low batteries", "w_shortfall": "owner dial: shortfall",
    "w_wait": "owner dial: waiting",
}


def load_models(folder="."):
    # returns None if the model files have not been made yet
    sel = os.path.join(folder, "selector_model.joblib")
    exp = os.path.join(folder, "explainer_tree.joblib")
    if not (os.path.exists(sel) and os.path.exists(exp)):
        return None
    return {"selector": joblib.load(sel), "explainer": joblib.load(exp)}


def explain_tree(explainer, facts):
    # the yes/no questions the small tree asked for this day, in plain English
    tree, features = explainer["model"], explainer["features"]
    x = pd.DataFrame([facts])[features]
    steps = []
    for node in tree.decision_path(x).indices:
        if tree.tree_.children_left[node] == -1:      # reached an answer, not a question
            continue
        name = features[tree.tree_.feature[node]]
        limit = tree.tree_.threshold[node]
        value = x[name].iloc[0]
        side = "at most" if value <= limit else "more than"
        steps.append("%s is %s, which is %s %.2f" % (FRIENDLY.get(name, name), value, side, limit))
    return steps, str(tree.predict(x)[0])


def decide(fleet, plugs, limit_kw, weights, models):
    # the controller's decision for one day. Nothing here looks at the future simulation.
    facts = describe(fleet, plugs, limit_kw, weights)
    selector = models["selector"]
    x = pd.DataFrame([facts])[selector["features"]]
    predicted = {rule: float(f.predict(x)[0])
                 for rule, f in zip(selector["rules"], selector["forests"])}
    lowest = min(predicted.values())
    pick = next(rule for rule in selector["rules"] if predicted[rule] <= lowest + CALM_MARGIN)
    steps, tree_pick = explain_tree(models["explainer"], facts)
    return {"facts": facts, "predicted_extra": predicted, "pick": pick,
            "tree_pick": tree_pick, "tree_steps": steps}


def answer_key(fleet, plugs, limit_kw, weights):
    # the slow "pretend first" check: plays every rule on a copy of the day
    return choose_option(fleet, plugs, limit_kw, weights=weights)


FIXED_RULES = ["FCFS", "Sticky (score)", "Hybrid (30)", "Re-rank"]


TIE_POINTS = 2.0   # a gap of 2 cost points or less is too small to matter (same size as CALM_MARGIN)


def grade(pick_cost, best_cost):
    # how good was a pick? within 1% (or a negligible gap), close (1-5%), or missed
    gap = pick_cost - best_cost
    if gap <= best_cost * 0.01 + TIE_POINTS + 1e-9:
        return "within"
    if gap <= best_cost * 0.05 + TIE_POINTS + 1e-9:
        return "close"
    return "missed"


def scoreboard(plugs, limit_kw, weights, models, n_days=50, first_seed=100):
    # runs n fresh days (seeds 100-149, not the 0-99 the sidebar offers) and grades every player
    players = ["AI selector", "Readable tree"] + ["always " + r for r in FIXED_RULES]
    totals = {p: {"cost": 0.0, "within": 0, "close": 0, "missed": 0} for p in players}
    best_total = 0.0
    for seed in range(first_seed, first_seed + n_days):
        fleet = make_random_fleet(seed)
        decision = decide(fleet, plugs, limit_kw, weights, models)
        _, costs = answer_key(fleet, plugs, limit_kw, weights)
        best = min(costs.values())
        best_total += best
        picks = {"AI selector": decision["pick"], "Readable tree": decision["tree_pick"]}
        picks.update({"always " + r: r for r in FIXED_RULES})
        for player, rule in picks.items():
            cost = costs[rule]
            totals[player]["cost"] += cost
            totals[player][grade(cost, best)] += 1
    rows = []
    for player in players:
        t = totals[player]
        extra = (t["cost"] / best_total - 1) * 100 if best_total > 0 else 0.0
        rows.append({"Player": player, "Extra cost vs best (%)": round(extra, 2),
                     "Within 1%": t["within"], "Close (1-5%)": t["close"],
                     "Missed (over 5%)": t["missed"]})
    return {"rows": rows, "n_days": n_days}
"""The smart controller's brain: look at a day, pick a rule.

Uses the models made by train_selector.py (selector_model.joblib, explainer_tree.joblib).
"""
import os

import joblib
import pandas as pd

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
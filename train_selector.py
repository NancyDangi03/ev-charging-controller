"""Step 5: teach the AI to pick a rule.

Two AI players are trained on the first 2400 practice days and tested on the last
600 days they have never seen:

  1. "AI selector"   - for each rule, a forest of small trees predicts how much EXTRA
                       cost that rule would add on this day; it picks the cheapest rule.
                       (This is the accurate one. The controller will use it.)
  2. "Explainer tree" - one small yes/no flowchart you can read on a slide.
                       (Slightly less accurate, but you can see why it decides.)

Everything is judged by EXTRA COST vs the answer key (the pretend-first picker).

Run:  python train_selector.py
"""
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.tree import DecisionTreeClassifier, export_text

CSV = "training_data.csv"
FEATURES = ["n_vans", "plugs", "usable_plugs", "vans_per_plug", "avg_battery",
            "min_battery", "avg_stay", "min_stay", "squeeze",
            "w_low", "w_shortfall", "w_wait"]
RULES = ["FCFS", "Sticky (score)", "Hybrid (30)", "Re-rank"]     # calmest first
COST_COLS = ["cost_" + r for r in RULES]
TIE_MARGIN = 0.01
CALM_MARGIN = 2.0     # if a calmer rule is predicted to cost within 2 units of the best, take the calmer one

data = pd.read_csv(CSV)
train = data.iloc[:2400].reset_index(drop=True)     # practice days the AI may learn from
test = data.iloc[2400:].reset_index(drop=True)      # exam days it has never seen


def regret_table(df):
    # for every day and rule: how much MORE it costs than the best rule that day
    costs = df[COST_COLS].values
    return costs - costs.min(axis=1, keepdims=True)


def train_selector(df):
    # one forest per rule, each learning "extra cost of this rule" from the day's facts
    regret = regret_table(df)
    return [RandomForestRegressor(n_estimators=100, min_samples_leaf=5,
                                  random_state=0, n_jobs=-1).fit(df[FEATURES], regret[:, i])
            for i in range(len(RULES))]


def pick_rules(forests, df):
    predicted = np.column_stack([f.predict(df[FEATURES]) for f in forests])
    cheapest = predicted.min(axis=1, keepdims=True)
    picks = []
    for row, lowest in zip(predicted, cheapest[:, 0]):
        for i, rule in enumerate(RULES):          # calmest first when almost tied
            if row[i] <= lowest + CALM_MARGIN:
                picks.append(rule)
                break
    return picks


def extra_cost_percent(df, picks):
    costs = df[COST_COLS].values
    chosen = costs[np.arange(len(df)), [RULES.index(p) for p in picks]]
    return (chosen.sum() / costs.min(axis=1).sum() - 1) * 100


def close_to_best(df, picks):
    costs = df[COST_COLS].values
    chosen = costs[np.arange(len(df)), [RULES.index(p) for p in picks]]
    return (chosen <= costs.min(axis=1) * (1 + TIE_MARGIN) + 1e-9).mean() * 100


# ---------- train ----------
forests = train_selector(train)
explainer = DecisionTreeClassifier(max_depth=2, min_samples_leaf=10, random_state=0)
explainer.fit(train[FEATURES], train["best"])
joblib.dump(dict(forests=forests, rules=RULES, features=FEATURES), "selector_model.joblib")
joblib.dump(dict(model=explainer, features=FEATURES), "explainer_tree.joblib")

# ---------- exam ----------
ai_picks = pick_rules(forests, test)
tree_picks = list(explainer.predict(test[FEATURES]))
players = [("AI selector (forests)", ai_picks), ("Explainer tree (readable)", tree_picks)]
players += [("always " + r, [r] * len(test)) for r in RULES]

print("=== EXAM on %d unseen days: extra cost vs the answer key (lower = better) ===" % len(test))
for name, picks in players:
    print("%-27s extra cost %6.2f%% | within 1%% of best on %5.1f%% of days"
          % (name, extra_cost_percent(test, picks), close_to_best(test, picks)))
print("%-27s extra cost   0.00%%  (but it plays 4 pretend days for every decision)"
      % "answer key")

# ---------- by owner focus ----------
focus = test["w_wait"] / (test["w_low"] + test["w_shortfall"])
groups = {"low-battery focus": focus <= 0.1, "mixed": (focus > 0.1) & (focus <= 0.5),
          "waiting focus": focus > 0.5}
print("\n=== By what the owner cares about (extra cost %) ===")
for name, mask in groups.items():
    sub = test[mask].reset_index(drop=True)
    line = "%-18s (%3d days) AI %5.2f%%" % (name, len(sub), extra_cost_percent(sub, pick_rules(forests, sub)))
    for rule in ("FCFS", "Hybrid (30)", "Re-rank"):
        line += " | always %s %5.2f%%" % (rule, extra_cost_percent(sub, [rule] * len(sub)))
    print(line)

# ---------- how often does the AI choose each rule? ----------
print("\n=== Rules the AI chose on exam days ===")
print(pd.Series(ai_picks).value_counts().to_string())

# ---------- the readable flowchart ----------
print("\n=== Explainer tree (read it like 20 Questions) ===")
print(export_text(explainer, feature_names=FEATURES))
print("Saved selector_model.joblib and explainer_tree.joblib")
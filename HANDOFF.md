# HANDOFF: EV Charging Controller

Repo: https://github.com/NancyDangi03/ev-charging-controller
Last updated: 2026-12-10 (update this line every session)

Paste this file at the start of a new conversation, plus any code files relevant to the task.
User is a beginner: explain everything simply, step by step, "like to a 10 year old", one small step at a time.
User does not want to pay for AI tools. Windows + VS Code + a `.venv`. Project sits inside OneDrive (if it ever gets slow/sync conflicts, suggest moving it out).

## What the project is
A Python simulation of a smart EV charging station (3 plugs at 7 kW, optional station limit e.g. 14 kW).
Four scheduling rules: `FCFS`, `Sticky (score)`, `Re-rank`, `Hybrid (30)`; Equal vs Priority power sharing.
NEW direction (teacher's request): an AI that CHOOSES the rule for a day, based on what the station owner cares about.
Streamlit dashboard now has 4 tabs: One rule / Compare the four rules / Inspect a minute / Smart controller.
The Smart controller tab has been run by the user in real Streamlit and works.

## Key findings (all simulated)
Rules (500 days, 8 vans, 3 plugs, no limit): Hybrid cuts shortfall ~44% vs FCFS (37.1 vs 66.1); lowest battery 62.2% vs 44.9%;
vans under 50% 0.87 -> 0.19; 5 plug swaps vs 237 for Re-rank; cost = avg wait 45.0 vs 32.9 min.
Rejected: "hopeless-vehicle penalty" (abandons low-battery vans).

Sensitivity to charging speed (0.3 / 0.5 / 0.7 %/min; slow rate kept at 0.4x): Hybrid beats FCFS on shortfall AND lowest battery at
every speed and limit. Shortfall cut: no limit 6% / 44% / 74%; 14 kW 1% / 12% / 40%. Wait always higher (+3 to +12 min).
Plug swaps: Hybrid 4-5 vs Re-rank 171-300. Size of the win depends on how squeezed the station is.

AI selector (exam = last 600 of 3000 synthetic days, extra total cost vs the answer key, lower = better):
AI selector 2.10% (65% of days within 1% of best) | always Hybrid 2.60% | always Re-rank 2.61% | readable tree 2.77% |
always Sticky 6.72% | always FCFS 12.36%.
By owner focus: waiting-focus AI 2.17% vs Hybrid 3.83% (clear win); mixed 2.65% vs 2.47% (Hybrid slightly better);
low-battery focus 1.45% vs Hybrid 1.64%, Re-rank alone 1.12% (beats the AI).
Max possible gain over best fixed rule is only ~2.6%; AI closes ~a fifth of the gap. Selling point = adapts to the owner's
priorities instantly instead of simulating 4 days. A plain "guess the winner's name" classifier did NOT beat always-Hybrid;
predicting each rule's extra cost (regret) did. Calm-rule margin (2 cost units) costs ~0.2 pts (1.87% without) but cuts
Re-rank picks 245 -> 53.

## Code map (repo: https://github.com/NancyDangi03/ev-charging-controller, all committed except README/HANDOFF updates below)
Simulation: `battery.py` (charging rate is a swappable model: make_step_rate / use_rate_model), `scoring.py` (priority_score,
rank_fleet, rank_fcfs, slack_minutes uses minutes_to_reach, make_rank_smart), `power.py`, `fleet.py` (make_random_fleet(seed, n=8)),
`controller.py`, `experiments.py` (RULES, average_results, count_plug_changes, sweep), `history.py` (uses make_random_fleet(seed)),
`main.py`, `sweep_main.py`, `noise_check.py`, `chart.py` (draws results.png; the repo file is chart.py).
Smart controller: `objective.py` (cost = low*depth_below_50 + shortfall*depth_below_80 + wait*avg_wait),
`menu.py` (SMALL_MENU default = 4 rules equal sharing, calmest first; WIDE_MENU 12 options parked; DEFAULT_MENU switch),
`selector.py` (choose_option = slow answer key, deep-copies fleet, 1% tie -> calmer), `make_training_data.py` (3000 days,
4-12 vans, 2-4 plugs, limit None/10/14/21, dials low{0.5,1,2,5} shortfall{0.5,1,2} wait{0.1,0.3,1,3}; describe() = the facts),
`train_selector.py` (first 2400 train / last 600 exam; forests predict regret; explainer tree depth 2; writes
selector_model.joblib + explainer_tree.joblib), `smart_controller.py` (decide(), answer_key(), explain_tree()),
`smart_tab.py` (4th tab UI), `sensitivity_check.py`, `try_selector.py`, `dashboard.py`, `requirements.txt`, `.gitignore`
(.venv/, __pycache__/, *.joblib, training_data.csv).
To rebuild after a fresh clone: pip install -r requirements.txt; python make_training_data.py; python train_selector.py.

## Things the user observed in the Smart controller tab (explained to them already)
- The readable tree never looks at the owner's sliders (only squeeze, battery, stay), so it cannot react to them; the AI selector can.
- With waiting turned up the AI/tree picked Hybrid while the answer key picked Sticky (3.8% worse): a real, honest miss.
- Power limit 7 kW => squeeze 1.84 (one plug's worth of power); all rules look similar, AI 1.2% off = near miss.
- Seeds 0 and 1 gave blue (miss) boxes at their slider settings; expected ~1 day in 3 is not within 1%.
- Squeeze = energy needed / energy deliverable (e.g. 369 / 600 = 0.615); above 1 someone must leave short.

## Remaining plan (today is Thu 2026-12-10; original 2-week plan started 2026-12-08, ends ~2026-12-22)
- [x] README rewritten (new sections: sensitivity, smart controller, 4 tabs, files, how to run) -> user must commit it
- [ ] Retake screenshots: dashboard.png (should show 4 tabs) and save the Smart controller tab as smart_controller.png (README links both)
- [ ] results.png: charts.py/chart.py still draws only the 4-rule bar chart at 3 chargers (fine); optional: add an exam-results chart
- [ ] 50-day scoreboard button on the Smart controller tab: runs 50 fresh days with the current sliders/plugs/limit and shows how often
      the AI is within 1% / 1-5% / >5% of the best, side by side with "always Hybrid" and "always FCFS" on the SAME days
      (purpose: replace a few anecdotal days with evidence, and show where the AI loses too; dashboard fleets come from
      make_random_fleet, a different generator than the training days, so it is a mild out-of-sample check).
      Also planned: friendlier box colours (green <=1%, blue 1-5% "close", orange >5% "missed").
- [ ] Slides + 2-minute no-notes walkthrough practice
- [ ] Fresh-clone test: clone into a new folder, new venv, pip install -r requirements.txt, run make_training_data.py,
      train_selector.py, then streamlit; confirm all four tabs work. Remove dead loop in main.py (penalty loop builds `rule`, never used).
- [ ] Feature freeze ~2026-12-19
- PARKED / unresolved: TC-X lab session for a real charging curve (log template: cell_charge_log.csv, not committed).
  The "Day 3 cutoff" has passed; user has not said whether a slot exists. Fallback: phone/power-bank USB-meter log, public cell
  dataset (NASA PCoE / CALCE / Oxford; verify licence), or a literature-shaped CC-CV curve with knee/taper swept as sensitivity;
  label honestly "literature-shaped, not measured". The rate model in battery.py is pluggable (use_rate_model).
- PARKED: minimum-charge guarantee (bring vans to ~50% before topping others to 80%); per-van trip needs; early warning using
  scoring.get_in_trouble; WIDE_MENU; retraining the AI at other charging speeds.

## Honest caveats to say out loud in the talk
- Everything is simulated; charging speed is an assumption (sensitivity-tested 0.3-0.7, never measured).
- The answer key and training days assume arrivals/departures are known in advance (a day-ahead planner).
- AI gain over the best fixed rule is small; it is not always right (about 2 days in 3 within 1%).
- The AI is only trained for 4 rules with equal power sharing, one charging speed, synthetic days from the same simulator.
# HANDOFF: EV Charging Controller

Repo: https://github.com/NancyDangi03/ev-charging-controller
Last updated: 2026-12-09 (update this line every session)

Paste this file at the start of a new conversation, plus any code files relevant to the task.

## What the project is
Python simulation of a smart EV charging station. It compares four scheduling rules
(`FCFS`, `Sticky (score)`, `Re-rank`, `Hybrid (30)`) under a station power limit
(e.g. 14 kW over 3 plugs at 7 kW/plug) with Equal vs Priority power sharing.
Includes a 3-tab Streamlit dashboard (`dashboard.py`).

## Key findings so far (500 days, 8 vans, no power limit unless stated)
- Hybrid (30) cuts total shortfall ~44% vs FCFS (37.1 vs 66.1).
- Protects worst-off vans: lowest battery avg 62.2% vs 44.9%; vans under 50% per day 0.87 -> 0.19.
- Avoids pointless plug swapping: 5 swaps vs 237 for pure Re-rank.
- Cost: higher average wait (45.0 vs 32.9 min).
- Rejected: "hopeless-vehicle penalty" (abandoned low-battery vans, worsened shortfall).

## Biggest weakness
Charging speed is an ASSUMPTION: 0.5 %/min below 80%, 0.2 %/min at 80%+.
Two fixes planned: (1) sensitivity check, (2) real charging-curve shape.

## Code architecture (what I know; files marked "not reviewed" were never shared)
- `battery.py`: `charge_one_minute(battery, power_fraction)`, `minutes_to_reach`.
  REFACTORED: rate now comes from a swappable model (`rate_at`, `make_step_rate`,
  `use_rate_model` context manager). Default behaviour identical to the original.
- `power.py`: `PLUG_KW = 7`, `share_power(vans, limit_kw, mode)` returns a power fraction per van.
- `fleet.py`: `make_vehicle`, `make_fleet` (4-van demo), `make_random_fleet(seed, n=8)`
  (battery 10-60, arrival 300-420, stay 60-240 min).
- `controller.py`: `run_one_minute`, `run_day`, `finish_day`. Rules are passed as
  `sticky`, `stick_bonus`, `rank_function`.
- `experiments.py`: `RULES` dict, `summarize`, `worst_case`, `average_results(rule, plugs, runs=100)`,
  `count_plug_changes(bonus)`, `sweep(...)`. Seeds are shared across rules (paired comparison).
- `scoring.py`: NOT REVIEWED (has `rank_fcfs`, `rank_fleet`, `make_rank_smart`).
- `main.py`, `sweep_main.py` (500 runs), `noise_check.py`, `history.py`, `charts.py`,
  `dashboard.py`: only main.py / sweep_main.py reviewed.
- Small cleanup: in `main.py` the `for penalty in (0, 25, 50, 100)` loop builds `rule` but never uses it (dead code).

## Plan (2 weeks from 2026-12-08)
- [ ] Days 1-2: lab session on TC-X cell; log to `cell_charge_log.csv` (20+ rows)
      (columns: time_min, voltage_V, current_A, capacity_mAh, temp_C, phase, notes)
- [ ] Days 2-3: sensitivity check, `sensitivity_check.py` (0.3 / 0.5 / 0.7 %/min, 500 runs)
- [ ] Days 3-5: build measured rate-vs-battery-level curve as a rate model, plug into
      `use_rate_model`, compare measured vs assumed side by side
- [ ] Days 6-7: update README.md, results.png, dashboard.png, slides
- [ ] Days 8-10 (optional): minimum-charge guarantee (bring vans to ~50% before topping others to 80%)
- [ ] Days 11-14: feature freeze, fresh-clone test, 2-min no-notes dashboard walkthrough

### Lab-data fallback (if no lab slot by end of Day 3)
Decision rule: no confirmed slot by Day 3 -> switch to fallback, do not wait.
1. Bench-style data without the lab: log a phone/power-bank charge with a USB power meter
   (time, voltage, current, battery %), or use a public cell dataset (NASA PCoE Li-ion,
   CALCE, Oxford). Verify the dataset and its licence before using.
2. Parameterised CC-CV model from literature: constant rate up to a knee (~75-85% SoC),
   then exponential taper. Sweep knee and taper strength as sensitivity parameters.
3. Be honest in README/slides: label it "literature-shaped, not measured".
Because the rate model is pluggable, only the curve source changes, not the simulator.


## PROGRESS UPDATE (2026-12-09): the project is now a "smart controller"
Direction change: teacher asked for an AI that chooses the rule. Done so far:
- [x] Sensitivity check (0.3/0.5/0.7 %/min): Hybrid beats FCFS on shortfall AND worst-off vans at every speed
      (shortfall cut 6% / 44% / 74% without a limit; 1% / 12% / 40% at 14 kW). Wait is always higher (+8-12 min).
      Plug swaps: Hybrid 4-5 vs Re-rank 171-300. Win size depends on how squeezed the station is.
- [x] `objective.py`: score card (cost = 5*low_depth_below_50 + 1*shortfall + 0.3*avg_wait; lower = better)
- [x] `menu.py`: SMALL_MENU (4 rules, equal sharing) is the default. WIDE_MENU (12 options incl. priority sharing,
      stick_bonus 10/30/100) is parked: it helped ~8% on busy 14 kW days only. Switch via DEFAULT_MENU.
- [x] `selector.py`: choose_option() = "pretend first" answer key (plays 4 pretend days, picks cheapest; 1% tie -> calmer rule)
- [x] `make_training_data.py` -> training_data.csv (3000 random days; features + all 4 costs + dials)
- [x] `train_selector.py`: first 2400 days train, last 600 test. Judged by EXTRA COST vs answer key.
      AI selector (forests predicting each rule's extra cost) 2.10% with calm-rule margin (1.87% without it; margin halves
      pointless Re-rank picks, costs ~0.2 pts) | explainer tree 2.77% |
      always Hybrid 2.60% | always Re-rank 2.61% | always Sticky 6.72% | always FCFS 12.36%.
      By owner focus: waiting-focus AI 2.17% vs always-Hybrid 3.83% (clear win); mixed 2.65% vs 2.47% (no win);
      low-battery focus 1.45% vs Hybrid 1.64% (Re-rank alone gets 1.12%, beats the AI). So AI helps mainly when waiting matters.
      NOTE: a plain classifier ("guess the winning name") did NOT beat always-Hybrid; predicting regret did.
- [x] Step 6: `smart_controller.py` (decide(): facts -> AI pick + readable-tree reasoning; answer_key() check) and
      `smart_tab.py` (4th dashboard tab). dashboard.py got 3 small edits (import, 4th tab name, `with tab_smart`).
      Logic tested; UI tested only against a stand-in streamlit (NOT in real Streamlit yet). On 8 vans/3 plugs/14 kW:
      AI within 1% of best on 101/150 days, ~2.2% extra cost. Assumes run_with_history uses make_random_fleet(seed).
      Added requirements.txt (streamlit, pandas, scikit-learn, matplotlib, joblib).
- [ ] Step 7: README, slides, fresh-clone test, 2-min talk

### Honest caveats to say out loud
- The answer key knows every van's arrival/departure in advance (a "day-ahead planner").
- Max possible gain over the best fixed rule is only ~2.6%; the AI gets roughly 20% of that gap (2.60% -> 2.10%). Its real selling point:
  it adapts to the owner's priorities instantly instead of simulating 4 days.
- Charging speed is still an assumption (lab curve is parked / fallback plan above).
- Fresh-clone note: files added this session: objective.py, menu.py, selector.py, make_training_data.py, train_selector.py,
  sensitivity_check.py, plus modified battery.py. Needs `pip install scikit-learn pandas`.

## Results log (fill in as experiments run)
| Date | Experiment | Result | Conclusion holds? |
|------|-----------|--------|-------------------|
|      | Sensitivity 0.3/0.5/0.7 | (run sensitivity_check.py) | |

## Open questions
- Does `scoring.py` call `minutes_to_reach`? (If yes, the rate model flows into scoring too.)
- Is 3 plugs / 14 kW the headline setup for the sensitivity check? (assumed yes)
- Hold the 80%+ rate at 0.4x of the fast rate in the sensitivity sweep? (assumed yes)
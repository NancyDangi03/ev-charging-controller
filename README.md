# EV Charging Controller

A Python simulation of a smart EV charging station. The station has a few plugs and more vehicles than plugs, so something has to decide which vehicle charges each minute. This project compares four ways of making that decision, including a normal first-come-first-served queue as the baseline, adds a station power limit and a dashboard for exploring the results, and finishes with a small AI that picks the best rule for a given day based on what the station owner cares about.

**Status:** simulation, four rules, power limit, charging-speed sensitivity check, AI rule selector and a four-tab dashboard are working. Real lab data on the charging curve and demand prediction are not done yet (see Limits).

## The problem

Vehicles arrive at a station with different battery levels and departure times. Every vehicle should leave with at least 80% battery, but there are not enough plugs for everyone at once, and the whole station can only draw a limited amount of power. Charging in arrival order is simple, but it can leave a nearly empty vehicle waiting while a half-full one holds a plug.

## How it works

Every simulated minute the controller answers two questions:

1. **Who gets a free plug?** The vehicle that arrived first, or the most urgent one?
2. **Can a vehicle that is already charging be bumped** if a more urgent one arrives?

| Rule                | Who gets a free plug?  | Can a charging vehicle be bumped?                                             |
| ------------------- | ---------------------- | ----------------------------------------------------------------------------- |
| **FCFS** (baseline) | Earliest arrival       | No                                                                            |
| **Sticky (score)**  | Highest priority score | No, it keeps its plug until it reaches 80%                                    |
| **Re-rank**         | Highest priority score | Yes, plugs are reassigned every minute                                        |
| **Hybrid (30)**     | Highest priority score | Only if the newcomer beats the charging vehicle's score plus a 30-point bonus |

**Priority score** (higher means more urgent):

```
score = (100 - battery %) + 100 / hours until departure + 0.1 * minutes waited
```

Hours until departure never drops below 15 minutes, which avoids dividing by zero. In the hybrid rule a vehicle already on a plug gets +30 points, so the plug does not swap back and forth between vehicles with almost equal scores.

**One simulated minute:** vehicles whose time has come leave; vehicles that have arrived and are below 80% need a plug; the rule decides who gets the plugs; power is shared if there is a station limit; charging vehicles gain battery; everyone else waits one more minute.

## Power limit

A station has a main supply limit, like the fuse in a house. Each plug can deliver 7 kW, and the station may be limited to less than the plugs could draw together (for example 14 kW for 3 plugs). When too much power is wanted, it is shared in one of two ways:

- **Equal:** every charging vehicle gets the same fraction of its full speed.
- **Priority:** the most important vehicles get full power first, and the rest get what is left, possibly nothing.

A safety check stops the simulation with an error if the station's total draw ever goes above the limit. It never fired in any run. A vehicle that holds a plug but gets no power counts as waiting.

## Dashboard

A small web page (Streamlit) with four tabs:

- **One rule:** one simulated day under the chosen rule: each van's battery over time, the station's power draw, and a table of the vans.
- **Compare the four rules:** the same day under all four rules, with a summary, each van's final battery per rule, and a battery chart per rule.
- **Inspect a minute:** pick a minute of the day and see every van's battery, score and status (charging or waiting) under each rule.
- **Smart controller:** set what the owner cares about (vans leaving very low, vans leaving under 80%, waiting) and the AI picks a rule for the day. It is shown next to a readable decision tree and the slow "answer key", with each rule's real cost and the tree's reasoning in plain English. A **50-day scoreboard** button replays 50 other days with the current settings and grades the AI against the answer key and against always using one fixed rule, so it can lose as well as win.

The sidebar sets the number of plugs, the power limit, the sharing mode and the **day**. A day is one of 100 random sets of 8 vans, chosen by a number (the random seed); the same number always gives the same vans.

![dashboard](dashboard.png)

![smart controller tab](smart_controller.png)

## What is real and what is simulated

Everything in the results is **simulated**.

- Each day has 8 vehicles with random battery levels (10 to 60%), arrival times (5:00 to 7:00 AM) and stays (1 to 4 hours), made with Python's `random` module. A fixed seed makes every rule see exactly the same days.
- The charging speed is an **assumption**: 0.5 percentage points per minute below 80%, and 0.2 from 80% up. It has **not** been measured from lab cells yet. The sensitivity check below tests how much this assumption matters.
- The 7 kW per plug, the 14 kW station limit, the 80% target and the score weights are my own choices and have not been tuned.
- The AI is trained and tested on 3000 simulated days made by the same simulator, so its results say how well it copies the simulator's best choice, not how it would do at a real station.

## Results

500 simulated days, 8 vehicles per day, 3 plugs, no power limit.

| Rule           | Vans under 80% | Shortfall | Avg wait (min) | Avg lowest battery (%) | Vans under 50% |
| -------------- | -------------- | --------- | -------------- | ---------------------- | -------------- |
| FCFS           | 2.84           | 66.1      | 32.9           | 44.9                   | 0.87           |
| Sticky (score) | 2.90           | 52.7      | 34.3           | 54.1                   | 0.52           |
| Re-rank        | 2.77           | 37.2      | 44.2           | 62.2                   | 0.19           |
| Hybrid (30)    | 2.82           | 37.1      | 45.0           | 62.2                   | 0.19           |

Shortfall is how far below 80% vehicles leave, added up (a vehicle leaving at 30% adds 50).

![results](results.png)

**Why 500 days.** With 100 days, FCFS looked slightly best on vans under 80% (2.81 against 2.83 to 2.85). With 500 days that order changed, so differences of a few hundredths are treated as ties. Differences of tens, like a shortfall of 66 against 37, held up.

**Plug swapping.** Three identical vehicles and one plug show why the hybrid bonus exists. The minimum possible number of plug changes is 3.

| Bonus        | 0 (re-rank) | 30 | 100 | 1000 (almost sticky) |
| ------------ | ----------- | --- | --- | -------------------- |
| Plug changes | 237         | 5  | 3   | 3                    |

## Which rule when

500 days per condition, 8 vehicles, equal power sharing. "Tied" means within about 5%.

| Condition                             | Smallest shortfall | Fewest vans under 80% | Shortest waiting    | Best worst-off vehicle |
| ------------------------------------- | ------------------ | --------------------- | ------------------- | ---------------------- |
| 2 plugs (a 14 kW limit has no effect) | Hybrid / re-rank   | FCFS                  | FCFS                | Hybrid / re-rank       |
| 3 plugs, no limit                     | Hybrid / re-rank   | Tied (2.77 to 2.90)   | FCFS (sticky close) | Hybrid / re-rank       |
| 3 plugs, 14 kW                        | Hybrid / re-rank   | FCFS                  | FCFS (sticky close) | Hybrid / re-rank       |
| 4 plugs, no limit                     | Hybrid / re-rank   | Hybrid / re-rank      | FCFS (sticky close) | Hybrid / re-rank       |
| 4 plugs, 14 kW                        | Hybrid / re-rank   | FCFS                  | FCFS (sticky close) | Hybrid / re-rank       |

With 3 plugs and a 14 kW limit (equal sharing, 500 days):

| Rule           | Vans under 80% | Shortfall | Avg wait (min) | Avg lowest battery (%) | Vans under 50% |
| -------------- | -------------- | --------- | -------------- | ---------------------- | -------------- |
| FCFS           | 4.75           | 123.9     | 45.3           | 32.8                   | 1.77           |
| Sticky (score) | 5.18           | 116.8     | 46.2           | 39.7                   | 1.52           |
| Re-rank        | 5.93           | 109.6     | 54.6           | 46.4                   | 1.14           |
| Hybrid (30)    | 6.10           | 109.5     | 54.9           | 47.2                   | 1.03           |

## What I found

- Without a power limit and with 3 plugs, the hybrid cuts total shortfall by about 44% compared with FCFS (37.1 against 66.1).
- It protects the worst-off vehicle: the lowest battery of the day averages 62.2% instead of 44.9%, and vehicles under 50% drop from 0.87 to 0.19 per day.
- It swaps plugs 5 times in the identical-vehicle test, against 237 for pure re-rank. Re-rank and the hybrid are tied on every result table, so the lower swapping is the reason to prefer the hybrid.
- **The cost:** average waiting rises from 32.9 to 45.0 minutes, because waiting is shifted onto vehicles that can afford it. FCFS has the shortest waiting in every condition tested (sticky is close).
- The smarter rules reduce how badly vehicles miss the target, not always how many miss it. FCFS usually has the fewest vehicles under 80%, except with spare capacity (4 plugs, no limit), where re-rank and the hybrid do.
- A 14 kW limit makes every rule worse but does not change which rule has the smallest shortfall. With 2 plugs it has no effect, because 2 x 7 kW = 14 kW.
- Equal against priority sharing (hybrid, 3 plugs, 14 kW, 100 days): priority gives slightly fewer short vehicles (5.55 against 6.04) and a similar shortfall (108.5 against 112.3), but much longer waiting (79.0 against 55.8 minutes), because the starved vehicle waits the whole time.

I choose the hybrid when avoiding badly short vehicles matters most, because it protects the worst case and avoids pointless plug swapping, at the cost of longer waits for vehicles with time to spare. If the goal is the shortest waiting, or the fewest vehicles reaching 80% under tight capacity, FCFS is hard to beat.

## Does it depend on the charging speed?

The charging speed is my biggest assumption, so I reran the comparison at three speeds below 80%: 0.3, 0.5 (the original) and 0.7 percentage points per minute. The speed above 80% was kept at 0.4 times the faster speed. 500 days, 8 vehicles, 3 plugs, equal sharing. Each cell shows FCFS then Hybrid (30).

| Speed (%/min) | Power limit | Shortfall                | Lowest battery (%) | Avg wait (min) |
| ------------- | ----------- | ------------------------ | ------------------ | -------------- |
| 0.3           | none        | 156.0 to 146.8 (6% less) | 30.0 to 42.3       | 49.5 to 57.0   |
| 0.3           | 14 kW       | 208.3 to 206.3 (1% less) | 25.8 to 34.8       | 55.4 to 58.5   |
| 0.5           | none        | 66.1 to 37.1 (44% less)  | 44.9 to 62.2       | 32.9 to 45.0   |
| 0.5           | 14 kW       | 123.9 to 109.5 (12% less)| 32.8 to 47.2       | 45.3 to 54.9   |
| 0.7           | none        | 23.5 to 6.1 (74% less)   | 62.7 to 75.2       | 19.9 to 29.8   |
| 0.7           | 14 kW       | 65.7 to 39.3 (40% less)  | 44.5 to 61.2       | 33.2 to 45.2   |

- **The direction never changes.** At every speed the hybrid has the smaller shortfall and the higher lowest battery, and FCFS has the shorter waiting. The hybrid also swaps plugs 4 to 5 times against 171 to 300 for re-rank in the identical-vehicle test.
- **The size of the benefit does.** The more squeezed the station is (slow charging, or a power limit), the smaller the shortfall reduction, from 74% down to 1%. When there is not enough energy for everyone, no rule can create more. The hybrid still lifts the lowest battery by 9 to 17 points, so it changes who is short, not how much total shortage there is.
- The 0.5 row matches the original results, so the refactor that made the speed adjustable did not change them.

Run it with `python sensitivity_check.py`.

## Smart controller: an AI that picks the rule

No single rule is best on every day, and what counts as "best" depends on what the station owner cares about. So the controller can choose the rule itself.

**The score card.** A finished day gets one cost (lower is better), set by three owner-chosen dials:

```
cost = low * (how far vans ended below 50%, added up)
     + shortfall * (how far vans ended below 80%, added up)
     + wait * (average waiting minutes per van)
```

**The answer key.** To find the best rule for a day, play that day on paper once per rule and pick the cheapest. If two rules are within 1%, take the calmer one (fewer plug swaps). This is always right by definition, but it simulates four days for every decision, and it knows every van's arrival and departure in advance.

**Practice days.** I made 3000 random days (4 to 12 vans, 2 to 4 plugs, power limit none, 10, 14 or 21 kW, random battery levels, stays and owner dials) and saved simple facts about each one that are known before the day starts, such as vans per usable plug, average and lowest battery, stays, the dials and a **squeeze** number (energy the vans need divided by the energy the station can deliver; above 1 means someone must leave short). Each day is saved with the cost of all four rules.

**The AI.** For each rule, a random forest learns to predict how much extra that rule would cost compared with the best rule on that day, from those facts. The controller picks the rule with the smallest predicted extra cost, taking the calmer rule when it is nearly tied. A second, much smaller decision tree is trained only to be readable (it is the "Readable tree" on the dashboard).

**The exam.** It was trained on the first 2400 days and tested on the last 600, which it had never seen. The table shows how much extra total cost each player adds compared with the answer key (lower is better).

| Player                            | Extra cost vs answer key | Days within 1% of best |
| --------------------------------- | ------------------------ | ---------------------- |
| **AI selector (forests)**         | **2.10%**                | 65.0%                  |
| Always Hybrid (30)                | 2.60%                    | 58.0%                  |
| Always Re-rank                    | 2.61%                    | 58.2%                  |
| Readable tree                     | 2.77%                    | 62.5%                  |
| Always Sticky (score)             | 6.72%                    | 49.5%                  |
| Always FCFS                       | 12.36%                   | 32.7%                  |

By what the owner cares about (extra cost, exam days only):

| Owner cares most about | Days | AI    | Always Hybrid | Always Re-rank | Always FCFS |
| ---------------------- | ---- | ----- | ------------- | -------------- | ----------- |
| Low batteries          | 212  | 1.45% | 1.64%         | 1.12%          | 15.84%      |
| Mixed                  | 218  | 2.65% | 2.47%         | 2.73%          | 13.42%      |
| Waiting                | 170  | 2.17% | 3.83%         | 4.14%          | 7.16%       |

**What this shows, honestly:**

- The AI beats every fixed rule overall, but only by a small margin. The best fixed rule already costs only 2.6% more than the answer key, and the AI closes about a fifth of that gap (2.60% to 2.10%).
- Its clear win is when the owner cares mostly about waiting (2.17% against 3.83% for always-Hybrid). When priorities are mixed it roughly ties (always-Hybrid is slightly better), and when the owner mostly cares about low batteries, always using Re-rank did better than the AI (1.12% against 1.45%).
- It is right (within 1%) on about two days in three. On the rest it is usually off by a few percent, which the dashboard tab shows live.
- Its advantage over the answer key is speed: it decides from a few numbers instead of simulating four days.
- My first attempt trained a classifier to guess the winning rule's name, and it did no better than always using Hybrid, because many days have near-ties. Predicting each rule's extra cost instead is what worked.
- A wider menu (12 options, adding priority power sharing and different hybrid bonuses) cut the cost by about 8% on busy 14 kW days (about 3% on very packed ones) and made no difference when there was no power limit. I kept the four-rule menu for simplicity; the wider one is in `menu.py` and can be switched on in one line.
- The dashboard's 50-day scoreboard also ignores gaps of 2 cost points or less (too small to matter), so its "within 1%" counts are a little kinder than the exam above. With 50 days, differences under about half a percentage point are noise.
- The readable tree only looks at the station and the vans, not at the owner's dials, so it cannot react to them. The AI selector does.

## What I tried and rejected

A **hopeless vehicle** is one that cannot reach 80% before it leaves, even if charged immediately (negative slack). I tried subtracting points from its score so plugs go to vehicles that can still be saved (100 days, 3 plugs).

| Penalty          | Under 80% | Shortfall | Lowest battery | Under 50% |
| ---------------- | --------- | --------- | -------------- | --------- |
| 0 (plain hybrid) | 2.85      | 38.8      | 61.0           | 0.16      |
| 25               | 2.58      | 40.9      | 60.0           | 0.22      |
| 50               | 2.21      | 45.6      | 56.2           | 0.43      |
| 100              | 1.97      | 57.8      | 48.3           | 1.01      |

The penalty lowers the number of vehicles under 80%, but only by abandoning the hopeless ones: shortfall rises, the worst-off vehicle gets worse, and more vehicles end up below 50%. It failed the safety rule I set beforehand (shortfall must not rise, lowest battery must stay near 61, vehicles under 50% must stay near 0.16), so I rejected it.

## Limits and next steps

- Simulated data only. The charging curve is an assumption: the sensitivity check shows the conclusions hold at 0.3 to 0.7 %/min, but the real curve shape has not been measured. A lab measurement with the TC-X is still to do. Public datasets (for example ACN-Data) could provide real arrival and departure patterns.
- The AI was trained and tested on days from the same simulator that defines the answer, using one fixed charging speed (0.5 %/min). It has not been retrained for other speeds.
- The answer key and the AI's practice days assume the station knows every van's arrival and departure time in advance, like a day-ahead booking system. A live system would only know the vans already there.
- The AI only chooses between four rules with equal power sharing. It was not trained for priority sharing.
- Mainly tested with 4 to 12 vehicles, 2 to 4 plugs and limits of 10 to 21 kW.
- The power model is simple: one fixed value per plug and one station limit. There is no electricity price and no prediction of battery demand.
- The hopeless-vehicle and priority-sharing results come from 100 days and have not been repeated with 500.
- Idea to try: guarantee every vehicle a minimum charge (for example 50%) before topping others up to 80%.

## Files

Simulation
- `battery.py`: charging over time and time to reach a target (the charging speed is a swappable model)
- `scoring.py`: priority score, ranking rules, slack
- `power.py`: sharing the station's power between charging vehicles
- `fleet.py`: vehicles, a small test fleet and random fleets
- `controller.py`: the one-minute step and the simulated day
- `experiments.py`: the four rules, metrics, averaged comparisons and the conditions sweep
- `history.py`: runs one day and records every minute for the dashboard
- `main.py`: prints the comparison tables
- `noise_check.py`, `sweep_main.py`: rerun the comparisons with more days
- `sensitivity_check.py`: reruns the comparison at three charging speeds (writes `sensitivity_results.csv` and `sensitivity_plug_changes.csv`)
- `chart.py`: draws `results.png`

Smart controller
- `objective.py`: the score card (cost of a finished day)
- `menu.py`: the options the controller can choose from (four rules by default)
- `selector.py`: the slow answer key that plays every option on paper and picks the cheapest
- `make_training_data.py`: makes the 3000 practice days (`training_data.csv`)
- `train_selector.py`: trains and tests the AI (writes `selector_model.joblib` and `explainer_tree.joblib`)
- `smart_controller.py`: the controller's decision and the readable tree's reasoning
- `smart_tab.py`: the dashboard's Smart controller tab
- `try_selector.py`: compares the wide and small menus

Dashboard
- `dashboard.py`: the Streamlit page

## How to run

Needs Python 3. Install the packages (ideally inside a virtual environment):

```
python -m pip install -r requirements.txt
```

The simulation and results:

```
python main.py
python chart.py
python sweep_main.py
python sensitivity_check.py
```

The smart controller needs its AI trained once before the dashboard's fourth tab works. The practice data and trained models are not stored in the repository, because they are quick to rebuild:

```
python make_training_data.py
python train_selector.py
```

Then start the dashboard:

```
python -m streamlit run dashboard.py
```
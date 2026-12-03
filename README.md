# EV Charging Controller

A Python simulation of a smart EV charging station. The station has a few plugs and more vehicles than plugs, so something has to decide which vehicle charges each minute. This project compares four ways of making that decision, including a normal first-come-first-served queue as the baseline, and adds a station power limit and a dashboard for exploring the results.

**Status:** simulation, four rules, power limit, results and dashboard are working. Real lab data and demand prediction are not done yet (see Limits).

## The problem

Vehicles arrive at a station with different battery levels and departure times. Every vehicle should leave with at least 80% battery, but there are not enough plugs for everyone at once, and the whole station can only draw a limited amount of power. Charging in arrival order is simple, but it can leave a nearly empty vehicle waiting while a half-full one holds a plug.

## How it works

Every simulated minute the controller answers two questions:

1. **Who gets a free plug?** The vehicle that arrived first, or the most urgent one?
2. **Can a vehicle that is already charging be bumped** if a more urgent one arrives?

| Rule | Who gets a free plug? | Can a charging vehicle be bumped? |
|---|---|---|
| **FCFS** (baseline) | Earliest arrival | No |
| **Sticky (score)** | Highest priority score | No, it keeps its plug until it reaches 80% |
| **Re-rank** | Highest priority score | Yes, plugs are reassigned every minute |
| **Hybrid (30)** | Highest priority score | Only if the newcomer beats the charging vehicle's score plus a 30-point bonus |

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

A small web page (Streamlit) with three tabs:

- **One rule:** one simulated day under the chosen rule: each van's battery over time, the station's power draw, and a table of the vans.
- **Compare the four rules:** the same day under all four rules, with a summary, each van's final battery per rule, and a battery chart per rule.
- **Inspect a minute:** pick a minute of the day and see every van's battery, score and status (charging or waiting) under each rule.

The sidebar sets the number of plugs, the power limit, the sharing mode and the **day**. A day is one of 100 random sets of 8 vans, chosen by a number (the random seed); the same number always gives the same vans.

![dashboard](dashboard.png)

## What is real and what is simulated

Everything in the results is **simulated**.

- Each day has 8 vehicles with random battery levels (10 to 60%), arrival times (5:00 to 7:00 AM) and stays (1 to 4 hours), made with Python's `random` module. A fixed seed makes every rule see exactly the same days.
- The charging speed is an **assumption**: 0.5 percentage points per minute below 80%, and 0.2 from 80% up. It has **not** been measured from lab cells yet.
- The 7 kW per plug, the 14 kW station limit, the 80% target and the score weights are my own choices and have not been tuned.

## Results

500 simulated days, 8 vehicles per day, 3 plugs, no power limit.

| Rule | Vans under 80% | Shortfall | Avg wait (min) | Avg lowest battery (%) | Vans under 50% |
|---|---|---|---|---|---|
| FCFS | 2.84 | 66.1 | 32.9 | 44.9 | 0.87 |
| Sticky (score) | 2.90 | 52.7 | 34.3 | 54.1 | 0.52 |
| Re-rank | 2.77 | 37.2 | 44.2 | 62.2 | 0.19 |
| Hybrid (30) | 2.82 | 37.1 | 45.0 | 62.2 | 0.19 |

Shortfall is how far below 80% vehicles leave, added up (a vehicle leaving at 30% adds 50).

![results](results.png)

**Why 500 days.** With 100 days, FCFS looked slightly best on vans under 80% (2.81 against 2.83 to 2.85). With 500 days that order changed, so differences of a few hundredths are treated as ties. Differences of tens, like a shortfall of 66 against 37, held up.

**Plug swapping.** Three identical vehicles and one plug show why the hybrid bonus exists. The minimum possible number of plug changes is 3.

| Bonus | 0 (re-rank) | 30 | 100 | 1000 (almost sticky) |
|---|---|---|---|---|
| Plug changes | 237 | 5 | 3 | 3 |

## Which rule when

500 days per condition, 8 vehicles, equal power sharing. "Tied" means within about 5%.

| Condition | Smallest shortfall | Fewest vans under 80% | Shortest waiting | Best worst-off vehicle |
|---|---|---|---|---|
| 2 plugs (a 14 kW limit has no effect) | Hybrid / re-rank | FCFS | FCFS | Hybrid / re-rank |
| 3 plugs, no limit | Hybrid / re-rank | Tied (2.77 to 2.90) | FCFS (sticky close) | Hybrid / re-rank |
| 3 plugs, 14 kW | Hybrid / re-rank | FCFS | FCFS (sticky close) | Hybrid / re-rank |
| 4 plugs, no limit | Hybrid / re-rank | Hybrid / re-rank | FCFS (sticky close) | Hybrid / re-rank |
| 4 plugs, 14 kW | Hybrid / re-rank | FCFS | FCFS (sticky close) | Hybrid / re-rank |

With 3 plugs and a 14 kW limit (equal sharing, 500 days):

| Rule | Vans under 80% | Shortfall | Avg wait (min) | Avg lowest battery (%) | Vans under 50% |
|---|---|---|---|---|---|
| FCFS | 4.75 | 123.9 | 45.3 | 32.8 | 1.77 |
| Sticky (score) | 5.18 | 116.8 | 46.2 | 39.7 | 1.52 |
| Re-rank | 5.93 | 109.6 | 54.6 | 46.4 | 1.14 |
| Hybrid (30) | 6.10 | 109.5 | 54.9 | 47.2 | 1.03 |

## What I found

- Without a power limit and with 3 plugs, the hybrid cuts total shortfall by about 44% compared with FCFS (37.1 against 66.1).
- It protects the worst-off vehicle: the lowest battery of the day averages 62.2% instead of 44.9%, and vehicles under 50% drop from 0.87 to 0.19 per day.
- It swaps plugs 5 times in the identical-vehicle test, against 237 for pure re-rank. Re-rank and the hybrid are tied on every result table, so the lower swapping is the reason to prefer the hybrid.
- **The cost:** average waiting rises from 32.9 to 45.0 minutes, because waiting is shifted onto vehicles that can afford it. FCFS has the shortest waiting in every condition tested (sticky is close).
- The smarter rules reduce how badly vehicles miss the target, not always how many miss it. FCFS usually has the fewest vehicles under 80%, except with spare capacity (4 plugs, no limit), where re-rank and the hybrid do.
- A 14 kW limit makes every rule worse but does not change which rule has the smallest shortfall. With 2 plugs it has no effect, because 2 x 7 kW = 14 kW.
- Equal against priority sharing (hybrid, 3 plugs, 14 kW, 100 days): priority gives slightly fewer short vehicles (5.55 against 6.04) and a similar shortfall (108.5 against 112.3), but much longer waiting (79.0 against 55.8 minutes), because the starved vehicle waits the whole time.

I choose the hybrid when avoiding badly short vehicles matters most, because it protects the worst case and avoids pointless plug swapping, at the cost of longer waits for vehicles with time to spare. If the goal is the shortest waiting, or the fewest vehicles reaching 80% under tight capacity, FCFS is hard to beat.

## What I tried and rejected

A **hopeless vehicle** is one that cannot reach 80% before it leaves, even if charged immediately (negative slack). I tried subtracting points from its score so plugs go to vehicles that can still be saved (100 days, 3 plugs).

| Penalty | Under 80% | Shortfall | Lowest battery | Under 50% |
|---|---|---|---|---|
| 0 (plain hybrid) | 2.85 | 38.8 | 61.0 | 0.16 |
| 25 | 2.58 | 40.9 | 60.0 | 0.22 |
| 50 | 2.21 | 45.6 | 56.2 | 0.43 |
| 100 | 1.97 | 57.8 | 48.3 | 1.01 |

The penalty lowers the number of vehicles under 80%, but only by abandoning the hopeless ones: shortfall rises, the worst-off vehicle gets worse, and more vehicles end up below 50%. It failed the safety rule I set beforehand (shortfall must not rise, lowest battery must stay near 61, vehicles under 50% must stay near 0.16), so I rejected it.

## Limits and next steps

- Simulated data only; the charging curve is an assumption and a lab measurement with the TC-X is still to do. Public datasets (for example ACN-Data) could provide real arrival and departure patterns.
- Mainly tested with 8 vehicles, 2 to 4 plugs and a 14 kW limit.
- The power model is simple: one fixed value per plug and one station limit. There is no electricity price and no prediction of battery demand.
- The hopeless-vehicle and priority-sharing results come from 100 days and have not been repeated with 500.
- Idea to try: guarantee every vehicle a minimum charge (for example 50%) before topping others up to 80%.

## Files

- `battery.py`: charging over time and time to reach a target
- `scoring.py`: priority score, ranking rules, slack
- `power.py`: sharing the station's power between charging vehicles
- `fleet.py`: vehicles, a small test fleet and random fleets
- `controller.py`: the one-minute step and the simulated day
- `experiments.py`: the four rules, metrics, averaged comparisons and the conditions sweep
- `history.py`: runs one day and records every minute for the dashboard
- `main.py`: prints the comparison tables
- `noise_check.py`, `sweep_main.py`: rerun the comparisons with more days
- `charts.py`: draws `results.png`
- `dashboard.py`: the Streamlit page

## How to run

Needs Python 3, matplotlib, pandas and Streamlit (`python -m pip install matplotlib pandas streamlit`).

```
python main.py
python charts.py
python sweep_main.py
python -m streamlit run dashboard.py
```
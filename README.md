# EV Charging Controller

A Python simulation of a smart EV charging station. The station has a few chargers and more vehicles than plugs, so something has to decide which vehicle gets a plug each minute. This project compares four ways of making that decision, including a normal first-come-first-served queue as the baseline.

**Status:** the simulation, four rules and results are working. A station power limit, a dashboard and real lab data are not done yet (see Limits).

## The problem

Vehicles arrive at a station with different battery levels and different departure times. Every vehicle should leave with at least 80% battery, but there are not enough chargers for everyone at once. Charging the vehicle that arrived first is simple, but it can leave a nearly empty vehicle waiting while a half-full one occupies a plug.

## How it works

The controller answers two questions every minute:

1. **Who gets a free plug?** The vehicle that arrived first, or the most urgent one?
2. **Can a vehicle that is already charging be bumped** if a more urgent one arrives?

The answers give four rules:

| Rule | Who gets a free plug? | Can a charging vehicle be bumped? |
|---|---|---|
| **FCFS** (baseline) | Earliest arrival | No |
| **Sticky (score)** | Highest priority score | No, a vehicle keeps its plug until it reaches 80% |
| **Re-rank** | Highest priority score | Yes, the plugs are reassigned every minute |
| **Hybrid (30)** | Highest priority score | Only if the newcomer beats the charging vehicle's score plus a 30-point bonus |

**Priority score** (higher means more urgent):

```
score = (100 - battery %) + 100 / hours until departure + 0.1 * minutes waited
```

Hours until departure never drops below 15 minutes, which avoids division by zero. In the hybrid rule, a vehicle already on a plug gets +30 points, so the plug does not swap back and forth between vehicles with almost equal scores.

**Metrics** (averaged over 100 simulated days):

- **Vans under 80%:** how many vehicles leave below the target.
- **Shortfall:** how far below 80% they are, added up. A vehicle that leaves at 30% adds 50.
- **Average wait:** minutes per vehicle spent waiting for a plug.
- **Lowest battery / vans under 50%:** how badly the worst-off vehicle is treated.

## What is real and what is simulated

Everything in the results is **simulated**.

- Each day has 8 vehicles with random battery levels (10 to 60%), arrival times (5:00 to 7:00 AM) and stays (1 to 4 hours), made with Python's `random` module. A fixed seed makes every rule see exactly the same 100 days.
- The charging speed is an **assumption**: 0.5 percentage points per minute below 80%, and 0.2 from 80% up. It has **not** been measured from lab cells yet.
- The 80% target and the score weights are my own choices and have not been tuned.

## Results

100 simulated days, 8 vehicles per day, 3 chargers.

| Rule | Vans under 80% | Shortfall | Avg wait (min) | Avg lowest battery (%) | Vans under 50% |
|---|---|---|---|---|---|
| FCFS | 2.81 | 70.3 | 33.4 | 42.6 | 0.96 |
| Sticky (score) | 2.96 | 55.8 | 34.7 | 53.0 | 0.58 |
| Re-rank | 2.83 | 38.8 | 44.8 | 61.3 | 0.17 |
| Hybrid (30) | 2.85 | 38.8 | 45.8 | 61.0 | 0.16 |

![results](results.png)

**Plug swapping.** Three identical vehicles and one charger show why the hybrid bonus exists. The minimum possible number of plug changes is 3.

| Bonus | 0 (re-rank) | 30 | 100 | 1000 (almost sticky) |
|---|---|---|---|---|
| Plug changes | 237 | 5 | 3 | 3 |

## What I found

- The hybrid cuts total shortfall by about 45% compared with FCFS (38.8 against 70.3).
- It protects the worst-off vehicle: the lowest battery of the day averages 61.0% instead of 42.6%, and vehicles under 50% drop from 0.96 to 0.16 per day.
- It swaps plugs 5 times in the identical-vehicle test, against 237 for pure re-rank, with almost the same results otherwise.
- **The cost:** average waiting rises from 33.4 to 45.8 minutes, because waiting is shifted onto vehicles that can afford it. The *number* of vehicles under 80% does not improve (2.85 against 2.81). The hybrid reduces how badly vehicles miss the target, not how many miss it.

I choose the hybrid because it protects the worst case and avoids pointless plug swapping, at the cost of longer waits for vehicles with time to spare.

## What I tried and rejected

A **hopeless vehicle** is one that cannot reach 80% before it leaves, even if it were charged immediately (negative slack). I tried subtracting points from its score so plugs go to vehicles that can still be saved.

| Penalty | Under 80% | Shortfall | Lowest battery | Under 50% |
|---|---|---|---|---|
| 0 (plain hybrid) | 2.85 | 38.8 | 61.0 | 0.16 |
| 25 | 2.58 | 40.9 | 60.0 | 0.22 |
| 50 | 2.21 | 45.6 | 56.2 | 0.43 |
| 100 | 1.97 | 57.8 | 48.3 | 1.01 |

The penalty lowers the number of vehicles under 80%, but only by abandoning the hopeless ones: shortfall rises, the worst-off vehicle gets worse, and more vehicles end up below 50%. It failed the safety rule I set beforehand (shortfall must not rise, lowest battery must stay near 61, vehicles under 50% must stay near 0.16), so I rejected it.

## Limits and next steps

- Simulated data only; the charging curve is an assumption and a lab measurement is still to do.
- Mainly tested with 8 vehicles and 3 chargers.
- Not implemented: a station power limit, a live dashboard, and any prediction of battery demand.
- Idea to try: guarantee every vehicle a minimum charge (for example 50%) before topping others up to 80%.

## Files

- `battery.py`: charging over time and time to reach a target
- `scoring.py`: priority score, ranking rules, slack
- `fleet.py`: vehicles, a small test fleet and random fleets
- `controller.py`: the one-minute step and the simulated day
- `experiments.py`: the four rules, metrics and averaged comparisons
- `main.py`: prints the comparison tables
- `charts.py`: draws `results.png`

## How to run

Needs Python 3 and matplotlib (`python -m pip install matplotlib`).

```
python main.py
python charts.py
```

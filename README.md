# EV Charging Controller

A Python simulation of a smart EV charging station. The station has a few plugs and more vehicles than plugs, so something has to decide which vehicle charges each minute. This project compares four ways of making that decision, including a normal first-come-first-served queue as the baseline, and adds a station power limit and a small dashboard.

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

## Power limit

A station has a main supply limit, like the fuse in a house. Each plug can deliver 7 kW, and the station may be limited to less than the plugs could draw together (for example 14 kW for 3 plugs). When too much power is wanted, it is shared in one of two ways:

- **Equal:** every charging vehicle gets the same fraction of its full speed.
- **Priority:** the most important vehicles get full power first, and the rest get what is left, possibly nothing.

A safety check stops the simulation with an error if the station's total draw ever goes above the limit. It never fired in any run. A vehicle that holds a plug but gets no power counts as waiting.

## Dashboard

A small web page (Streamlit) runs one simulated day and shows each van's battery over time, the station's power draw, and a table of the vans. The sidebar lets you change the rule, the number of plugs, the power limit and the **day**. A day is one of the 100 random sets of 8 vans, chosen by a number (the random seed); the same number always gives the same vans. A button compares all four rules over 100 days.

![dashboard](dashboard.png)

## What is real and what is simulated

Everything in the results is **simulated**.

- Each day has 8 vehicles with random battery levels (10 to 60%), arrival times (5:00 to 7:00 AM) and stays (1 to 4 hours), made with Python's `random` module. A fixed seed makes every rule see exactly the same 100 days.
- The charging speed is an **assumption**: 0.5 percentage points per minute below 80%, and 0.2 from 80% up. It has **not** been measured from lab cells yet.
- The 7 kW per plug, the 14 kW station limit, the 80% target and the score weights are my own choices and have not been tuned.

## Results

100 simulated days, 8 vehicles per day, 3 plugs, no power limit.

| Rule | Vans under 80% | Shortfall | Avg wait (min) | Avg lowest battery (%) | Vans under 50% |
|---|---|---|---|---|---|
| FCFS | 2.81 | 70.3 | 33.4 | 42.6 | 0.96 |
| Sticky (score) | 2.96 | 55.8 | 34.7 | 53.0 | 0.58 |
| Re-rank | 2.83 | 38.8 | 44.8 | 61.3 | 0.17 |
| Hybrid (30) | 2.85 | 38.8 | 45.8 | 61.0 | 0.16 |

Shortfall is how far below 80% vehicles leave, added up (a vehicle leaving at 30% adds 50).

![results](results.png)

**Plug swapping.** Three identical vehicles and one plug show why the hybrid bonus exists. The minimum possible number of plug changes is 3.

| Bonus | 0 (re-rank) | 30 | 100 | 1000 (almost sticky) |
|---|---|---|---|---|
| Plug changes | 237 | 5 | 3 | 3 |

**With a 14 kW station limit** (same 100 days, 3 plugs):

| Setup | Vans under 80% | Shortfall | Avg wait (min) | Avg lowest battery (%) | Vans under 50% |
|---|---|---|---|---|---|
| Hybrid, no limit | 2.85 | 38.8 | 45.8 | 61.0 | 0.16 |
| Hybrid, 14 kW, equal | 6.04 | 112.3 | 55.8 | 45.9 | 1.10 |
| Hybrid, 14 kW, priority | 5.55 | 108.5 | 79.0 | 45.6 | 1.09 |
| FCFS, 14 kW, equal | 4.74 | 127.9 | 46.0 | 31.5 | 1.85 |
| FCFS, 14 kW, priority | 4.22 | 128.3 | 62.0 | 28.3 | 1.97 |

## What I found

- Without a power limit, the hybrid cuts total shortfall by about 45% compared with FCFS (38.8 against 70.3).
- It protects the worst-off vehicle: the lowest battery of the day averages 61.0% instead of 42.6%, and vehicles under 50% drop from 0.96 to 0.16 per day.
- It swaps plugs 5 times in the identical-vehicle test, against 237 for pure re-rank, with almost the same results otherwise.
- **The cost:** average waiting rises from 33.4 to 45.8 minutes, because waiting is shifted onto vehicles that can afford it. The *number* of vehicles under 80% does not improve (2.85 against 2.81). The hybrid reduces how badly vehicles miss the target, not how many miss it.
- A 14 kW limit makes everything much worse, because three plugs could draw 21 kW. With priority sharing, the result matches a station with only 2 plugs, since the third vehicle gets nothing.
- Under the limit the hybrid still beats FCFS on shortfall and on the worst-off vehicle, but it leaves more vehicles under 80% (5.55 to 6.04 against 4.22 to 4.74).
- Equal against priority sharing (hybrid): priority gives a slightly lower shortfall and fewer short vehicles, but much longer waiting (79.0 against 55.8 minutes), because the starved vehicle waits the whole time.

I choose the hybrid because it protects the worst case and avoids pointless plug swapping, at the cost of longer waits for vehicles with time to spare.

## What I tried and rejected

A **hopeless vehicle** is one that cannot reach 80% before it leaves, even if charged immediately (negative slack). I tried subtracting points from its score so plugs go to vehicles that can still be saved.

| Penalty | Under 80% | Shortfall | Lowest battery | Under 50% |
|---|---|---|---|---|
| 0 (plain hybrid) | 2.85 | 38.8 | 61.0 | 0.16 |
| 25 | 2.58 | 40.9 | 60.0 | 0.22 |
| 50 | 2.21 | 45.6 | 56.2 | 0.43 |
| 100 | 1.97 | 57.8 | 48.3 | 1.01 |

The penalty lowers the number of vehicles under 80%, but only by abandoning the hopeless ones: shortfall rises, the worst-off vehicle gets worse, and more vehicles end up below 50%. It failed the safety rule I set beforehand (shortfall must not rise, lowest battery must stay near 61, vehicles under 50% must stay near 0.16), so I rejected it.

## Limits and next steps

- Simulated data only; the charging curve is an assumption and a lab measurement with the TC-X is still to do.
- Mainly tested with 8 vehicles and 3 plugs; the power limit is tested at 14 kW.
- The power limit is simple: one fixed value per plug and one station limit. There is no electricity price and no prediction of battery demand.
- Idea to try: guarantee every vehicle a minimum charge (for example 50%) before topping others up to 80%.

## Files

- `battery.py`: charging over time and time to reach a target
- `scoring.py`: priority score, ranking rules, slack
- `power.py`: sharing the station's power between charging vehicles
- `fleet.py`: vehicles, a small test fleet and random fleets
- `controller.py`: the one-minute step and the simulated day
- `experiments.py`: the four rules, metrics and averaged comparisons
- `history.py`: runs one day and records every minute for the dashboard
- `main.py`: prints the comparison tables
- `charts.py`: draws `results.png`
- `dashboard.py`: the Streamlit page

## How to run

Needs Python 3, matplotlib and Streamlit (`python -m pip install matplotlib streamlit`).

```
python main.py
python charts.py
python -m streamlit run dashboard.py
```
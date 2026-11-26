# Notes

## Where the project stands
- Four rules (FCFS, sticky, re-rank, hybrid) compared over 100 random days
- Worst-case metrics added (lowest battery, vans under 50%)
- Tried the hopeless-van penalty and rejected it (see README)
- Station power limit working (equal and priority sharing), with a safety check
- Streamlit dashboard working
- README written and updated

## Assumptions to remember
- Charging speed: 0.5% per minute below 80%, 0.2% above (not measured yet)
- 7 kW per plug, station limit 14 kW, target 80%, hybrid bonus 30
- 8 vans per day, 3 plugs, 100 days, times in minutes after midnight (300 = 05:00)

## Next
- Presentation: screenshots as a backup for the live demo, practice the talk twice
- Measure a real charging curve on the lab TC-X and replace the 0.5 / 0.2 assumptions
- Try a minimum-charge guarantee (for example 50%) before topping up to 80%

## Known issues / ideas
- Priority sharing can leave a vehicle holding a plug with no power (counted as waiting)
- Idea: chart each van's own power draw on the dashboard
- Idea: score weights have not been tuned

## How to restart after a break
1. Open the ev-project folder in VS Code.
2. Run `git status` and `git log --oneline`.
3. Run `python main.py` and compare with the README tables.
4. Run `python -m streamlit run dashboard.py`.
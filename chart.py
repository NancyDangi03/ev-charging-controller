import matplotlib.pyplot as plt
from experiments import RULES, average_results

NUM_CHARGERS = 3

names = list(RULES.keys())
results = [average_results(rule, NUM_CHARGERS) for rule in RULES.values()]

under = [r[0] for r in results]
shortfall = [r[1] for r in results]
wait = [r[2] for r in results]

titles = ["Vans under 80%\n(average per day)",
          "Total shortfall\n(battery points, avg per day)",
          "Average waiting\n(minutes per van)"]
data = [under, shortfall, wait]

fig, axes = plt.subplots(1, 3, figsize=(13, 4.5))
for ax, title, values in zip(axes, titles, data):
    bars = ax.bar(names, values)
    ax.set_title(title)
    ax.tick_params(axis="x", rotation=30)
    ax.bar_label(bars, fmt="%.1f")

fig.suptitle("100 random days, 8 vans, %d chargers" % NUM_CHARGERS)
plt.tight_layout()
plt.savefig("results.png", dpi=120)
plt.show()
from experiments import RULES, average_results

for name, rule in RULES.items():
    short = average_results(rule, 3, runs=100)
    long = average_results(rule, 3, runs=500)
    print(name, "| 100 days:", short[:3], "| 500 days:", long[:3])
import pandas as pd
from experiments import sweep

table = pd.DataFrame(sweep((2, 3, 4), (None, 14), runs=500))
print(table.to_string(index=False))
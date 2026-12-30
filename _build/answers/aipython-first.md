**Yes. And 56,486 rows are no problem.** Copy this into the first cell, and press Shift and Enter.

```
import pandas as pd

tickets = pd.read_csv('tickets.csv')
print(len(tickets), 'tickets')
print(round(tickets['amount'].sum(), 2), 'dollars')
```

**What each line does:**

| Line | In simple words |
|---|---|
| import pandas as pd | Get the tool for tables |
| read_csv | Open the file |
| len | Count the rows |
| sum | Add up the column |

**The second cell** gives you one row for each month, and one column for each route:

```
tickets['month'] = tickets['day'].str[:7]
table = tickets.pivot_table(index='month', columns='route', values='amount', aggfunc='sum')
table.round(0).astype(int)
```

**Before you trust it:** compare the first number with your ticket system. It should be 1,079,060.80 dollars. The file must be in the same folder as the notebook.

**Your files stay safe.** This code only reads. It doesn’t change anything in tickets.csv.

**Nobody has changed your numbers. The exchange rate has moved.**

Your formula asks for the rate of today, each time somebody opens the file:

```
=GOOGLEFINANCE("CURRENCY:EURUSD")
```

| November | Rate | Revenue |
|---|---|---|
| Average of November | 1.10 | 79,000 |
| Today | 1.14 | 80,200 |
| Difference | | **1,200** |

Your two invoices in euros, 30,000 together, are worth more today. But that isn’t revenue for November.

**What to do:** write the average rate of November into one cell, as a number, and let all formulas take it from there. You can ask for the average of a month in the past:

```
=AVERAGE(INDEX(GOOGLEFINANCE("CURRENCY:EURUSD", "price",
  DATE(2026,11,1), DATE(2026,11,30), "DAILY"), 0, 2))
```

Then copy it, and paste only the value.

**Please ask your accountant** which rate you have to take. Sales take the rate of the day, or a fair average. What customers still owe you takes the rate at month end. Many companies take the one from their central bank, and not the one from Google.

**Other functions that change on their own:** TODAY, NOW, RAND, and IMPORTRANGE. In a closed month, none of them should be there.

**Here are four measures.** I don’t call one of them “Sales”, because your column already has that name.

```
Total Sales = SUM ( Sales[Sales] )
Total Cost = SUM ( Sales[Cost] )
Margin = [Total Sales] - [Total Cost]
Margin % = DIVIDE ( [Margin], [Total Sales] )
```

**In simple words:** add up the sales, add up the cost, take one from the other, and divide at the end.

**Please don’t take the average of the column Margin %.** Repairs have a high margin, but they’re small. An average gives each row the same weight.

| 2026 | Margin |
|---|---|
| Average of all rows | 44.0% |
| Margin divided by sales | **31.4%** |

**Why DIVIDE, and not a slash?** If a shop has no sales, DIVIDE shows an empty cell, and not an error.

**Check it for 2026:** Bikes 22.0%, Parts 40.0%, Repairs 70.0%, and all together 31.4%.

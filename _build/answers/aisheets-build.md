**My plan before I build anything:**

1. One row for each project: fee, hours, cost, profit, percent
2. Hours come from the sheet Hours, with a formula
3. Cost: the hours of each person, times what an hour of this person costs
4. Euros become dollars, with the rate in Rates!F5
5. I don’t change your other sheets

**Two questions first:**

- Should the profit include the payments with the company card? I’ve left them out.
- Is the rate for the end of November the right one?

**The formula for the hours:**

```
=SUMIFS(Hours!D:D, Hours!C:C, A5)
```

**The result:**

| Project | Hours | Cost | Profit |
|---|---|---|---|
| Owl Books | 145 | 8,119 | 1,381 |
| Lemon Bank | 262 | 13,696 | 10,304 |
| Nordic Tea | 142 | 7,684 | 7,716 |
| Fig Hotel | 132 | 6,266 | 6,234 |
| Kite Museum | 124 | 6,985 | 10,615 |

**One check doesn’t work out.** The sheet Hours has 845 hours, and my table has only 805. So 40 hours don’t belong to any project. Please look at the names: I see “Owl Book”, and “Owl  Books” with two spaces.

If these 40 hours belong to Owl Books, the project costs 10,039 dollars, and you lose 539.

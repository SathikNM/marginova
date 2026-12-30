**The query loses the last day of the month.** Six invoices from 30 November are missing, with 3,530 dollars.

**Why?** In your table, the date has a time: `2026-11-30 14:57`. But the query stops at `2026-11-30`, and that means the very beginning of the day. Everything after midnight is too late.

| | Invoices | Revenue |
|---|---|---|
| With BETWEEN | 66 | 28,940 |
| With the full last day | 72 | 32,470 |
| Ledger | | 32,470 |

**The safe way:** from the first day of this month, until before the first day of the next one.

```
SELECT COUNT(*) AS invoices, SUM(amount) AS revenue
FROM invoices
WHERE status IN ('open', 'paid')
AND created >= '2026-11-01'
AND created < '2026-12-01';
```

It’s always right, with a time and without one. And you don’t have to know if the month has 28, 30 or 31 days.

**Look at your old reports, too.** If they’re made in the same way, each month has lost its last day. From January to November, that’s 38,790 dollars together.

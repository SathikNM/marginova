```sql
WITH t AS (
  SELECT c.name,
    SUM(CASE WHEN o.day < '2026-09-01' THEN o.amount ELSE 0 END) / 8 AS early,
    SUM(CASE WHEN o.day >= '2026-09-01' THEN o.amount ELSE 0 END) / 4 AS late
  FROM orders AS o
  JOIN customers AS c ON c.customer_id = o.customer_id
  WHERE c.region = 'East'
  GROUP BY c.customer_id, c.name)
SELECT name, ROUND(early) AS early, ROUND(late) AS late,
  ROUND(late - early) AS change
FROM t
ORDER BY change;
```

**How it works**

- The first part makes one row per customer. It adds the orders up to August in one column, and the orders from September in another. Then it divides by 8 and by 4, so you compare months with months.
- The second part takes the difference and sorts it. The biggest drop comes first.

**Two things to check**

1. All the “early” numbers × 8 plus all the “late” numbers × 4 must give East for the year, 121,489.
2. A customer who never ordered is not in this list. Use a LEFT JOIN from customers if you want them too.

**Read it with care:** a new customer shows a rise, because the early months are empty.

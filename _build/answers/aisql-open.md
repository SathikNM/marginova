**The query says 26,340 dollars. The ledger says 18,700. The query is wrong, by 7,640.**

**Why?** 27 invoices have two payments. If you join them, each of these invoices is there twice, and its amount counts twice.

| | Row 1 | Row 2 | What SUM sees |
|---|---|---|---|
| One invoice, 400 dollars | 1st payment, 200 | 2nd payment, 200 | Invoice 800, paid 400 |

**The rule: add up first, then join.** So we make a small table with one row for each invoice, and only then we connect it.

```
WITH paid AS (
  SELECT invoice_id, SUM(amount) AS paid
  FROM payments GROUP BY invoice_id)
SELECT SUM(i.amount - COALESCE(p.paid, 0)) AS still_open
FROM invoices AS i
LEFT JOIN paid AS p ON p.invoice_id = i.invoice_id
WHERE i.status IN ('open', 'paid');
```

`COALESCE` means: if there’s no payment, take 0. Without it, open invoices disappear from the sum.

**Who should you call first?** Three customers owe you almost everything that’s late: Granite Law 1,530, Beacon Studios 1,480 and Osprey Studios 780.

**One thing looks strange:** Bright Logistics has minus 600. Please check if they’ve paid something twice.

**Four tables. The invoices are in the middle.**

| Table | One row for each | Connects with |
|---|---|---|
| customers | customer | customer_id |
| invoices | invoice | customer_id, invoice_id |
| payments | payment | invoice_id |
| ledger | month and account | nothing, only the month |

**Be careful: an invoice can have more than one payment.** If you join the two tables directly, some invoices are there twice.

**What I don’t know, and won’t guess:**

- `status` has four values: open, paid, void, draft. I think that void means cancelled, and that drafts aren’t sent yet. Is that right?
- Is `amount` with or without tax?
- In the ledger, revenue has a minus. That’s normal in accounting, but please confirm it.

**If I’m right about the status,** this is your revenue:

```
SELECT SUM(amount) AS revenue
FROM invoices
WHERE status IN ('open', 'paid');
```

**Check it:** the account 4000 in the ledger should have the same amount, with a minus. If not, we’ve understood something wrong, and we shouldn’t go on.

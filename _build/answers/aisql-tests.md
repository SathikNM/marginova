**Here are your five tests, in one query.** Each one should be 0. I’ve written them so that they only read, and never change anything.

| Test | Result today |
|---|---|
| Revenue against the ledger | 0, ok |
| Open invoices against the ledger | 0, ok |
| Invoices without a customer | 0, ok |
| **Paid more than the invoice** | **1, look** |
| Payments for cancelled invoices | 0, ok |

**The one to look at:** Bright Logistics, invoice 7673. 600 dollars, paid on 27 October, and again on 2 November. So you owe them 600 dollars. The ledger can’t tell you that, because the total is right.

**About the command that your colleague sent you:**

`UPDATE invoices SET status = 'paid';`

Please don’t run it. There’s no WHERE, so it changes all 817 invoices, also the cancelled ones. And there’s no way back without a backup.

**Safe work, in three lines:**

1. Ask IT for a login that can only read.
2. Work with a copy, or with the reporting database.
3. Show me the names of the tables and columns. I don’t need the real customers.

**What I can’t check:** if the ledger itself is right. My tests only say that both fit together.

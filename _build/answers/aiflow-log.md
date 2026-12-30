**No, it isn’t fine. Two mails are missing, and five were saved twice.**

| | |
|---|---|
| Mails in the mailbox | 48 |
| Rows in the log | 51 |
| Missing | **2**: M326 and M327, both from 9 December |
| Twice | **5**: M307, M315, M322, M330, M341 |

**Why the history looks good:** it counts runs, and not mails. “51 succeeded” includes five that nobody needed. And the two that failed are one line in a long list.

**1. Against “twice”:** each e-mail has its own Message ID. Before the flow saves something, it looks for this ID in the log. If it’s there, it stops.

**2. Against “missing”:** add a step that only runs if another step has failed. In Power Automate, it’s called “Run after”. It sends Eva a message, with a link to the mail.

**3. Once a day:** compare the mailbox with the log. If the two numbers aren’t the same, send a message. That finds everything that the first two miss.

**Do this today:** open M326 and M327 by hand. If they’re invoices, somebody’s waiting for money. And look at the five that are there twice, before they’re paid twice.

**What I can’t see:** why they failed. Open the two runs in the history. The step with the red sign has the message.

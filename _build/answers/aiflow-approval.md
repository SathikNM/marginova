**Five of your ten tests are wrong. The flow does what you wrote, and not what you meant.**

| Test | Version 1 | It should be | Why |
|---|---|---|---|
| Exactly 1,000 | Finance | Lead | “From 1,000” isn’t “above 1,000” |
| No amount | Lead | Back | Empty counts as 0 |
| −300 | Lead | Back | Smaller than 1,000, so it’s fine? No |
| Tom asks Tom | Lead | Finance | Nobody checked who’s asking |
| 1.200,00 | CEO | Back | It’s a text, and not a number |

**The rules in the right order.** The flow stops at the first one that fits:

1. Amount is empty, a text, or not above 0: back to the person
2. Above 5,000: the CEO
3. Above 1,000, or somebody asks themselves: finance
4. Everything else: the team lead

**A description for Copilot in Power Automate:**

> When a new response is submitted in the form “Purchase request”, get the details. If the amount is empty or not above 0, send an email back. If the amount is above 5,000, start an approval for the CEO. If it’s above 1,000, or the requester is the team lead, start an approval for finance. Otherwise, start an approval for the team lead. Add a row to the Excel table “Requests” with the result.

**Two things that your rules don’t say:** what happens if somebody splits 1,800 into 900 and 900? And who approves if the lead is on holiday? A flow waits for at most 30 days, and then it gives up.

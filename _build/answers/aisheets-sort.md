**Give it a list, and let it say “Unclear”.** Your first question was open, so the 24 cells have 23 different names: “Airfare”, “Transportation”, “Train tickets”. You can’t add that up.

**A better prompt for the cell:**

```
=AI("Which category fits this card payment? Answer with one
of these words only: Software, Travel, Food, Office, Equipment,
Marketing, Freelancer. If you aren't sure, answer: Unclear.", A5)
```

**Three rules for the AI function:**

| Rule | Why |
|---|---|
| It only sees the cells that you give it | Your list has to be in the prompt, or in the range |
| The answer is a text | Never let it calculate |
| It doesn’t update on its own | If the text in A5 changes, the old answer stays |

**What I’d check by hand:**

- All cells with “Unclear”: 3 payments, 1,257 dollars
- The five largest payments
- One payment from each category

**What it can’t know:** AMZN could be paper, or a birthday present. And PAYPAL *JTHOMPSON is a person. Ask who paid it.

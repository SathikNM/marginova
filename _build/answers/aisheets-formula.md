**Your total is 0 because the numbers are texts.** The AI function always gives you a text. “1,577” looks like a number, but SUM jumps over it.

**Don’t repair it. Take a formula instead:**

```
=SUMIFS(Expenses!B:B, Expenses!D:D, A5)
```

| | AI function | Formula |
|---|---|---|
| Good for | Words: sort, shorten, translate | Numbers: add, count, compare |
| If the data changes | The old answer stays | It updates at once |
| The same result each time? | Not always | Always |

**Or all categories at once,** with QUERY. That only works in Google Sheets:

```
=QUERY(Expenses!A4:D28,
  "select D, sum(B) where D is not null group by D", 1)
```

**The rule in one line:** ask the AI for the formula, and not for the number.

**Check it:** all categories together should be 12,448 dollars, the same as the card. If you change one payment, the total has to change, too.

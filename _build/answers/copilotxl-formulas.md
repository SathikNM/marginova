**The report is ready, with 28 formulas and no typed numbers.** These are the ones for New York.

| Cell | Formula | Test |
|---|---|---|
| B5 Sales | `=SUMIFS(Clean!$F$5:$F$45,Clean!$C$5:$C$45,$A5)` | Set F5 to 0 in Clean. Only New York changes |
| C5 Cost | The same with column G | Add up New York with a filter |
| D5 Margin | `=B5-C5` | |
| E5 Margin, % | `=D5/B5` | It has to be between 0 and 1 |
| F5 Budget | `=INDEX(Prices!$F$5:$F$8,MATCH(A5,Prices!$E$5:$E$8,0))` | Change the budget for New York |
| G5, H5 | `=B5-F5` and `=IF(G5>=0,"Yes","No")` | |

**Result:** New York and Chicago are on plan. Boston is 601 below, and Online is 1,850 below.

**Watch out:** if next month has more than 41 lines, the range has to grow. A table would do that for you.

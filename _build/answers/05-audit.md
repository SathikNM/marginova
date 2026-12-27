**Don't send it yet.** The model has six errors. Fixing them all moves 12-month EBITDA from a loss of **$1,706,583** to a loss of **$351,454**, an improvement of $1,355,129. Nearly all of that comes from one error: a new engineer's annual salary is charged every month.

I tested each fix on a separate copy and recalculated it. Your file is unchanged.

## Error log, ranked by size

All cells are on the Forecast sheet. Each effect is from fixing that one error alone.

| # | Cells | What is wrong | Correct formula | Effect on 12-month EBITDA |
|---|---|---|---|---:|
| 1 | C25:M25, Engineering payroll | **Annual against monthly.** The full $132,000 annual salary (Drivers B20) is added every month, instead of $11,000. | C25: `=Drivers!$B$19+Drivers!$B$20/12`, copy to M25 | **+1,331,000** |
| 2 | H19:M19, Payment fees | **Wrong driver from June.** The row switches from the 3% fee rate (B15) to the 13% hosting rate (B14). | H19: `=H12*Drivers!$B$15`, copy to M19 | **+185,817** |
| 3 | B30:M30, Operating costs | **Total misses a row.** The sum stops at row 28, so rent (row 29, $11,000 a month) is left out. | B30: `=SUM(B23:B29)`, copy to M30 | **-132,000** |
| 4 | G5, Starter customers, May | **Sign flips.** Churn is added instead of subtracted. May is overstated by 57 customers, and the excess carries into every later month. | G5: `=F5+Drivers!$B$6-F5*Drivers!$B$7` | **-22,629** |
| 5 | E10, Growth revenue, March | **Typed number.** 131,500 replaces the formula, which gives 126,076. The cell ignores any change to price, churn or new customers. | E10: `=E6*Drivers!$C$8` | **-4,556** |
| 6 | B36:M36, Cash check | **Check cannot fail.** All 12 cells are the typed word "OK". | See below | **0** |

**Replacement check.** Put this in B36 and copy to M36:

`=IF(ABS((B34-B33)-(SUM(B9:B11)+B13-SUM(B16:B19)-SUM(B23:B29)))<1,"OK","ERROR")`

Comparing cash movement with row 31 would still always pass, because closing cash is calculated from row 31. This version rebuilds EBITDA from the individual lines. It shows ERROR in your current file because of the missing rent, and OK in all 12 months once everything is fixed. It tests totals only, so it would not catch errors 1, 2, 4 or 5.

## Before and after

| 12 months, US dollars | Before | After | Change |
|---|---:|---:|---:|
| Total revenue | 3,897,564 | 3,862,221 | -35,343 |
| Cost of sales | 1,420,947 | 1,229,475 | -191,472 |
| Gross profit | 2,476,617 | 2,632,746 | +156,129 |
| Operating costs | 4,183,200 | 2,984,200 | -1,199,000 |
| **EBITDA** | **-1,706,583** | **-351,454** | **+1,355,129** |
| Closing cash, November 2027 | -1,294,583 | 60,546 | +1,355,129 |

The single effects add up to +1,357,632, which is $2,503 more than the combined change. Errors 2 and 4 overlap: the extra Starter revenue was also being charged the wrong fee rate.

## What this means for the CFO

- **The cash story changes.** The current file runs out of cash in March 2027. The corrected one stays positive all year, but ends with only $60,546.
- **The business still loses money every month.** The monthly loss peaks at $45,300 in January and narrows to $13,038 by November.
- **Three errors made the result look better than it is.** Missing rent, the churn sign and the typed revenue all flattered EBITDA.

## Confirm before you send

1. **Is $132,000 the annual cost of one engineer starting in January 2027?** I relied on the driver label and the start month in row 25. If it is really a monthly figure for a team, error 1 is not an error.
2. **Was the 131,500 in March a deliberate override,** such as a known one-off deal? If so, show it on its own labelled line.
3. **Does the CFO know that cash here is just opening cash plus EBITDA?** It leaves out tax, capital spending, debt and customer payment timing. With $60,546 at the end, any of these could matter.

I read every formula on both sheets and found no other formula errors. I could not check whether the driver values themselves are right, as that needs your source data.

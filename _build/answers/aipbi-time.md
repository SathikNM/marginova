**December isn’t down by 47.7%. You’re comparing half a month with a full one.**

**The normal measure**

```
Sales LY =
CALCULATE ( [Total Sales], SAMEPERIODLASTYEAR ( 'Date'[Date] ) )
```

It takes all of December 2025. But your data for 2026 stops in the middle of the month.

**The fair one**

```
Sales LY fair =
VAR LastDay = CALCULATE ( MAX ( Sales[Date] ), REMOVEFILTERS () )
VAR Days = FILTER ( VALUES ( 'Date'[Date] ), 'Date'[Date] <= LastDay )
RETURN
    CALCULATE ( [Total Sales], SAMEPERIODLASTYEAR ( Days ) )
```

It looks for the last day with sales, and stops last year on the same day.

| December | 2025 | 2026 | Change |
|---|---|---|---|
| Normal | 207,770 | 108,660 | −47.7% |
| Fair | 105,040 | 108,660 | **+3.4%** |

**You need:** a Date table with all days of 2025 and 2026, marked as a date table.

**Check it:** the year until 15 December should be up by 5.7%.

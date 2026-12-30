**The total is only 2.9% too high. But two files are wrong, and they almost hide each other.**

| File | What happened | Dollars |
|---|---|---|
| 2026-04.csv | The column is called “Net amount”, not “Amount”. So it stayed empty | −419,813.98 |
| 2026-05 (copy).csv | May is in the folder twice | +476,955.10 |
| Together | | +57,141.12 |

There was no error message, because for Power Query, nothing was wrong. It looked for “Amount”, and in April, there wasn’t one.

**1. Take the column by its position, and not by its name:**

```
SameNames = Table.RenameColumns(Headers,
    {{Table.ColumnNames(Headers){2}, "Amount"}})
```

**2. Leave out the copies:**

```
OnlyExports = Table.SelectRows(Source, each [Extension] = ".csv"
    and not Text.Contains([Name], "copy", Comparer.OrdinalIgnoreCase))
```

**Before you do that,** please ask two people. Is “Net amount” really the same as “Amount”, or is the tax missing? And is the copy really the same as the first file?

**Check it:** 96 rows, and 1,972,259.54 dollars. And keep a query that compares each file with its own last line.

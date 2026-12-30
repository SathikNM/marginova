---
name: monthly-sales-report
description: Use this when the monthly sales export is in the sheet Export, and the user wants the report, the checks and three sentences about the month.
---

# Monthly sales report

## Before you start
- The workbook needs the sheets Export, Prices, Report and Checks. If one is missing, stop and ask.
- Never change the sheet Export.

## Steps
1. Copy Export to a new sheet called Clean. In the copy:
   - one name for each shop: New York, Boston, Chicago, Online
   - real dates, and real numbers in the column Sales
   - delete the second line if the same order number is there twice, with the same amount
   - keep lines with a minus, because they are returns
2. Fill in Report with formulas, not numbers. The percent margin is margin divided by sales. Never use an average of percentages.
3. Fill in Checks: lines before and after, sales before and after, and the difference with a reason.
4. Write three sentences: the result, the shop that is furthest from the budget, and one question for that shop.

## Stop and ask if
- one check says No. Say which one, and do not repair it.
- a shop has no budget.
- two lines have the same order number, but different amounts.
- a name could be two shops.

## Never
- write a reason that is not in the file
- delete a line without telling the user which one
- hide a line, a column or a sheet

## At the end, show
| What | Number |
|---|---|
| Lines before and after | |
| Sales before and after | |
| Cells that you changed | |
| Checks with a No | |

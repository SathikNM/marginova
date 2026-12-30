**Your export has 85 rows, and only 67 of them are vouchers.** The others are notes, and one total.

| What makes it difficult | What we do |
|---|---|
| The note is in the row below its voucher | Bring it up, into its own column |
| Two columns for amounts, debit and credit | One column. The voucher type tells us what it is |
| The last row is a total | Leave it out, or everything counts twice |
| No column for the month | Make one from the date |

**Four formulas for row 5. Then copy them down.**

1. Is it a voucher? `=ISNUMBER(A5)`
2. Amount: `=IF(H5,E5+F5,0)`
3. Note: `=IF(AND(H5,A6=""),B6,"")`
4. Month: `=IF(H5,TEXT(A5,"MMM"),"")`

**Be careful:** don’t add up the column Debit Amount. It says 36,15,500, but that’s sales, payments, journals and bank transfers together. It isn’t a number that means anything.

**How to check it:** count the vouchers in Tally for one type. You should find 22 for Sales.

**What is wrong in the Raw sheet, 140 rows**

| Column | Problem | Formula for row 5 |
|---|---|---|
| Branch | Extra spaces, and capital letters mixed | `=PROPER(TRIM(Raw!B5))` |
| Date | Text, not a date | `=DATE(RIGHT(Raw!C5,4),MID(Raw!C5,4,2),LEFT(Raw!C5,2))` |
| Amount | Text with $, commas and spaces | `=VALUE(SUBSTITUTE(SUBSTITUTE(TRIM(Raw!F5),"$",""),",",""))` |

**I am sure about the dates.** They are day, month, year. The first number goes up to 28, and the second never goes above 6.

**One thing a formula does not see**

After cleaning, there are five branch names, not four. “Harbro” is in two rows, R3038 and R3065, together 1,456 dollars. I think it is Harbor, but please check. If you agree, use this for the branch:

`=SUBSTITUTE(PROPER(TRIM(Raw!B5)),"Harbro","Harbor")`

**Check after you paste:** 140 rows, and a total of 75,659 dollars.

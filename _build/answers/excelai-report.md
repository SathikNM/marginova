**One formula for the whole table.** Put it in B5, copy it to G5, and then down to row 8.

`=SUMIFS(Clean!$F$5:$F$144,Clean!$B$5:$B$144,$A5,Clean!$C$5:$C$144,">="&B$4,Clean!$C$5:$C$144,"<="&EOMONTH(B$4,0))`

For the totals: `=SUM(B5:G5)` in H5, and `=SUM(B5:B8)` in B9.

**What I see in the numbers**

- March is the best month with 21,932, and Airport made 8,722 of it.
- Harbor went from 163 in January to 8,662 in May, and fell to 1,289 in June.
- North made 8,019 in June, which is 64% of all revenue in that month.

**What I can’t see**

Why Harbor fell in June. The list has no reason, and one or two long rentals change a month a lot. Look at the biggest rentals before you write a comment.

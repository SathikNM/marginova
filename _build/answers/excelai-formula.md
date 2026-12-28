**The formula for B9**

`=SUMIFS(Clean!F5:F144,Clean!B5:B144,B4,Clean!C5:C144,">="&B5,Clean!C5:C144,"<="&B6,Clean!E5:E144,">="&B7)`

It adds up column F when all four are true: the branch is B4, the date is from B5 to B6, and the days are B7 or more.

**The formula for B10, the number of rentals**

`=COUNTIFS(Clean!B5:B144,B4,Clean!C5:C144,">="&B5,Clean!C5:C144,"<="&B6,Clean!E5:E144,">="&B7)`

**How to test it**

1. Filter the Clean sheet: Airport, March, 3 days or more. I count 9 rentals and 8,498 dollars. Your formula should show the same.
2. Set B7 to 1. Both numbers must go up or stay the same.
3. Type a branch that does not exist. Both must show 0.

**Watch out:** the amounts are before the discount. If you need what customers paid, use the discount column too.

**What it does, in plain words**

It looks at the days in E5 and gives a discount.

- 30 days or more: 25%
- 14 to 29 days: 15%
- 8 to 13 days: 10%
- 3 to 7 days: 5%
- 1 or 2 days: nothing

**It does not match your price list**

The price list in K4:L9 gives 10% **from day 7**. The formula says `E5>7`, so it starts on day 8. A rental of exactly 7 days gets 5%, and it should get 10%. That is 25 rentals in your list.

**A shorter formula that reads the price list**

`=VLOOKUP(E5,$K$5:$L$9,2,TRUE)`

If a discount changes, you change the list and not the formula. The TRUE at the end needs a list that is sorted from small to large. Yours is.

**Before you replace it:** put the new formula in the next column, and compare. Only rentals of 7 days should be different.

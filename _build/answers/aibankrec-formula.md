**Books, cell E5**

`=COUNTIFS(Bank!$C$5:$C$43,D5,Bank!$A$5:$A$43,">="&A5-5,Bank!$A$5:$A$43,"<="&A5+5)`

**Bank, cell D5**

`=COUNTIFS(Books!$D$5:$D$43,C5,Books!$A$5:$A$43,">="&A5-5,Books!$A$5:$A$43,"<="&A5+5)`

It counts the lines on the other side with the same amount, and a date from five days before to five days after.

**Why five days?** Weekends, and customers who pay on a Friday evening. With one day, you’d lose more than a quarter of the pairs here.

**It says 1, and it’s wrong:** two customers each owe you 480 dollars. Only one pays. Both invoices then show a 1, because both see the same payment.

**So check this, too:** count the zeros in both sheets. And for five lines with a 1, compare the names.

If you have more than 39 lines, change the 43 to your last row.

**Before you publish: five tests, one role, and one text for Copilot.**

**1. The tests.** Four are fine. One isn’t: the margin shows 44.0%, and Excel says 31.4%. The card on page two probably still has the average of the column in it. Change it to the measure `Margin %`.

**2. Who can see what?** Each shop manager should only see their own shop. Add a column Email to Shops, and make a role with this filter:

```
Shops[Email] = USERPRINCIPALNAME ()
```

Then test it with “View as”, before anybody else does.

**3. A text for Copilot,** under “Prep data for AI”:

> Sales means Total Sales. Never take the average of a margin, use the measure Margin %. When you compare with last year, use Sales LY fair, because this month isn’t finished. Budget is only there by month.

**4. The message to the team**

> Hi all, the new shop report is online. It shows sales, margin and budget, until 15 December. Start with the title: it says what’s important. If a number looks strange to you, please write to me, and don’t export it to Excel in secret. Thank you!

**I can’t test this for you.** I haven’t seen your Power BI, only the numbers in the sheet Tests.

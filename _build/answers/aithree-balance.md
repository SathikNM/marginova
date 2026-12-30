**Three lines come from days. The bank stays empty until the cash flow is ready.**

| Cell | Formula | Sales or cost? |
|---|---|---|
| D6 Customers | `='P&L'!D5*Assumptions!D12/365` | Sales. Customers owe you the price |
| D7 Stock | `='P&L'!D6*Assumptions!D13/365` | Cost. You paid the cost, not the price |
| D10 Suppliers | `='P&L'!D6*Assumptions!D14/365` | Cost. That’s on their bill |
| D8 Machines | `=C8+Assumptions!D15-'P&L'!D10` | |
| D11 Loan | `=C11-Assumptions!D16+Assumptions!D17` | |
| D13 Profits | `=C13+'P&L'!D14` | |

**For your owner:** Every new customer drinks the coffee first, and pays you 45 days later. You pay for the beans before that, so the faster you grow, the more of your own money is on the way.

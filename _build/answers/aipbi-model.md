**You need five tables, in the shape of a star.** One with the sales in the middle, and the others around it.

| Table | One row for each | Connect it with |
|---|---|---|
| Sales | shop, product and date | the middle |
| Shops | shop | ShopID |
| Products | product | ProductID |
| Date | day, without gaps | Date |
| Budget | shop and month | ShopID, and Month to Date |

**One thing stops us: S3 is there twice in Shops.** “Old Town”, and “Old Town (new address)”.

- With a relationship, Power BI makes it “many to many”. Then the same sales show up under both names.
- If you merge the tables, the total goes up by 608,810 dollars. These sales don’t exist.

**What to do:** one row for S3. If you want to see the time before and after the move, give the new address its own ID, S5.

**Missing:** a table for the dates. The budget is there only once a month, so please don’t compare it by day.

**Check it:** all sales in 2026 should be 2,389,400 dollars. If you see 2,998,210, S3 counts twice.

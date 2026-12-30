**The budget is made for people, and not for Power Query.** Twelve months next to each other are easy to read, but you can’t connect them with your sales.

```
let
  Source = Excel.CurrentWorkbook(){[Name = "Budget"]}[Content],
  CleanShop = Table.TransformColumns(Source,
      {{"Shop", each Text.Proper(Text.Trim(_)), type text}}),
  Long = Table.UnpivotOtherColumns(CleanShop,
      {"Shop", "Category"}, "MonthName", "Budget")
in
  Long
```

16 rows and 12 months become **192 rows**.

**Two shops wouldn’t fit:**

| In the sales | In the budget | What’s different |
|---|---|---|
| Harbour | HARBOUR | Capital letters |
| Westgate | “Westgate ” | A space at the end |

Power Query is strict, so both would lose their budget. Trim takes the space away, and Proper writes the capital letters.

**Which join?** A left outer join, with the sales on the left. Then you keep each sale, even without a budget. An inner join would throw them away, and you wouldn’t notice.

**What I see, April to June:** Hillside is 53,743 dollars below its budget. It’s the furniture, 39% too low. I can’t see why.

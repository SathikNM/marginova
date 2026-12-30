**Four things make this file difficult.** I’ve looked at all 25 lines.

| What’s wrong | Which step fixes it |
|---|---|
| Three lines of title at the top | Remove top rows: 3 |
| The shop is only in the first line of its group | Fill down |
| Five lines are totals, not sales | Filter: not “Total” |
| “19,916.68” is a text with a comma | Data type, with the region United States |

**Here’s the query.** In Excel: Data, Get data, Blank query, Advanced Editor.

```
let
  Source = Csv.Document(File.Contents("C:\Fernwood\Months\2026-01.csv"),
           [Delimiter = ",", Encoding = 65001]),
  NoTitle = Table.Skip(Source, 3),
  Headers = Table.PromoteHeaders(NoTitle),
  Empty = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, {"Shop"}),
  FillShop = Table.FillDown(Empty, {"Shop"}),
  NoTotals = Table.SelectRows(FillShop, each [Category] <> "Total"),
  Types = Table.TransformColumnTypes(NoTotals, {{"Amount", type number}}, "en-US")
in
  Types
```

**The step that people forget:** “Empty”. For Power Query, an empty text isn’t the same as nothing. Without this step, Fill down does nothing at all.

**Check it:** you should get 16 rows, and 160,764.19 dollars. If you see 482,292.57, the totals are still in there.

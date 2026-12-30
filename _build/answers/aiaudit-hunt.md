**Clear mistakes**

| Cell | Now | Should be | Sure? |
|---|---|---|---|
| E9 | 6,900, typed | =E7*E8, that’s 6,513 | Yes |
| D11 | Takes C5, 8 sites | D5, 10 sites | Yes |
| B15:F15 | Sum of rows 10 to 13 | Rows 10 to 14. The office is missing | Yes |
| B25 | “OK”, typed | A formula that looks at F23 | Yes |

**Only strange**

| Cell | Why | What I think |
|---|---|---|
| F18 | Divides by 4, and the others take 25% from Inputs | Same result today. If the tax changes, it’s wrong |
| B17, B20, B23 | Typed zeros | Fine. There’s no loan in 2027 |

The sum in row 15 is the same in all five columns. So if you only compare a cell with its neighbours, you don’t see it. Always compare a sum with its rows.

I haven’t changed anything.

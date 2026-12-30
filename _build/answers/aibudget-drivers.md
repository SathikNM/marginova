**The method works for 2026. The year is off by 0.1%, and the worst month by 2.1%.**

| Cell | Formula for January, then copy it down |
|---|---|
| B5 Office lunches | `=History!C17*20*History!B17*11.5` |
| D5 Events | `=History!E17*4200` |
| F5 Off by | `=(B5+D5)/(C5+E5)-1` |

| 2026 | Method | Real |
|---|---|---|
| Office lunches | 1,398,860 | 1,398,690 |
| Events | 407,400 | 409,210 |

I left out the festival, because no driver explains it.

**What this test does not prove:** It knows the real number of clients and events in 2026. For 2027, you have to guess them. So the formula is good, but your budget is only as good as the ten numbers.

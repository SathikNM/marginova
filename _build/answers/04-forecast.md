I've built the forecast. **Cash falls below the 250,000 bank minimum in all three scenarios: April 2027 in Base, March in Downside and June in Upside.** EBITDA stays negative in every month of every scenario.

## Assumptions I made before building

The file does not give these, so please confirm or change them. All of them are on the Drivers sheet.

| Item | What I assumed | Why |
|---|---|---|
| New customers | 53 a month | Average of the last three months (48, 52, 58) |
| Plan mix of new customers | 77% Starter, 22% Growth, 1% Enterprise | New customers have recently brought in about 185 a month each, against 318 for the average customer |
| Churn per month | Starter 4.4%, Growth 3.6%, Enterprise 1.0% | Adds up to November's 3.96%. Churn has been rising, so I did not use an older, lower average |
| Prices | November actual, held flat | No price rise, upgrades or downgrades |
| Services | Revenue 24,000, delivery cost 70% of revenue | Budget level, because November had two extra projects |
| Hosting | 39.93 per customer | November less the 3,200 one-time migration |
| Marketing programmes | 38,000 | From the Cash sheet. November was 42,900 even without the trade show |
| Professional fees | 8,000 | November less the 6,600 audit preparation |
| Open engineer role | 4,500 a month from January | Gap between payroll budget and actual. It looks low for an engineer |
| Everything else | November level, held flat | No pay rises or other new hires |

**Scenario settings, compared with Base** (my judgement)

| | Downside | Upside |
|---|---:|---:|
| New customers | -20% | +10% |
| Churn rates | +25% | -20% |
| Hosting cost per customer | +10% | -5% |

## Results

| US dollars | Base | Downside | Upside |
|---|---:|---:|---:|
| First month below 250,000 | **Apr 2027** | **Mar 2027** | **Jun 2027** |
| Closing cash that month | 241,487 | 237,369 | 238,869 |
| EBITDA, 12 months | (364,893) | (592,642) | (212,450) |
| EBITDA, Nov 2027 | (24,568) | (55,991) | (2,574) |
| Closing cash, Nov 2027 | 47,107 | (180,642) | 199,550 |
| Customers, Nov 2027 | 1,039 | 855 | 1,169 |

In Downside, cash runs out completely in August 2027.

Base EBITDA improves from (64,770) in November to (33,221) in December. About 26,800 of that comes from returning November's unusual items to normal levels, so check those adjustments first.

## What could change the answer

- **Plan mix matters most.** If new customers followed the November average mix (4.5% Enterprise), Base would never fall below the minimum. That mix would mean about 318 of new revenue per customer, well above the recent 185, so I did not use it.
- **The minimum could be reached sooner.** The Cash sheet lists 74,500 of payments that are not in EBITDA: the trade show 9,500, insurance 24,000 and sales tax 41,000. With those alone, all three scenarios fall below the minimum in February. Collections on the 261,000 of open invoices would work the other way, so add both sides when you do working capital.
- **Support cost is flat while customers grow 21% in Base.** If it grew with customers, 12-month EBITDA would be about 54,000 lower. The Base month would still be April.

## Checks

- I recalculated the file in each scenario: no formula errors, and all seven built-in checks pass.
- I rebuilt the forecast separately outside Excel. EBITDA and closing cash matched in all 36 scenario-months.
- The Forecast sheet has no typed numbers.
- Starting monthly revenue is 273,567, against 271,400 on the MRR sheet. The 0.8% gap comes from splitting 859 customers by the November average mix, as you asked.

The scenario switch is cell B5 on Drivers. I also added a Compare sheet that shows all three scenarios at once, with a cash chart.

**Question for you:** how many of the 158 customers won since September are on Enterprise? I assumed 1%, or one or two. At 3%, the Base date moves from April to June.

File: `lumora-driver-forecast.xlsx`

# HarvestIQ Phase 1: Design Document
**Client:** Sri Lakshmi Chilli Traders, Guntur | **Team:** 2 | **Status:** First slice approved
**Sent on:** 28/12/2026 | **Approved on:** 28/12/2026

## 1. Goal
Show, by variety, whether holding dry chilli in cold storage paid after rent, weight loss and interest (December 2025 to November 2026).

## 2. Data flow
Monthly files and Agmarknet downloads (unchanged, outside Git for client files) -> raw -> checks -> clean Parquet tables (documented SQL in DuckDB) -> measures (defined once) -> Streamlit dashboard, findings report, data quality note.

Tools: Python 3.11+, pandas, pandera, DuckDB, Streamlit, Docker, GitHub Actions.

## 3. Tables
| Table | One row per | Built from |
|---|---|---|
| raw_ledger | source row, with file and row number | monthly files (local only) |
| rejected_rows | row set aside, with reason | checks |
| purchases / sales | accepted transaction | raw_ledger and mapping rules |
| farmers / buyers | party code only | party fields; codes generated where blank |
| varieties | raw name and standard name | mapping |
| calendar | date, week, month | period |
| market_prices | date, variety: min, max, modal, arrivals | Agmarknet |
| storage_lots | matched purchase and sale quantity, facility, days held | purchases and sales |
| lot_results | lot with costs, benchmark and result | storage_lots and market_prices |

## 4. Row accounting
Each row is **loaded**, **loaded with a stated correction**, or **set aside with a reason**. Source = set aside + loaded (with or without correction), checked on every run.

| File | Source | Exact duplicates | Test rows | Expected to load |
|---|---|---|---|---|
| 2025-12 | 379 | 6 | 0 | 373 |
| 2026-01 | 526 | 4 | 3 | 519 |
| 2026-02 | 626 | 3 | 0 | 623 |
| 2026-03 | 575 | 6 | 1 | 568 |
| 2026-04 | 605 | 5 | 1 | 599 |
| 2026-05 | 501 | 3 | 1 | 497 |
| 2026-06 | 347 | 6 | 1 | 340 |
| 2026-07 | 213 | 3 | 1 | 209 |
| 2026-08 | 124 | 3 | 0 | 121 |
| 2026-09 | 86 | 5 | 3 | 78 |
| 2026-10 | 115 | 3 | 0 | 112 |
| 2026-11 | 253 | 6 | 1 | 246 |
| **Total** | **4350** | **53** | **12** | **4285** |

## 5. Checks (every run)
A missing file or column, or counts that do not reconcile, stops the run with a clear message. Row problems are corrected, flagged or set aside by a named rule; an unknown value stops the run until a rule is agreed.

- Dates: four formats converted; must fall in the file's month
- Types: Purchase, PUR, Kharidu = purchase; Sale, SALE, Ammakam = sale
- Quantity and rate above zero
- Units: Bag = 40 kg, Qtl = 100 kg, Kg; stored in quintals
- Rate under 1,000 = per kg, otherwise per quintal
- Amount compared with quantity x rate (more than 1% apart is flagged)
- Duplicates: identical rows. Test rows: marker in party name
- Stock: sales compared with purchases available on that date

## 6. Mappings (proposed)
- Teja, TEJA, S17, Teja (S17) = **Teja**
- 334, S4, Sannam, Sannam 334 = **334**
- 341, 341 Byadgi, Byadgi type, Kaddi = **341**
- Best, A, Super, Fancy = **Best class**, compared with the maximum price
- Medium, Avg, B = **Medium class**, modal price (B is our proposal)
- Tallu, Seconds, C, Discoloured = **Tallu class**, minimum price (C and Discoloured are our proposal)
- With stalk, with = With stalk; Stemless, SL = Stemless (market price + 8%); blank = unknown, no uplift

## 7. Measures
- **Price against market:** rate minus the grade-class price for that day (BRD rule 3); the modal comparison (R12) is shown too
- **Buying value:** quintals x purchase rate
- **Rent:** Rs 180 per 40 kg bag per season, up to 9 months
- **Weight left:** quantity x (1 - 0.01 x days / 30)
- **Interest:** buying value x 0.12 x days / 365
- **Holding result:** sale rate x weight left - rent - interest - buying value
- **Against selling at once:** (sale rate x weight left - rent - interest) - (yard price on purchase day x quantity bought)
- **Gross margin:** sale price less average buying price of the same variety that month
- **Delays:** purchase to payment; sale to receipt
- **Volume:** by variety, week and village

## 8. Public market data
- **Source used:** agmarknet.gov.in, "All Type of Report (All Grades)", Market Wise, Guntur APMC, Dry Chillies, downloaded 28-12-2026
- **Coverage:** 234 trading days from 01-12-2025 to 24-12-2026; min, modal and max in Rs per quintal, arrivals in metric tonnes
- **Missing days:** 45 weekdays have no data; they are listed by the pipeline. The previous trading day is used and counted
- **Limitation:** no variety column, so current values use one price for all varieties. A variety-wise download is still needed
- The file is kept exactly as downloaded. Public data is never edited by hand

## 9. Data findings to resolve
| Finding | Proposed handling |
|---|---|
| Recorded sales (about 102,500 qtl) far exceed purchases (about 66,800 qtl) | Report unmatched sales separately; ask about opening stock or missing purchases |
| 133 rows where amount differs from quantity x rate by about 10%, or is 10 times or one tenth | Use quantity x rate, flag, ask client to confirm |
| No lot codes; only Y, CS-2, Sri Venkateswara CS or blank | Oldest stock of same variety, within the named storage where given |
| 48 rows paid 1 to 3 days before the transaction date | Keep and flag; ask whether advances |
| Payment date blank in 342 rows (278 purchases, 64 sales), plus some unreadable | Leave out of delay measure; report count |
| Party code blank in some rows | Generate a code; never output name or mobile |

## 10. Decision log
| # | Decision or assumption | Source |
|---|---|---|
| 1 | Match by storage name and variety to oldest stock; rows marked Y use oldest stock of the variety | Client; BRD rule 6 |
| 2 | 341: "Byadgi" price where published, else "Other" | Client |
| 3 | Tallu to masala companies: compare with minimum price | Client |
| 4 | Rent flat up to 9 months; longer holds flagged, awaiting instruction | Client |
| 5 | Weight loss and interest by days held | Client |
| 6 | No purchases of a variety in a month: use latest earlier month's average | Assumption |
| 7 | Unsold stock: latest yard price, less costs to date | BRD R18; assumption |
| 8 | No price on a day: previous trading day, counted | Client |
| 9 | Y = stored, facility unknown; blank = sold directly | Client |
| 10 | Stock sheet: rate per quintal, balance in bags; results by facility and total | Assumption; client |
| 11 | A sale naming a storage is matched only to that storage | Assumption |
| 12 | Until variety prices are loaded, all varieties use the all-variety price; results are provisional | Assumption |
| 13 | The price report does not separate varieties. Cost terms are kept exactly as in BRD section 11, rule 5 | Client |

## 11. Outputs, testing and rebuild
- **Dashboard (Streamlit):** paid against market; cold storage results by lot, variety and facility, with total; margin by month
- **Reports:** findings report (six pages at most), data quality note, monthly cold storage stock sheet
- **Tests:** one for each check and each measure, run by GitHub Actions on every pull request
- **Rebuild:** one command, in Docker, from the unchanged client files and public downloads

## 12. Targets
- Dashboard opens in under 5 seconds on an ordinary laptop and works on a 360 px wide phone screen
- One command rebuilds everything; two runs give the same tables
- No farmer name or phone number outside the raw files

## 13. Risks
| Risk | Response |
|---|---|
| Holding result covers only matched stock | Show matched and unmatched quantity beside every result |
| Gaps in variety or grade prices | Fallback rule agreed and counted |
| Personal data leaked | Raw files ignored by Git; codes only; automated test |
| Weight loss counted twice | Confirm whether sale weights are actual weighed weights |

## 14. First slice
Load all twelve files with counts reconciled and join one month of public prices, on the test server.


## 15. Questions for approval
1. Sales far exceed purchases. Was there opening stock on 1 December 2025, or are purchases missing?
2. Where amount differs from quantity x rate, which should we trust?
3. Rule 3 compares by grade and R12 asks for the modal price. May we use Rule 3 and also show the modal comparison?
4. Do you agree with the grade mapping in section 6, especially B, C and Discoloured?
5. Which Guntur market variety names should we compare Teja, 334 and 341 with?

## 16. Cold storage terms and "what it would fetch today"
Business Requirements Document v1.0, section 11, rule 5: "Holding cost: rent Rs 180 per bag per season (up to 9 months), weight loss 1 per cent a month, interest 12 per cent a year on the buying value." These terms are not in the ledger files. Rent beyond 9 months is not decided.

| Line | Calculation |
|---|---|
| Value before costs | unsold quintals x latest yard price |
| Less weight loss | unsold quintals x 1% x (days held / 30) x latest yard price |
| Less rent | Rs 180 x bags (40 kg each) |
| Less interest | buying value x 12% x days held / 365 |
| **Net value today** | value before costs - weight loss - rent - interest |
| Result on holding | net value today - buying value |
| Against selling at once | net value today - (unsold quintals x yard price on purchase day) |

The yard price follows the grade rule, plus 8% for stemless. "Today" is the latest price date, shown on the page. Lots not sold in the ledger at 30-11-2026 are assumed still in storage.

**Current draft:** 62 lots, 956 quintals. About 21,266 quintals of storage sales have no matching purchase, so this list may change.

Values for every lot (provisional): [cold_storage_lots.md](cold_storage_lots.md)

# Present Quantified Recommendations

**SWYNEX Technologies | Data Analyst Internship | Task 4 of the Retail Profitability project (simulated)**

A decision memo and presentation that rank three margin improvements and estimate the impact of each. The recommendations come from the validated Task 3 dashboard and the Task 2 analysis, and a Python script calculates every estimate so each number can be reproduced.

> All data is **synthetic practice data** supplied by SWYNEX. It contains no real customer or student records, passwords or API keys.

## The recommendation in brief

Baseline (observed): net sales 699,180, gross profit 244,662.88, gross margin 35.0%, return rate 8.1% (39 of 483 transactions).

| Rank | Action (scenario estimate) | Key assumption | Extra gross profit | New margin |
|---|---|---|---|---|
| 1 | Cut returns by one third in Accessories and Electronics (the two highest return rates) | Recovered orders sell at the same price and cost | +4,996 | 35.08% |
| 2 | Negotiate 2% lower unit costs for South and West (the two lowest-margin regions) | Prices and volume unchanged | +4,449 | 35.63% |
| 3 | Raise prices 1% on Accessories and Office (the two lowest-margin categories) | Volume and costs unchanged | +3,282 | 35.30% |

The three together add up to +12,727 (5.2% more gross profit). The actions overlap, so the real combined gain would be lower. If volume fell 2% after the price rise, rank 3 would gain only about 978. These are illustrative scenarios with stated assumptions, not forecasts or guarantees.

**Observed versus scenario:** baseline figures and the findings that motivate each action are observed in the data. Every extra-profit and new-margin figure is a scenario estimate.

## Deliverables

| Deliverable | File |
|---|---|
| Decision memo (PDF and source) | `decision-memo.pdf`, `decision-memo.md` |
| Presentation (6 slides, PDF and HTML source) | `presentation.pdf`, `presentation.html` |
| Ranked recommendations with assumptions | `recommendations.csv` |
| Calculation script | `recommendations.py` |
| Document builder | `build_documents.py` |
| Validation cases (expected, observed, evidence) | `validation-log.csv`, `test_output.txt`, `run_validation.py` |
| Original input (supplied practice data, 525 rows) | `retail-sales-raw.csv` |
| Cleaned rows from Task 1 (483 rows) | `retail-sales-clean.csv` |
| Task 2 reference figures used for reconciliation | `kpi_summary.csv` |
| Data dictionary | `data-dictionary.csv` |
| Synthetic test inputs | `synthetic_*.csv` |

The memo follows SWYNEX's outline (decision requested, key findings with numbers, three proposed actions, estimated impact with assumptions, risks and next steps). The presentation follows the suggested six slides (business question and scope, data preparation, validated KPIs, findings, recommendations and quantified scenarios, limitations and next steps).

## Original-to-output workflow

```
retail-sales-raw.csv (525 rows, supplied input, never modified)
   |  Task 1: remove 25 duplicates, quarantine 17 invalid rows
   v
retail-sales-clean.csv (483 rows)  -->  Task 2 analysis  -->  Task 3 dashboard (30 filters reconciled)
   |  recommendations.py: picks the target segments from the data and calculates each scenario
   v
recommendations.csv  -->  decision-memo.md / presentation.html  -->  decision-memo.pdf / presentation.pdf
```

## How each scenario is calculated

Net sales and gross profit follow the SWYNEX KPI definitions (returned rows are excluded). Target segments are chosen from the data, not by hand.

1. **Returns:** take the two categories with the highest return rate. Assume one third of their returned orders are kept instead, at the same price and cost. Extra net sales = one third of their returned quantity x price. Extra gross profit = one third of quantity x (price - cost).
2. **Cost:** take the two regions with the lowest margin. Assume unit costs fall 2% on non-returned sales. Extra gross profit = 2% of their cost of goods. Net sales are unchanged.
3. **Price:** take the two categories with the lowest margin. Assume prices rise 1% with volume unchanged. Extra net sales and extra gross profit both equal 1% of their net sales. A 2% volume-loss sensitivity is also reported.

New margin = (baseline gross profit + extra gross profit) / (baseline net sales + extra net sales). Options are ranked by extra gross profit.

## Validation (6 cases, all passed; see `validation-log.csv`)

| ID | Case | Result |
|---|---|---|
| T01 | Normal input: ranking and impacts equal an independent pandas calculation | PASS |
| T02 | Missing file, zero-byte file and header-only file stop with a clear error | PASS |
| T03 | Constraint violation: 4 invalid rows are ignored and results are unchanged | PASS |
| T04 | Hand-calculated example (below) | PASS |
| T05 | Baseline reconciles to Task 2 and the three gains add to 12,726.64 | PASS |
| T06 | Every impact and margin in the memo and presentation matches `recommendations.csv` | PASS |

**Hand-calculated example (T04).** A seven-row synthetic file has categories Alpha, Beta and Gamma, each in its own region. Baseline: net sales 4,000, cost 2,500, gross profit 1,500 (37.5%). The two lowest-margin categories (Alpha, Beta) have net sales of 3,000, so a 1% price rise adds 30 profit and net sales rise to 4,030, giving 1,530 / 4,030 = 37.97%. The two lowest-margin regions have cost of 2,000, so a 2% cost cut adds 40 and the margin is 1,540 / 4,000 = 38.50%. Returns: the two highest-return categories are Gamma (2 of 3 orders returned) and Alpha (1 of 2). Their returned orders are worth 3,000 in sales and 1,200 in profit, so recovering one third adds 1,000 net sales and 400 profit, giving 1,900 / 5,000 = 38.00%. The ranking is returns (+400), cost (+40), price (+30), and the script produces exactly these values.

## Assumptions

- Returned orders are excluded from net sales and gross profit, and counted in the return rate (Task 2 definition).
- Each scenario changes one lever at a time. Interactions between levers are not modelled.
- Percentages (one third, 2%, 1%) are illustrative planning values chosen for comparison, not targets supported by the data.

## Limitations

- The scenarios are estimates. Real results depend on customer reaction, supplier response and the causes of returns, none of which the data shows.
- Month, region and category groups hold few transactions, so segment differences are directional.
- The three actions overlap, so their combined effect is lower than the simple sum.
- The data has no discounts, tax or operating costs, so margins are gross margins only.

## How to reproduce

```bash
python recommendations.py          # reads retail-sales-clean.csv, writes recommendations.csv (standard library only)
pip install pandas reportlab playwright && playwright install chromium
python build_documents.py          # builds decision-memo.pdf and presentation.pdf
python run_validation.py           # runs the 6 validation cases and writes validation-log.csv
```

## Author

Oluwaferanmi Adebanjo, Data Analyst Intern, SWYNEX Technologies

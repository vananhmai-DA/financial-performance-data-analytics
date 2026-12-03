# DHL Group — Profitability Analysis (2020–2025)

## 1. Business Question

How did DHL Group's operating profitability evolve between 2020 and 2025? Did changes in revenue translate into stronger earnings and profit margins?

## 2. Financial Results

All monetary values are expressed in EUR million.

| Year | Revenue | EBIT | EBITDA | Net Profit | EBIT Margin | EBITDA Margin | Net Profit Margin |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2020 | 66,716.00 | 4,847.00 | 8,677.00 | 3,176.00 | 7.27% | 13.01% | 4.76% |
| 2021 | 81,747.00 | 7,978.00 | 11,746.00 | 5,423.00 | 9.76% | 14.37% | 6.63% |
| 2022 | 94,436.00 | 8,436.00 | 12,613.00 | 5,717.00 | 8.93% | 13.36% | 6.05% |
| 2023 | 81,758.00 | 6,343.00 | 10,822.00 | 3,933.00 | 7.76% | 13.24% | 4.81% |
| 2024 | 84,186.38 | 5,885.77 | 10,605.96 | 3,568.72 | 6.99% | 12.60% | 4.24% |
| 2025 | 82,855.38 | 6,102.77 | 10,969.81 | 3,705.79 | 7.37% | 13.24% | 4.47% |

*Margins are calculated using the selected financial statement values.*

## 3. Key Financial Findings

### Finding 1 — Operating profitability peaked before revenue peaked

DHL Group achieved its highest EBIT margin of 9.76% in 2021, while revenue and absolute EBIT reached their six-year peaks in 2022.

This indicates that higher revenue did not necessarily translate into higher operating profitability.

### Finding 2 — Profitability deteriorated between 2022 and 2024

EBIT declined from EUR 8.44 billion in 2022 to EUR 5.89 billion in 2024.

Over the same period, EBIT margin decreased from 8.93% to 6.99%, representing a decline of 1.94 percentage points.

Net profit margin also fell from 6.05% to 4.24%.

These trends indicate weaker earnings generation relative to revenue.

### Finding 3 — Operating profitability partially recovered in 2025

Despite a 1.58% decline in revenue, EBIT increased from approximately EUR 5.89 billion in 2024 to EUR 6.10 billion in 2025.

EBIT margin improved from 6.99% to 7.37%, while EBITDA margin increased from 12.60% to 13.24%.

This indicates an improvement in operating profitability despite lower revenue.

However, further cost structure analysis is required to determine the underlying drivers.

### Finding 4 — Net profitability remained below its 2021 peak

Net profit margin reached 6.63% in 2021 but declined to 4.47% in 2025.

Although profitability improved slightly in 2025 compared with 2024, the company had not returned to its earlier peak margins.

## 4. Business Implications

The analysis suggests that DHL Group's operating profitability weakened after 2022, followed by a partial recovery in 2025.

The divergence between revenue and EBIT growth highlights the importance of examining operating costs, business mix and efficiency rather than relying exclusively on top-line growth.

The next analysis should investigate purchased goods and services, staff costs, other operating expenses and their relationship with revenue.

## 5. Data Quality and Limitations

## 5. Data Quality and Limitations

### EBIT Margin Reconciliation

Reported EBIT margins were compared with independently calculated margins using the formula:

**EBIT Margin = EBIT / Revenue × 100**

| Year | Calculated Margin | Reported Margin | Difference (pp) | Within Tolerance |
|---|---:|---:|---:|---|
| 2020 | 7.2651% | 7.3000% | +0.0349 | PASS |
| 2021 | 9.7594% | 9.8000% | +0.0406 | PASS |
| 2022 | 8.9330% | 8.9000% | -0.0330 | PASS |
| 2023 | 7.7583% | 7.7583% | 0.0000 | PASS |
| 2024 | 6.9914% | 6.9914% | 0.0000 | PASS |
| 2025 | 7.3656% | 7.3656% | 0.0000 | PASS |

All six annual comparisons were within a tolerance of ±0.05 percentage points.

The differences observed in 2020–2022 are consistent with margins presented to one decimal place. However, this numerical compatibility does not independently confirm the underlying reporting or rounding methodology.

For 2023–2025, the margins matched to four decimal places.

### Outstanding Data Quality Issues

- Seven FY2024 financial observations remain classified as `PENDING_CAUSE_CONFIRMATION`, including two Profit & Loss observations.
- FY2024 Profit Before Tax and Other Operating Income require further source reconciliation.
- Six cross-statement depreciation comparisons remain subject to definition review.
- Three cross-statement comparisons are classified as `NOT_AVAILABLE`.
- Financial analysis uses the selected standardized values without modifying unresolved discrepancies.

### Analytical Limitations

The analysis identifies profitability trends but does not independently establish their operational causes. Further investigation of cost structure, business mix and operating efficiency is required.

## 6. SQL Reference

`sql_database_management_and_analysis/09_analyze_profitability.sql`

## 7. Next Analysis

**Cost Structure Analysis:** Investigate whether changes in operating expenses help explain the deterioration in profitability between 2022 and 2024 and the partial recovery in 2025.
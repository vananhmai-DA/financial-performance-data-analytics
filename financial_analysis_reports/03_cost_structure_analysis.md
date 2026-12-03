# DHL Group — Operating Cost Structure Analysis (2020–2025)

## 1. Business Question

How did DHL Group's operating cost structure evolve between 2020 and 2025, and which financial statement components contributed to the improvement in EBIT in 2025 despite declining revenue?

## 2. Cost Structure Analysis

The analysis focuses on three selected operating cost categories: purchased goods and services, staff costs, and other operating expenses.

Cost ratios are calculated using the absolute values of expenses divided by revenue.

### Annual Cost-to-Revenue Ratios

| Year | Purchased Goods & Services | Staff Costs | Other Operating Expenses | Selected Cost Ratio |
|---|---:|---:|---:|---:|
| 2020 | 50.52% | 33.33% | 6.68% | 90.52% |
| 2021 | 53.70% | 29.21% | 5.99% | 88.90% |
| 2022 | 56.62% | 27.57% | 6.05% | 90.24% |
| 2023 | 50.96% | 33.00% | 6.62% | 90.57% |
| 2024 | 50.80% | 33.62% | 6.60% | 91.02% |
| 2025 | 49.38% | 34.11% | 6.92% | 90.41% |

**Note:** The selected cost ratio represents only the three cost categories above and is not a complete operating expense ratio.

## 3. Key Financial Findings

### Finding 1 — Purchased Services Cost Efficiency Improved in 2025

Purchased goods and services decreased from EUR 42,766.14 million in 2024 to EUR 40,910.27 million in 2025.

The corresponding cost-to-revenue ratio declined from 50.80% to 49.38%, an improvement of approximately 1.42 percentage points.

This was the largest favorable cost movement in the 2024–2025 EBIT bridge.

### Finding 2 — Staff Costs Increased Relative to Revenue

Staff costs decreased slightly from EUR 28,304.63 million in 2024 to EUR 28,260.69 million in 2025.

However, the staff-cost-to-revenue ratio increased from 33.62% to 34.11%.

This indicates that staff costs declined more slowly than revenue, creating relative cost pressure despite the small absolute cost reduction.

### Finding 3 — Other Operating Expenses Increased

Other operating expenses increased from EUR 5,555.76 million in 2024 to EUR 5,736.63 million in 2025.

Their share of revenue increased from 6.60% to 6.92%, partially offsetting improvements in purchased services costs.

### Finding 4 — Selected Cost Efficiency Improved

The combined selected cost ratio decreased from 91.02% in 2024 to 90.41% in 2025.

This represents an improvement of approximately 0.61 percentage points.

However, the full explanation of EBIT movements requires consideration of the remaining Profit & Loss components.

## 4. EBIT Bridge Analysis — FY2024 to FY2025

### EBIT Development

| Metric | EUR million |
|---|---:|
| FY2024 EBIT | 5,885.77 |
| FY2025 EBIT | 6,102.77 |
| EBIT Change | +217.00 |
| EBIT Growth | Approximately +3.69% |

### Contribution of Financial Statement Components

| P&L Component | Change (EUR million) | EBIT Impact |
|---|---:|---|
| Revenue | -1,331.00 | Unfavorable |
| Purchased goods and services | +1,855.87 | Favorable |
| Staff costs | +43.94 | Favorable |
| Other operating expenses | -180.86 | Unfavorable |
| Depreciation, amortization and impairment | -146.85 | Unfavorable |
| Inventory changes and capitalized work | -61.10 | Unfavorable |
| Other operating income | +9.01 | Favorable |
| Equity-method income | +28.00 | Favorable |
| **Total EBIT Change** | **+217.00** | **Favorable** |

*Component changes are displayed to two decimal places. The reported total is based on unrounded database values.*

### EBIT Bridge Interpretation

The decline in purchased goods and services was the largest favorable contribution to EBIT, more than offsetting the negative revenue movement on its own.

However, higher other operating expenses and depreciation-related charges reduced the overall benefit.

As a result, EBIT increased by approximately EUR 217 million despite a 1.58% decline in revenue.

The bridge identifies accounting contributions to the EBIT movement. It does not independently establish the operational causes of those movements.

## 5. SQL Reconciliation and Data Quality

### EBIT Bridge Reconciliation

The FY2024–FY2025 EBIT movement was independently reconstructed using the selected Profit & Loss components.

| Validation Metric | EUR million |
|---|---:|
| Reconstructed EBIT Change | +216.9960 |
| Reported EBIT Change | +216.9960 |
| Reconciliation Difference | 0.0000 |
| Validation Result | PASS |

The reconciliation confirms numerical consistency at the displayed precision of four decimal places.

### Outstanding Audit Issues

- FY2024 Other Operating Income remains classified as `PENDING_CAUSE_CONFIRMATION`.
- The FY2024 financial dataset contains additional unresolved reconciliation observations.
- Some FY2024 financial statement values are classified as `PRELIMINARY`.
- Numerical reconciliation does not independently confirm source equivalence or accounting explanations.
- Values are preserved as provided in the standardized datasets without automatic adjustments.

### Analytical Limitations

The results demonstrate changes in reported financial statement components but do not establish whether purchased services cost reductions resulted from pricing changes, volume changes, contract renegotiations, operational efficiency, or business mix.

Further analysis of segment-level financial information and management commentary would be required to investigate these potential drivers.

## 6. Business Implications

DHL Group's 2025 EBIT improvement was driven primarily by favorable changes in purchased goods and services costs, despite lower revenue.

Nevertheless, rising staff cost intensity and higher other operating expenses indicate that cost pressures remained in other areas.

The findings demonstrate why revenue trends alone are insufficient to evaluate operating performance.

A complete assessment should integrate profitability, cash flow generation, working capital movements, and capital efficiency.

## 7. SQL Reference

`sql_database_management_and_analysis/10_analyze_operating_cost_structure.sql`

## 8. Next Analysis

**Cash Flow Analysis (2020–2025)**

Evaluate operating cash flow, free cash flow, capital expenditure, and the relationship between earnings and cash generation.
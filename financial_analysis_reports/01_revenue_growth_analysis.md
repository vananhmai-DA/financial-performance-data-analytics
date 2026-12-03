# DHL Group — Revenue Growth Analysis (2020–2025)

## Business Question

How did DHL Group's revenue evolve between 2020 and 2025, and what does the growth pattern suggest about its financial performance?

## Key Findings

| Year | Revenue (EUR million) | YoY Growth |
|---|---:|---:|
| 2020 | 66,716.00 | N/A |
| 2021 | 81,747.00 | +22.53% |
| 2022 | 94,436.00 | +15.52% |
| 2023 | 81,758.00 | -13.42% |
| 2024 | 84,186.38 | +2.97% |
| 2025 | 82,855.38 | -1.58% |

**Revenue CAGR (2020–2025): 4.43%**

## Financial Insights

**1. Strong revenue expansion in 2021–2022**

Revenue increased by 22.53% in 2021 and 15.52% in 2022, reaching a six-year peak of EUR 94.44 billion.

**2. Significant revenue contraction in 2023**

Revenue declined by 13.42% in 2023, reversing part of the growth achieved during the preceding two years.

**3. Uneven revenue recovery in 2024–2025**

Revenue increased by 2.97% in 2024 but declined by 1.58% in 2025. The results do not indicate a sustained revenue recovery.

**4. Positive long-term growth despite volatility**

Revenue recorded a five-year CAGR of 4.43%, indicating positive growth between the beginning and end of the analysis period despite considerable annual fluctuations.

## Business Implications

The revenue pattern suggests that DHL Group experienced a period of rapid expansion followed by a contraction and subsequent fluctuations.

Revenue growth alone is insufficient to determine whether operating performance improved. Further analysis should examine EBIT growth, operating margins, cost structure and cash flow generation.

## Data Quality and Limitations

- Source: DHL Group standardized financial datasets, FY2020–FY2025.
- Calculation: PostgreSQL, using `LAG()` and CTEs.
- Annual revenue values are based on the selected standardized source records.
- The underlying financial dataset contains unresolved audit observations that must be evaluated separately.
- The analysis identifies financial trends but does not establish their operational causes.

## SQL Reference

`sql_database_management_and_analysis/08_analyze_revenue_growth.sql`
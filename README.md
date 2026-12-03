# Financial Performance & Data Analytics

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Tech Stack](#2-tech-stack)
3. [Project Workflow](#3-project-workflow)
4. [Python ETL & Data Validation](#4-python-etl--data-validation)
5. [SQL Financial Analysis & KPI Framework](#5-sql-financial-analysis--kpi-framework)
6. [Power BI Dashboard & Financial Insights](#6-power-bi-dashboard--financial-insights)
7. [Repository Structure](#7-repository-structure)
8. [Key Skills Demonstrated](#8-key-skills-demonstrated)

## 1. Project Overview

This project demonstrates an end-to-end financial and data analytics workflow using six years of publicly reported financial data (2020–2025) from a multinational logistics group.

It combines financial analysis, data engineering, and business intelligence to transform financial statements into structured datasets, generate analytical insights, and develop interactive dashboards.

**Key Objectives**
- Evaluate financial performance, profitability, and cash flow.
- Assess liquidity, capital efficiency, and financial risk.
- Build a data pipeline using Python and PostgreSQL.
- Apply SQL and Power BI to generate data-driven financial insights.

**Analysis Scope:** 2020–2025 | Profit & Loss · Balance Sheet · Cash Flow

**Data Sources:** Financial data was collected from publicly available DHL Group annual reports and statistical publications (2020–2025). Original source documents and standalone datasets are not included in this repository. The Power BI file contains imported data used for dashboard visualization and analysis.

## 2. Tech Stack

| Category | Technology | Purpose |
| :--- | :--- | :--- |
| Data Processing | Python, Pandas | Data Extraction, Transformation & Validation |
| Database | PostgreSQL | Data Storage & Management |
| Data Analysis | SQL | Financial Analysis |
| Visualization | Power BI, DAX | Interactive Dashboards |

## 3. Project Workflow

The following workflow illustrates the end-to-end process, from financial data preparation to business insights.

```mermaid
flowchart TD
    A["Financial Data Sources"] --> B["Python ETL & Validation"]
    B --> C["PostgreSQL Database"]
    C --> D["SQL Financial Analysis"]
    D --> E["Power BI Dashboards"]
    E --> F["Business Insights"]

    style A fill:#E8EEF7,color:#243B53
    style B fill:#E8EEF7,color:#243B53
    style C fill:#E8EEF7,color:#243B53
    style D fill:#E8EEF7,color:#243B53
    style E fill:#E8EEF7,color:#243B53
    style F fill:#DDF3E4,color:#166534
```

## 4. Python ETL & Data Validation

Developed an end-to-end Python ETL pipeline to extract, standardize, reconcile, and validate financial data across three financial statements.

**Data Processing**
- Profit & Loss: 126 records across 21 KPIs.
- Balance Sheet: 263 records across 48 KPIs.
- Cash Flow: 78 records across 13 KPIs.
- Total: 467 standardized financial records across six fiscal years.

**Data Quality & Validation**
- Automated validation checks for completeness, duplicate records, and financial consistency.
- Reconciled financial statement values against source publications.
- Performed cross-statement comparisons to identify inconsistencies and definition differences.
- Generated audit outputs and validation reports to support data traceability.

**Validation Results**
- Profit & Loss: 18/18 reconciliation checks within the defined tolerance.
- Balance Sheet: 24/24 validation checks passed.
- Cash Flow: 18/18 validation checks passed.
- Cross-statement validation: 9 exact matches, 6 comparisons requiring definition review, and 3 unavailable comparisons.

## 5. SQL Financial Analysis & KPI Framework

The SQL layer covers six areas of financial analysis:

- Revenue Growth
- Profitability
- Operating Cost Structure & EBIT Bridge
- Cash Flow Performance & Free Cash Flow
- Working Capital & Liquidity
- Capital Efficiency & Financial Risk

**Consolidated KPI Framework**

Developed a centralized PostgreSQL framework covering 90 financial KPIs across six fiscal years (2020–2025), producing 540 annual KPI records with no duplicate year-KPI combinations.

**Key Capabilities**
- Standardized annual financial KPIs and period-level Revenue CAGR.
- EBIT and Free Cash Flow bridge analysis.
- KPI lineage and source dependency tracking.
- Data quality flags and reconciliation checks.
- Analytical views prepared for Power BI integration.

## 6. Power BI Dashboard & Financial Insights

Developed a six-page interactive Power BI dashboard covering financial performance, profitability, cost efficiency, liquidity, cash flow, and financial health.

The dashboard integrates financial KPIs, year-over-year performance analysis, EBIT and FCF bridges, liquidity indicators, working capital metrics, and capital efficiency measures.

**Key Features**
- Interactive fiscal year filtering.
- Dynamic KPI cards with year-over-year comparisons.
- Financial trend and variance analysis.
- EBIT and FCF waterfall bridges.
- Integrated financial performance and risk monitoring.

### Page 1 — Executive Overview

![Executive Overview](Dashboard/Dashboard_Previews/01_Executive_Overview.png)

**Business Question:** Has DHL Group improved profitability while maintaining strong cash generation and financial stability?

**Key Findings**

**1. Profitability Recovery**

EBIT Margin increased to 7.37% (+0.37 percentage points) in FY2025, despite revenue declining by 1.58% to EUR 82.86bn. However, profitability remained below the FY2021 peak of 9.76%.

**2. Improved Cost Efficiency**

Core Cost Ratio decreased to 90.41% (−0.61 percentage points). Purchased goods and services remained the largest selected operating cost category, accounting for 49.38% of revenue.

**3. Weaker Free Cash Flow**

Operating Cash Flow increased to EUR 9.12bn, while Free Cash Flow declined to EUR 2.29bn. This indicates that higher operating cash generation did not translate into stronger Free Cash Flow.

**4. Increased Financial Leverage**

Net Debt / EBITDA rose to 1.96x, while Equity Ratio declined to 31.86%, indicating a less conservative capital structure.

**Overall Assessment**

DHL Group improved operating profitability and cost efficiency in FY2025. However, declining Free Cash Flow and increasing financial leverage highlight potential pressure on cash generation and financial resilience.

---


### Page 2 — Profitability Analysis

![Profitability Analysis](Dashboard/Dashboard_Previews/02_Profitability_Analysis.png)

**Business Question:** Has DHL Group restored its profitability, and what drove its earnings performance in FY2025?

**Key Findings**

**1. Operating Profitability Recovered, but Remained Below Historical Peak**

EBIT Margin increased to 7.37% (+0.37 percentage points), while EBITDA Margin rose to 13.24% (+0.64 percentage points) in FY2025. However, EBIT Margin remained below its FY2021 peak of 9.76%, indicating an incomplete profitability recovery.

**2. EBIT Growth Was Primarily Supported by Cost-Related Contributions**

EBIT increased by EUR 217m (+3.69%) to EUR 6.10bn, despite a negative EUR 1.33bn revenue impact. The largest positive contribution came from Purchased Goods & Services (+EUR 1.86bn), indicating that cost-related improvements offset revenue headwinds.

**3. Net Profit Recovery Remained Limited**

Net Profit increased by 3.84% to EUR 3.71bn, while Net Profit Margin improved to 4.47% (+0.23 percentage points). Nevertheless, Net Profit remained substantially below its FY2022 level of EUR 5.72bn, indicating that bottom-line profitability had not fully recovered.

**Overall Assessment**

DHL Group achieved a moderate recovery in operating profitability in FY2025, primarily supported by positive cost-related contributions rather than revenue growth. However, operating profitability remained below historical peaks, and Net Profit had yet to return to previous levels.


---


### Page 3 — Cost Efficiency

![Cost Efficiency](Dashboard/Dashboard_Previews/03_Cost_Efficiency.png)

**Business Question:** How efficiently does DHL Group manage its operating costs relative to revenue, and what drives changes in cost efficiency?

**Key Findings**

**1. Selected Cost Ratio Remained Stable Over the Long Term**

Selected Cost Ratio stood at 90.41% in FY2025, broadly unchanged from 90.52% in FY2020. However, it remained above the FY2021 low of 88.90%, indicating limited long-term improvement in cost efficiency.

**2. Purchased Goods & Services Were the Largest Cost Component**

In FY2025, Purchased Goods & Services accounted for 49.38% of revenue, followed by Staff Costs at 34.11% and Other Operating Expenses at 6.92%. These three categories together represented 90.41% of revenue.

**3. Lower Purchased Goods & Services Ratio Drove the FY2025 Improvement**

Selected Cost Ratio decreased by 0.61 percentage points in FY2025. The reduction in Purchased Goods & Services Ratio (-1.42 pp) more than offset increases in Staff Costs (+0.49 pp) and Other Operating Expenses (+0.32 pp).

**Overall Assessment**

DHL Group's cost efficiency remained broadly stable over FY2020–FY2025, with a moderate improvement in FY2025 primarily driven by lower Purchased Goods & Services costs relative to revenue.


---


### Page 4 — Balance Sheet Analysis

![Balance Sheet Analysis](Dashboard/Dashboard_Previews/04_Balance_Sheet_Analysis.png)

**Business Question:** How effectively does DHL Group manage its short-term liquidity and working capital while maintaining financial resilience?

**Key Findings**

**1. Short-Term Liquidity Weakened**

Current Ratio declined from 1.05x in FY2020 to 0.98x in FY2025, falling below the 1.0x reference threshold in FY2023. Cash Ratio also decreased from 0.26x to 0.16x, indicating weaker immediate liquidity.

**2. Working Capital Position Deteriorated**

Net Working Capital shifted from positive EUR 872 million in FY2020 to negative EUR 464 million in FY2025. Meanwhile, Trade Working Capital more than doubled, increasing from EUR 2.12 billion to EUR 4.43 billion.

**3. Lower Trade Payables Drove the FY2025 Increase in Trade Working Capital**

Trade Working Capital increased by EUR 717 million in FY2025. The main driver was a EUR 745 million reduction in Trade Payables, while Receivables increased by EUR 107 million and Inventories decreased by EUR 136 million.

**4. Working Capital Cash Absorption Increased**

Working Capital Cash Absorption rose from EUR 205 million in FY2024 to EUR 368 million in FY2025, indicating renewed cash pressure from working capital requirements.

**Overall Assessment**

Despite a stronger Equity Ratio than in FY2020 (31.86% vs. 25.50%), DHL Group faced weaker short-term liquidity and increasing working capital requirements. Net Debt / EBITDA also rose to 1.96x in FY2025. Overall, working capital management and liquidity remain important areas to monitor.

---



### Page 5 — Cash Flow Analysis

![Cash Flow Analysis](Dashboard/Dashboard_Previews/05_Cash_Flow_Analysis.png)

**Business Question:** Why did DHL Group's Free Cash Flow decline in FY2025 despite stronger operating cash flow?

**Key Findings**

**1. Operating Cash Flow Improved, but Reported FCF Declined**

Operating Cash Flow After Working Capital increased by 4.55% to EUR 9.12 billion in FY2025, while Reported Free Cash Flow decreased by 22.04% to EUR 2.29 billion.

**2. M&A Was the Largest Negative Contributor in the FY2025 FCF Bridge**

The FCF bridge identifies a negative EUR 895 million contribution from Net M&A, partly offset by stronger operating cash flow (+EUR 397 million) and lower Net CapEx outflows (+EUR 68 million). The M&A figure remains subject to source verification.

**3. Free Cash Flow Conversion Weakened**

FCF / EBIT declined from 50.02% in FY2024 to 37.60% in FY2025, indicating weaker conversion of operating earnings into free cash flow.

**Overall Assessment**

Despite stronger operating cash generation, DHL Group reported lower Free Cash Flow in FY2025. The divergence highlights the importance of monitoring cash deployment and cash conversion efficiency.

---


### Page 6 — Financial Health

![Financial Health](Dashboard/Dashboard_Previews/06_Financial_Health.png)

**Business Question:** Is DHL Group maintaining a sustainable capital structure while managing rising financial leverage?

**Key Findings**

**1. Financial Leverage Increased**

Net Debt / EBITDA rose from 1.10x in FY2021 to 1.96x in FY2025, while Net Gearing increased to 48.75%, indicating higher financial leverage.

**2. Capital Efficiency Weakened**

ROA declined from 9.12% to 5.26%, while Asset Turnover fell from 1.38x to 1.18x. DuPont analysis identifies lower Net Profit Margin as the largest contributor to the decline in ROE.

**3. Equity Position Weakened in FY2025**

After improving to 34.65% in FY2024, the Equity Ratio declined to 31.86% in FY2025, indicating a weaker equity buffer.

**Overall Assessment**

Rising leverage, declining capital efficiency, and a lower Equity Ratio indicate increasing pressure on DHL Group's financial resilience.

**Data Quality Note:** FY2024 ROA, ROE, and Asset Turnover have preliminary verification status; FY2025 verification status is not recorded.

---

### Overall Conclusion

DHL Group showed a moderate improvement in profitability and cost efficiency in FY2025. However, revenue declined, and profitability remained below historical peaks.

Despite stronger operating cash flow, Free Cash Flow decreased. At the same time, weaker liquidity, higher working capital requirements, and increasing financial leverage indicate greater financial pressure.

**Overall, DHL Group maintained its operating performance, but improving cash generation and financial stability remain important challenges.**


## 7. Repository Structure

The repository is organized into the following main components:

```text
financial-performance-data-analytics/
│
├── Dashboard/
│   ├── Dashboard_Previews/
│   │   ├── 01_Executive_Overview.png
│   │   ├── 02_Profitability_Analysis.png
│   │   ├── 03_Cost_Efficiency.png
│   │   ├── 04_Balance_Sheet_Analysis.png
│   │   ├── 05_Cash_Flow_Analysis.png
│   │   └── 06_Financial_Health.png
│   │
│   └── financial-performance-data-analytics.pbix
│
├── financial_analysis_reports/
├── python_data_processing/
├── sql_database_management_and_analysis/
├── .gitignore
└── README.md
```

**Folder Description**
- `Dashboard/`: Power BI dashboard file and screenshots.
- `financial_analysis_reports/`: Financial analysis documentation and business insights.
- `python_data_processing/`: Python scripts for data extraction, transformation, reconciliation, and validation.
- `sql_database_management_and_analysis/`: SQL scripts for database management, financial analysis, and KPI framework development.
- `.gitignore`: Excludes sensitive files, local environments, and source datasets.

## 8. Key Skills Demonstrated

Through this project, I demonstrated the ability to:

- **Financial Analysis:** Analyze financial statements, profitability, cash flow, liquidity, and capital efficiency.
- **Data Engineering:** Build Python ETL pipelines for financial data extraction, transformation, and validation.
- **SQL & Database Management:** Design PostgreSQL database structures, develop analytical queries, and build a consolidated KPI framework.
- **Business Intelligence:** Develop interactive Power BI dashboards using DAX and financial performance indicators.
- **Data Quality & Reconciliation:** Implement validation checks, reconcile financial data, and maintain data traceability.
- **Business Insights:** Translate financial data into meaningful insights to support performance monitoring and business decision-making.

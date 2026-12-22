# Final Report - COVID-19 / Disease Trend Analysis
**Abstract.** This project builds a reproducible pipeline that turns public JHU COVID-19 time-series data into a clean star schema, SQL analysis and a Power BI dashboard. After cleaning, totals match the source for all 197 countries (676,568,028 cases; 6,881,787 deaths on 9 Mar 2023) and 18 automated tests pass.

## 1 Problem and objectives
See `01_Problem_Statement_and_KPIs.md`.

## 2 Data and cleaning
Source: JHU CSSE (confirmed, deaths, population lookup). Rules DQ01-DQ11 and counts are in `reports/Data_Quality_Report.md`. Key decision: negative corrections are removed with a reverse running minimum so the final totals stay equal to the source.

## 3 Design
Star schema (`docs/star_schema.png`): fact_covid_daily (country x day) with dim_country and dim_date. SQLite for testing, Oracle scripts for the course; Power BI for the dashboard.

## 4 Implementation
Python (pandas) for cleaning and charts; 9 SQL queries using JOIN, GROUP BY, CASE, SUM/AVG OVER, LAG, RANK; PL/SQL function `fn_cfr_pct` and procedure `prc_outbreak_alert`; DAX measures in `powerbi/PowerBI_Guide.md`.

## 5 Results
Query outputs are in `reports/query_results/`; charts in `reports/charts/`; insights in `docs/Insights_Summary.md`.

## 6 Testing
`reports/test_results.csv`: 18/18 PASS, including all-country source reconciliation, SQL vs Python 7-day averages, and an independent count of corrections from the raw files.

## 7 Limitations
Reported (not true) cases; weekly reporting in 2022-23; no recoveries; Oracle/PL-SQL and Power BI to be run by the student.

## 8 Conclusion
Trend analysis on public disease data needs explicit handling of corrections and reporting gaps; with it, daily, weekly, cumulative and 7-day views are consistent and country comparisons are fair after population adjustment.

## References
JHU CSSE COVID-19 Data Repository (CC BY 4.0); Oracle Database SQL Language Reference; Microsoft Power BI DAX reference.

# COVID-19 / Disease Trend Analysis (Project 15, Healthcare)
**Student:** <Your Name> | **Enrollment No.:** <Your Number> | ABES Engineering College, B.Tech CSE 2nd year

## Problem
Public COVID-19 data is cumulative, with negative corrections, missing reports and delays, so raw daily numbers mislead. This project cleans the JHU CSSE country data (22 Jan 2020 - 9 Mar 2023, 197 countries), loads a star schema in SQL, and produces daily, weekly, cumulative and 7-day-average trends with country comparison.

## Key results (all from the code in this repo)
| Result | Value |
|--------|-------|
| Total confirmed cases / deaths (9 Mar 2023) | 676,568,028 / 6,881,787 |
| Global peak 7-day average | about 3.44 million cases/day on 24 Jan 2022 |
| Deaths per 100 cases by year | 2.27 (2020), 1.74 (2021), 0.33 (2022) |
| Negative corrections fixed | 171 country-days (cases), 199 (deaths) |
| Automated tests | 18 / 18 PASS |

## Folder structure
```
data/raw      source CSVs (downloaded)      data/clean  dim_country, dim_date, fact_covid_daily
src/          01_download_data, 02_clean_data, 03_load_sql, 04_analysis_charts
sql/          schema, views, queries (portable) + oracle/ (DDL, sqlldr, PL/SQL)
tests/        test_pipeline.py              reports/    data_quality_log, kpis.json, charts, query_results, test_results.csv
powerbi/      PowerBI_Guide.md (model, DAX, pages)    docs/  problem+KPIs, dictionary, insights, report, star_schema.png
```
## Run in 5 steps (Python 3.10+)
```
pip install -r requirements.txt
python src/01_download_data.py
python src/02_clean_data.py
python src/03_load_sql.py
python src/04_analysis_charts.py
python tests/test_pipeline.py
```
Oracle: follow `sql/oracle/` (01 schema, load with `sqlldr/*.ctl`, then `sql/views.sql`, `sql/queries.sql`, `02_plsql_outbreak_alert.sql`). Power BI: `powerbi/PowerBI_Guide.md`.

## Data source
Johns Hopkins University CSSE COVID-19 repository (https://github.com/CSSEGISandData/COVID-19), CC BY 4.0. Updates stopped on 10 Mar 2023.

## Assumptions and limitations
Reported cases only; provinces summed to country; cruise ships/Olympic teams excluded; recoveries not used (not maintained by JHU after 2021); many countries moved to weekly reporting in 2022-23, so use 7-day or weekly views. Oracle scripts and the .pbix must be run/built by the student; the SQL logic was tested on SQLite.

## AI usage
AI assistant (Claude) helped design the schema, write the scripts and documents. I ran every script, checked the outputs against the source totals (tests T07, T09), and can explain each step.

## Demo video
<add link>

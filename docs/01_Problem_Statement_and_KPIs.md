# Problem Statement and KPI Definitions
**Project 15 - COVID-19 / Disease Trend Analysis (Healthcare)**

## Problem statement
Health officials need to see how a disease spreads over time and how countries compare, but public data comes as cumulative totals with negative corrections, missing reports and reporting delays, so raw daily numbers are misleading. This project cleans the Johns Hopkins (JHU CSSE) COVID-19 country data (22 Jan 2020 - 9 Mar 2023, 197 countries), stores it in a star schema, and builds daily, weekly, cumulative and 7-day-average trends with a country comparison dashboard.

## Objectives (measurable)
1. Clean the data and log every fix (corrections, gaps, non-country rows) with row counts.
2. Produce correct daily, weekly and cumulative counts that match the source totals for all 197 countries.
3. Answer 6 business questions with SQL (JOIN, GROUP BY, CASE, window functions SUM/AVG OVER, LAG, RANK).
4. Build a Power BI dashboard with a 7-day average line, a map, country comparison, 3+ slicers and drill-down.

## Business questions
| # | Question | Answered by |
|---|----------|-------------|
| 1 | Which countries were hit hardest (total, per million, fatality rate)? | Q1 |
| 2 | How did daily, weekly and cumulative cases evolve and when were the peaks? | Q2, Q4, Q7 |
| 3 | How do countries compare after adjusting for population? | Q5 |
| 4 | Where is growth accelerating or falling week over week? | Q3, Q6, PL/SQL alert |
| 5 | How did deaths per 100 cases change by year? | Q9 |
| 6 | How reliable is the data (corrections, gaps)? | Q8 + data-quality log |

## KPI definitions
| KPI | Definition |
|-----|------------|
| Total confirmed | Cleaned cumulative confirmed cases on the selected date (sum over selected countries) |
| Total deaths | Cleaned cumulative deaths on the selected date |
| New cases (daily) | Today's cleaned cumulative minus yesterday's (never negative) |
| Weekly cases | Sum of daily cases for a complete Monday-Sunday week |
| 7-day average | Mean of the last 7 daily values (blank for the first 6 days) |
| CFR % (deaths per 100 cases) | Total deaths / total confirmed x 100 (blank when deaths > cases, DQ11). Not a true infection fatality rate |
| Cases per million | Total confirmed / population x 1,000,000 |
| Week-over-week growth % | (this week - last week) / last week x 100 |
| Growth status | SURGING >= +50%, RISING >= +10%, DECLINING <= -10%, else STABLE; LOW ACTIVITY if last week < 500 cases |
| Peak 7-day average | Highest 7-day average and its date |
| Data-quality rate | Flagged country-days / all country-days |

## Scope and assumptions
- In scope: confirmed cases and deaths, country level. Out of scope: recoveries (JHU stopped updating them in 2021), vaccination, state-level data.
- Provinces are summed to country level. Cruise ships and Olympic teams are excluded.
- Data ends on 9 Mar 2023 because JHU stopped publishing; "latest" means that date.
- Cases are reported cases, not true infections; testing and reporting differ by country.

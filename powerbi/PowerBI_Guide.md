# Power BI Guide (build the .pbix yourself - Power BI Desktop, Windows)

## 1. Load data
Home > Get data > Text/CSV: load `data/clean/dim_country.csv`, `dim_date.csv`, `fact_covid_daily.csv`. In Power Query set `dim_date[full_date]` to **Date** type, flags to Whole number. Close & Apply.
(Optional: connect to Oracle instead using Get data > Oracle database, and load the same three tables.)

## 2. Model (star schema)
Model view: `dim_country[country_id]` 1-to-many `fact_covid_daily[country_id]`; `dim_date[date_key]` 1-to-many `fact_covid_daily[date_key]`; single direction filters.
Select dim_date > Table tools > **Mark as date table** > `full_date`. Create a hierarchy Year > Quarter > Month (cal_year, cal_quarter, month_name) for drill-down. Sort `month_name` by `cal_month`.
Set `iso3` Data category = Country/Region.

## 3. DAX measures (create in a table named _Measures)
```DAX
New Cases       = SUM ( fact_covid_daily[new_confirmed] )
New Deaths      = SUM ( fact_covid_daily[new_deaths] )
Total Confirmed = CALCULATE ( SUM ( fact_covid_daily[new_confirmed] ),
                    FILTER ( ALL ( dim_date ), dim_date[full_date] <= MAX ( dim_date[full_date] ) ) )
Total Deaths    = CALCULATE ( SUM ( fact_covid_daily[new_deaths] ),
                    FILTER ( ALL ( dim_date ), dim_date[full_date] <= MAX ( dim_date[full_date] ) ) )
CFR %           = DIVIDE ( [Total Deaths], [Total Confirmed] )
Cases 7-Day Avg = AVERAGEX ( DATESINPERIOD ( dim_date[full_date], MAX ( dim_date[full_date] ), -7, DAY ), [New Cases] )
Cases per Million = DIVIDE ( [Total Confirmed], SUM ( dim_country[population] ) ) * 1000000
Cases Last 7 Days = CALCULATE ( [New Cases], DATESINPERIOD ( dim_date[full_date], MAX ( dim_date[full_date] ), -7, DAY ) )
Cases Prev 7 Days = CALCULATE ( [New Cases], DATESINPERIOD ( dim_date[full_date], MAX ( dim_date[full_date] ) - 7, -7, DAY ) )
WoW Growth %    = DIVIDE ( [Cases Last 7 Days] - [Cases Prev 7 Days], [Cases Prev 7 Days] )
Peak 7-Day Avg  = MAXX ( VALUES ( dim_date[full_date] ), [Cases 7-Day Avg] )
Flagged Day %   = DIVIDE ( SUM ( fact_covid_daily[is_zero_report_gap] ), COUNTROWS ( fact_covid_daily ) )
```
Explain each in one line in your report (viva). Check: with no filters and date = 9 Mar 2023, Total Confirmed must be 676,568,028 and Total Deaths 6,881,787.
Note: Total Confirmed adds cleaned daily values, which equals the cleaned cumulative because the first day holds the starting total.

## 4. Pages
| Page | Visuals |
|------|---------|
| 1 Overview | KPI cards: Total Confirmed, Total Deaths, CFR %, Cases per Million, Peak 7-Day Avg; line chart New Cases + Cases 7-Day Avg by date; slicers: Date range, Country, Year |
| 2 Country comparison | Filled map (location = iso3, bubble/colour = Cases per Million); clustered bar top 10 by Total Confirmed (Top N filter); multi-line 7-day average by country (choose countries with the slicer); table with CFR % |
| 3 Trends and waves | Weekly cases (use `week_start` on axis, filter `is_complete_week` = 1); WoW Growth % column chart; year > quarter > month drill-down on the date hierarchy; drill-through to Country page |
| 4 Data quality | Card Flagged Day %; bar of is_correction_confirmed by country; chart from `reports/data_quality_log.csv` (load as extra table) |

Slicers (need 3+): Country, Year, Date range, Month. Formatting: one colour for cases (blue), one for deaths (red), titles on every visual, axis titles, numbers with K/M units, sync slicers across pages.

## 5. Save
`powerbi/COVID19_Trend_Dashboard.pbix`. Take screenshots of all 4 pages into `docs/screenshots/` for the report.

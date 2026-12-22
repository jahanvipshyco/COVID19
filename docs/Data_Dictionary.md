# Data Dictionary
## Raw files (data/raw)
| File | Content |
|------|---------|
| time_series_covid19_confirmed_global.csv | One row per province/country, one column per date, cumulative confirmed |
| time_series_covid19_deaths_global.csv | Same for deaths |
| UID_ISO_FIPS_LookUp_Table.csv | Population and ISO3 code (country-level rows used) |

## dim_country (197 rows)
| Column | Type | Description |
|--------|------|-------------|
| country_id | int PK | Surrogate key (alphabetical) |
| country_name | text unique | JHU country name (e.g. US, Korea, South) |
| iso3 | text | ISO 3-letter code, used for the Power BI map |
| population | int null | Population (Antarctica has none) |
| latitude, longitude | real | Country centre |

## dim_date (1,143 rows)
| Column | Description |
|--------|-------------|
| date_key | YYYYMMDD integer PK |
| full_date | Date (Power BI date table - mark it as the date table) |
| cal_year, cal_quarter, cal_month, month_name, year_month, iso_week | Calendar attributes (year > quarter > month hierarchy for drill-down) |
| week_start, week_key, week_end | Monday and Sunday of the week; week_key = Monday as YYYYMMDD |
| day_name, is_weekend | Day attributes |
| is_complete_week | 1 if all 7 days of the Mon-Sun week are in the data (first and last week are 0) |

## fact_covid_daily (225,171 rows, grain = country x day)
| Column | Description |
|--------|-------------|
| date_key, country_id | Composite PK and foreign keys |
| confirmed_cum_raw, deaths_cum_raw | Cumulative as reported (provinces summed) |
| confirmed_cum, deaths_cum | Cleaned cumulative (non-decreasing) |
| new_confirmed_raw, new_deaths_raw | Daily change of the raw series; negative = correction |
| new_confirmed, new_deaths | Daily change of the cleaned series (>= 0) |
| new_confirmed_ma7, new_deaths_ma7 | 7-day average (null for first 6 days) |
| is_correction_confirmed / _deaths | 1 on a day the reported total went down |
| is_zero_report_gap | 1 if zero cases in an active period (trailing 28-day mean >= 50) |
| is_catchup_spike | 1 if cases >= 3x trailing mean within 3 days after a gap |
| is_deaths_gt_cases | 1 if cumulative deaths > cumulative cases (impossible; CFR blanked) |

-- Views used by the queries and by Power BI (Oracle: runs as is; the SQLite loader rewrites CREATE OR REPLACE)
CREATE OR REPLACE VIEW vw_fact_daily AS
SELECT f.date_key, d.full_date, d.cal_year, d.cal_month, d.year_month, d.week_start, d.week_key, d.is_complete_week,
       c.country_id, c.country_name, c.iso3, c.population,
       f.confirmed_cum, f.deaths_cum, f.new_confirmed, f.new_deaths,
       f.new_confirmed_raw, f.new_deaths_raw, f.new_confirmed_ma7, f.new_deaths_ma7,
       f.is_correction_confirmed, f.is_correction_deaths, f.is_zero_report_gap, f.is_catchup_spike, f.is_deaths_gt_cases
FROM fact_covid_daily f
JOIN dim_date    d ON d.date_key   = f.date_key
JOIN dim_country c ON c.country_id = f.country_id;

-- Complete Monday-Sunday weeks only (partial first/last week are excluded)
CREATE OR REPLACE VIEW vw_country_weekly AS
SELECT country_id, country_name, week_start, week_key,
       SUM(new_confirmed) AS weekly_cases,
       SUM(new_deaths)    AS weekly_deaths,
       MAX(confirmed_cum) AS cum_cases_end_of_week
FROM vw_fact_daily
WHERE is_complete_week = 1
GROUP BY country_id, country_name, week_start, week_key;

-- One row per country: totals on the last date in the data
CREATE OR REPLACE VIEW vw_country_summary AS
SELECT country_id, country_name, iso3, population, full_date AS as_of_date,
       confirmed_cum, deaths_cum,
       CASE WHEN is_deaths_gt_cases = 1 THEN NULL
            ELSE ROUND(100.0 * deaths_cum / NULLIF(confirmed_cum, 0), 2) END AS cfr_pct,
       ROUND(1000000.0 * confirmed_cum / NULLIF(population, 0), 0) AS cases_per_million,
       ROUND(1000000.0 * deaths_cum    / NULLIF(population, 0), 0) AS deaths_per_million
FROM vw_fact_daily
WHERE date_key = (SELECT MAX(date_key) FROM fact_covid_daily);

-- Global daily series (sum of all countries) with a 7-day average
CREATE OR REPLACE VIEW vw_global_daily AS
SELECT date_key, full_date, new_cases, new_deaths, cum_cases, cum_deaths,
       CASE WHEN COUNT(*) OVER (ORDER BY date_key ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) = 7
            THEN AVG(new_cases) OVER (ORDER BY date_key ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) END AS new_cases_ma7
FROM (SELECT date_key, full_date,
             SUM(new_confirmed) AS new_cases, SUM(new_deaths) AS new_deaths,
             SUM(confirmed_cum) AS cum_cases,  SUM(deaths_cum)  AS cum_deaths
      FROM vw_fact_daily
      GROUP BY date_key, full_date) g;

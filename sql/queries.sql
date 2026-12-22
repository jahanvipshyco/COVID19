-- 9 analysis queries. Portable ANSI SQL: runs unchanged on Oracle 12c+ and SQLite 3.25+
-- (table aliases without AS, 100.0*x/NULLIF(y,0) for decimals, date_key / week_key integers instead of date literals).
-- Each block starts with "-- @Qn name" so that src/03_load_sql.py can save each result as a CSV.

-- @Q1_top10_countries
-- Business question 1: Which countries were hit hardest (total, per million, fatality rate)?
SELECT * FROM (
  SELECT RANK() OVER (ORDER BY confirmed_cum DESC) AS rank_no,
         country_name, confirmed_cum AS total_confirmed, deaths_cum AS total_deaths,
         cfr_pct, cases_per_million, deaths_per_million
  FROM vw_country_summary
) t
WHERE rank_no <= 10
ORDER BY rank_no;

-- @Q2_india_daily_cumulative_ma7
-- Business question 2: daily, cumulative and 7-day average cases for one country (change 'India' to compare)
SELECT date_key, full_date,
       new_confirmed AS daily_cases,
       SUM(new_confirmed) OVER (ORDER BY date_key ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS cumulative_cases,
       CASE WHEN COUNT(*) OVER (ORDER BY date_key ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) = 7
            THEN ROUND(AVG(new_confirmed) OVER (ORDER BY date_key ROWS BETWEEN 6 PRECEDING AND CURRENT ROW), 2) END AS ma7_cases
FROM vw_fact_daily
WHERE country_name = 'India'
ORDER BY date_key;

-- @Q3_weekly_growth
-- Business question 4: weekly cases and week-over-week growth (LAG) for five countries
SELECT country_name, week_start, weekly_cases,
       LAG(weekly_cases) OVER (PARTITION BY country_id ORDER BY week_key) AS prev_week_cases,
       ROUND(100.0 * (weekly_cases - LAG(weekly_cases) OVER (PARTITION BY country_id ORDER BY week_key))
             / NULLIF(LAG(weekly_cases) OVER (PARTITION BY country_id ORDER BY week_key), 0), 1) AS wow_growth_pct
FROM vw_country_weekly
WHERE country_name IN ('India', 'US', 'Brazil', 'United Kingdom', 'Germany')
ORDER BY country_name, week_key;

-- @Q4_peak_wave
-- Business question 2: when did each country peak? (highest 7-day average, top 10 countries)
WITH peaks AS (
  SELECT country_name, full_date AS peak_date, new_confirmed_ma7 AS peak_ma7_cases,
         ROW_NUMBER() OVER (PARTITION BY country_id ORDER BY new_confirmed_ma7 DESC, date_key) AS rn
  FROM vw_fact_daily
  WHERE new_confirmed_ma7 IS NOT NULL
)
SELECT * FROM (
  SELECT RANK() OVER (ORDER BY peak_ma7_cases DESC) AS rank_no, country_name, peak_date, ROUND(peak_ma7_cases, 0) AS peak_ma7_cases
  FROM peaks WHERE rn = 1
) t
WHERE rank_no <= 10
ORDER BY rank_no;

-- @Q5_monthly_per_million
-- Business question 3: fair comparison after adjusting for population (new cases per million, by month)
SELECT year_month, country_name,
       SUM(new_confirmed) AS monthly_cases,
       ROUND(1000000.0 * SUM(new_confirmed) / NULLIF(MAX(population), 0), 1) AS cases_per_million
FROM vw_fact_daily
WHERE country_name IN ('India', 'US', 'Brazil', 'United Kingdom', 'Germany')
GROUP BY year_month, country_name
ORDER BY year_month, country_name;

-- @Q6_growth_status_latest_week
-- Business question 4: which countries are rising or falling in the latest complete week? (CASE + LAG)
SELECT * FROM (
  SELECT country_name, week_start, weekly_cases, prev_week_cases, wow_growth_pct,
         CASE WHEN prev_week_cases IS NULL OR prev_week_cases < 500 THEN 'LOW ACTIVITY'
              WHEN wow_growth_pct >= 50  THEN 'SURGING'
              WHEN wow_growth_pct >= 10  THEN 'RISING'
              WHEN wow_growth_pct <= -10 THEN 'DECLINING'
              ELSE 'STABLE' END AS status,
         week_key
  FROM (
    SELECT country_name, week_start, week_key, weekly_cases,
           LAG(weekly_cases) OVER (PARTITION BY country_id ORDER BY week_key) AS prev_week_cases,
           ROUND(100.0 * (weekly_cases - LAG(weekly_cases) OVER (PARTITION BY country_id ORDER BY week_key))
                 / NULLIF(LAG(weekly_cases) OVER (PARTITION BY country_id ORDER BY week_key), 0), 1) AS wow_growth_pct
    FROM vw_country_weekly
  ) w
) s
WHERE week_key = (SELECT MAX(week_key) FROM vw_country_weekly)
ORDER BY weekly_cases DESC;

-- @Q7_global_monthly_cumulative
-- Business question 2: global monthly cases, cumulative total and month-over-month growth
SELECT year_month, monthly_cases, monthly_deaths,
       SUM(monthly_cases) OVER (ORDER BY year_month ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS cumulative_cases,
       ROUND(100.0 * (monthly_cases - LAG(monthly_cases) OVER (ORDER BY year_month))
             / NULLIF(LAG(monthly_cases) OVER (ORDER BY year_month), 0), 1) AS mom_growth_pct
FROM (SELECT year_month, SUM(new_confirmed) AS monthly_cases, SUM(new_deaths) AS monthly_deaths
      FROM vw_fact_daily GROUP BY year_month) m
ORDER BY year_month;

-- @Q8_data_quality_by_country
-- Business question 6: how reliable is the data? Countries with the most corrections and non-reporting days
SELECT * FROM (
  SELECT RANK() OVER (ORDER BY SUM(is_correction_confirmed) DESC) AS rank_no,
         country_name,
         SUM(is_correction_confirmed)  AS correction_days,
         SUM(CASE WHEN new_confirmed_raw < 0 THEN -new_confirmed_raw ELSE 0 END) AS cases_revised_down,
         SUM(is_zero_report_gap)       AS zero_report_days,
         SUM(is_catchup_spike)         AS catchup_spikes
  FROM vw_fact_daily
  GROUP BY country_id, country_name
) t
WHERE rank_no <= 10
ORDER BY rank_no;

-- @Q9_yearly_summary_cfr
-- Business question 5: how did the death burden and case fatality rate change by year?
SELECT cal_year,
       SUM(new_confirmed) AS cases,
       SUM(new_deaths)    AS deaths,
       ROUND(100.0 * SUM(new_deaths) / NULLIF(SUM(new_confirmed), 0), 2) AS deaths_per_100_cases,
       CASE WHEN SUM(new_deaths) >= 1000000 THEN 'HIGH' WHEN SUM(new_deaths) >= 100000 THEN 'MEDIUM' ELSE 'LOW' END AS death_burden
FROM vw_fact_daily
GROUP BY cal_year
ORDER BY cal_year;

OPTIONS (SKIP=1, DIRECT=FALSE, ROWS=50000)
LOAD DATA
INFILE '../../../data/clean/fact_covid_daily.csv'
APPEND INTO TABLE fact_covid_daily
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(date_key, country_id, confirmed_cum_raw, deaths_cum_raw, confirmed_cum, deaths_cum,
 new_confirmed_raw, new_deaths_raw, new_confirmed, new_deaths, new_confirmed_ma7, new_deaths_ma7,
 is_correction_confirmed, is_correction_deaths, is_zero_report_gap, is_catchup_spike, is_deaths_gt_cases)

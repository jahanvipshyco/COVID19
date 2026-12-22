OPTIONS (SKIP=1)
LOAD DATA
INFILE '../../../data/clean/dim_date.csv'
APPEND INTO TABLE dim_date
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(date_key, full_date DATE "YYYY-MM-DD", cal_year, cal_quarter, cal_month, month_name, year_month, iso_week,
 week_start DATE "YYYY-MM-DD", week_key, week_end DATE "YYYY-MM-DD", day_name, is_weekend, is_complete_week)

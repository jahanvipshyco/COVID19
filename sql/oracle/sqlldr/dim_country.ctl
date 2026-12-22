-- sqlldr userid=USER/PASSWORD@XEPDB1 control=dim_country.ctl log=dim_country.log
OPTIONS (SKIP=1)
LOAD DATA
INFILE '../../../data/clean/dim_country.csv'
APPEND INTO TABLE dim_country
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(country_id, country_name, iso3, population, latitude, longitude)

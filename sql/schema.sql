-- SQLite version of the star schema (used for local testing: python src/03_load_sql.py)
-- The Oracle version is in sql/oracle/01_schema_oracle.sql
DROP VIEW  IF EXISTS vw_fact_daily;
DROP TABLE IF EXISTS fact_covid_daily;
DROP TABLE IF EXISTS dim_date;
DROP TABLE IF EXISTS dim_country;

CREATE TABLE dim_country (
    country_id    INTEGER PRIMARY KEY,
    country_name  TEXT    NOT NULL UNIQUE,
    iso3          TEXT,
    population    INTEGER CHECK (population IS NULL OR population > 0),
    latitude      REAL,
    longitude     REAL
);

CREATE TABLE dim_date (
    date_key         INTEGER PRIMARY KEY,           -- YYYYMMDD
    full_date        TEXT    NOT NULL UNIQUE,
    cal_year         INTEGER NOT NULL,
    cal_quarter      INTEGER NOT NULL CHECK (cal_quarter BETWEEN 1 AND 4),
    cal_month        INTEGER NOT NULL CHECK (cal_month BETWEEN 1 AND 12),
    month_name       TEXT    NOT NULL,
    year_month       TEXT    NOT NULL,
    iso_week         INTEGER NOT NULL,
    week_start       TEXT    NOT NULL,              -- Monday
    week_key         INTEGER NOT NULL,              -- Monday as YYYYMMDD
    week_end         TEXT    NOT NULL,              -- Sunday
    day_name         TEXT    NOT NULL,
    is_weekend       INTEGER NOT NULL CHECK (is_weekend IN (0,1)),
    is_complete_week INTEGER NOT NULL CHECK (is_complete_week IN (0,1))
);

CREATE TABLE fact_covid_daily (
    date_key                 INTEGER NOT NULL REFERENCES dim_date(date_key),
    country_id               INTEGER NOT NULL REFERENCES dim_country(country_id),
    confirmed_cum_raw        INTEGER NOT NULL,
    deaths_cum_raw           INTEGER NOT NULL,
    confirmed_cum            INTEGER NOT NULL CHECK (confirmed_cum >= 0),
    deaths_cum               INTEGER NOT NULL CHECK (deaths_cum >= 0),
    new_confirmed_raw        INTEGER NOT NULL,      -- may be negative (a data correction)
    new_deaths_raw           INTEGER NOT NULL,
    new_confirmed            INTEGER NOT NULL CHECK (new_confirmed >= 0),
    new_deaths               INTEGER NOT NULL CHECK (new_deaths >= 0),
    new_confirmed_ma7        REAL,
    new_deaths_ma7           REAL,
    is_correction_confirmed  INTEGER NOT NULL CHECK (is_correction_confirmed IN (0,1)),
    is_correction_deaths     INTEGER NOT NULL CHECK (is_correction_deaths IN (0,1)),
    is_zero_report_gap       INTEGER NOT NULL CHECK (is_zero_report_gap IN (0,1)),
    is_catchup_spike         INTEGER NOT NULL CHECK (is_catchup_spike IN (0,1)),
    is_deaths_gt_cases       INTEGER NOT NULL CHECK (is_deaths_gt_cases IN (0,1)),
    PRIMARY KEY (date_key, country_id)
);
CREATE INDEX ix_fact_country ON fact_covid_daily(country_id, date_key);

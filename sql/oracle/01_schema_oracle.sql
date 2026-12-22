-- Oracle 12c+ (also XE 18c/21c). Run in SQL Developer / SQL*Plus as your own user.
-- Order: 01_schema_oracle.sql -> load CSVs (sqlldr/*.ctl or Import Data wizard) -> ../views.sql -> ../queries.sql -> 02_plsql_outbreak_alert.sql

BEGIN
  FOR t IN (SELECT table_name FROM user_tables WHERE table_name IN ('FACT_COVID_DAILY','DIM_DATE','DIM_COUNTRY','OUTBREAK_ALERT_LOG')) LOOP
    EXECUTE IMMEDIATE 'DROP TABLE ' || t.table_name || ' CASCADE CONSTRAINTS PURGE';
  END LOOP;
END;
/

CREATE TABLE dim_country (
    country_id    NUMBER(5)      CONSTRAINT pk_dim_country PRIMARY KEY,
    country_name  VARCHAR2(80)   NOT NULL CONSTRAINT uq_country_name UNIQUE,
    iso3          VARCHAR2(3),
    population    NUMBER(12)     CONSTRAINT ck_population CHECK (population IS NULL OR population > 0),
    latitude      NUMBER(9,6),
    longitude     NUMBER(9,6)
);

CREATE TABLE dim_date (
    date_key         NUMBER(8)    CONSTRAINT pk_dim_date PRIMARY KEY,   -- YYYYMMDD
    full_date        DATE         NOT NULL CONSTRAINT uq_full_date UNIQUE,
    cal_year         NUMBER(4)    NOT NULL,
    cal_quarter      NUMBER(1)    NOT NULL CONSTRAINT ck_quarter CHECK (cal_quarter BETWEEN 1 AND 4),
    cal_month        NUMBER(2)    NOT NULL CONSTRAINT ck_month   CHECK (cal_month BETWEEN 1 AND 12),
    month_name       VARCHAR2(3)  NOT NULL,
    year_month       VARCHAR2(7)  NOT NULL,
    iso_week         NUMBER(2)    NOT NULL,
    week_start       DATE         NOT NULL,   -- Monday
    week_key         NUMBER(8)    NOT NULL,   -- Monday as YYYYMMDD
    week_end         DATE         NOT NULL,   -- Sunday
    day_name         VARCHAR2(9)  NOT NULL,
    is_weekend       NUMBER(1)    NOT NULL CONSTRAINT ck_weekend  CHECK (is_weekend IN (0,1)),
    is_complete_week NUMBER(1)    NOT NULL CONSTRAINT ck_complete CHECK (is_complete_week IN (0,1))
);

CREATE TABLE fact_covid_daily (
    date_key                 NUMBER(8)  NOT NULL CONSTRAINT fk_fact_date    REFERENCES dim_date(date_key),
    country_id               NUMBER(5)  NOT NULL CONSTRAINT fk_fact_country REFERENCES dim_country(country_id),
    confirmed_cum_raw        NUMBER(12) NOT NULL,
    deaths_cum_raw           NUMBER(12) NOT NULL,
    confirmed_cum            NUMBER(12) NOT NULL CONSTRAINT ck_conf_cum  CHECK (confirmed_cum >= 0),
    deaths_cum               NUMBER(12) NOT NULL CONSTRAINT ck_dead_cum  CHECK (deaths_cum >= 0),
    new_confirmed_raw        NUMBER(12) NOT NULL,          -- may be negative (a data correction)
    new_deaths_raw           NUMBER(12) NOT NULL,
    new_confirmed            NUMBER(12) NOT NULL CONSTRAINT ck_new_conf  CHECK (new_confirmed >= 0),
    new_deaths               NUMBER(12) NOT NULL CONSTRAINT ck_new_dead  CHECK (new_deaths >= 0),
    new_confirmed_ma7        NUMBER(14,4),
    new_deaths_ma7           NUMBER(14,4),
    is_correction_confirmed  NUMBER(1)  NOT NULL CONSTRAINT ck_corr_c CHECK (is_correction_confirmed IN (0,1)),
    is_correction_deaths     NUMBER(1)  NOT NULL CONSTRAINT ck_corr_d CHECK (is_correction_deaths IN (0,1)),
    is_zero_report_gap       NUMBER(1)  NOT NULL CONSTRAINT ck_gap    CHECK (is_zero_report_gap IN (0,1)),
    is_catchup_spike         NUMBER(1)  NOT NULL CONSTRAINT ck_spike  CHECK (is_catchup_spike IN (0,1)),
    is_deaths_gt_cases       NUMBER(1)  NOT NULL CONSTRAINT ck_dgc    CHECK (is_deaths_gt_cases IN (0,1)),
    CONSTRAINT pk_fact PRIMARY KEY (date_key, country_id)
);
CREATE INDEX ix_fact_country ON fact_covid_daily(country_id, date_key);

-- Written by the PL/SQL procedure prc_outbreak_alert
CREATE TABLE outbreak_alert_log (
    alert_id      NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    country_id    NUMBER(5) NOT NULL REFERENCES dim_country(country_id),
    week_start    DATE      NOT NULL,
    weekly_cases  NUMBER(12) NOT NULL,
    prev_cases    NUMBER(12) NOT NULL,
    growth_pct    NUMBER(10,1) NOT NULL,
    created_at    TIMESTAMP DEFAULT SYSTIMESTAMP
);

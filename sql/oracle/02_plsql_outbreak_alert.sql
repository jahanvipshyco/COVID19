-- PL/SQL: one function + one procedure. Run AFTER schema, data load and ../views.sql.
-- Usage example at the bottom.

CREATE OR REPLACE FUNCTION fn_cfr_pct (p_country_id IN NUMBER) RETURN NUMBER IS
    v_conf   NUMBER;
    v_deaths NUMBER;
BEGIN
    SELECT confirmed_cum, deaths_cum
      INTO v_conf, v_deaths
      FROM fact_covid_daily
     WHERE country_id = p_country_id
       AND date_key = (SELECT MAX(date_key) FROM fact_covid_daily WHERE country_id = p_country_id);
    IF v_conf = 0 OR v_deaths > v_conf THEN
        RETURN NULL;                     -- no cases, or logically impossible data (DQ11)
    END IF;
    RETURN ROUND(100 * v_deaths / v_conf, 2);
EXCEPTION
    WHEN NO_DATA_FOUND THEN RETURN NULL;
END fn_cfr_pct;
/

CREATE OR REPLACE PROCEDURE prc_outbreak_alert (
    p_week_start IN  DATE,                 -- any Monday of a COMPLETE week
    p_min_cases  IN  NUMBER DEFAULT 1000,  -- ignore small weeks
    p_growth_pct IN  NUMBER DEFAULT 50,    -- alert when week-over-week growth >= this %
    o_alerts     OUT NUMBER
) IS
    v_cnt NUMBER;
BEGIN
    SELECT COUNT(*) INTO v_cnt
      FROM dim_date
     WHERE week_start = TRUNC(p_week_start) AND is_complete_week = 1;
    IF v_cnt = 0 THEN
        RAISE_APPLICATION_ERROR(-20001,
            'Week starting ' || TO_CHAR(p_week_start, 'YYYY-MM-DD') || ' is not a complete week in dim_date');
    END IF;

    o_alerts := 0;
    FOR r IN (
        SELECT cur.country_id,
               cur.weekly_cases AS cur_cases,
               prv.weekly_cases AS prev_cases,
               ROUND(100 * (cur.weekly_cases - prv.weekly_cases) / prv.weekly_cases, 1) AS growth
          FROM vw_country_weekly cur
          JOIN vw_country_weekly prv
            ON prv.country_id = cur.country_id
           AND prv.week_start = cur.week_start - 7
         WHERE cur.week_start = TRUNC(p_week_start)
           AND prv.weekly_cases > 0
           AND cur.weekly_cases >= p_min_cases
           AND 100 * (cur.weekly_cases - prv.weekly_cases) / prv.weekly_cases >= p_growth_pct
    ) LOOP
        INSERT INTO outbreak_alert_log (country_id, week_start, weekly_cases, prev_cases, growth_pct)
        VALUES (r.country_id, TRUNC(p_week_start), r.cur_cases, r.prev_cases, r.growth);
        o_alerts := o_alerts + 1;
    END LOOP;
    COMMIT;
EXCEPTION
    WHEN OTHERS THEN
        ROLLBACK;
        RAISE;
END prc_outbreak_alert;
/

-- Test block (week of the Omicron wave)
SET SERVEROUTPUT ON
DECLARE
    v_n NUMBER;
BEGIN
    prc_outbreak_alert(DATE '2021-12-27', 1000, 50, v_n);
    DBMS_OUTPUT.PUT_LINE('Alerts raised: ' || v_n);
    DBMS_OUTPUT.PUT_LINE('India CFR % : ' || fn_cfr_pct(80));  -- 80 = India in dim_country; check with SELECT country_id FROM dim_country WHERE country_name = 'India'
END;
/
SELECT c.country_name, a.week_start, a.weekly_cases, a.prev_cases, a.growth_pct
  FROM outbreak_alert_log a JOIN dim_country c ON c.country_id = a.country_id
 ORDER BY a.growth_pct DESC;

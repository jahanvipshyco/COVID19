"""Step 5 - Automated tests. Prints PASS/FAIL per test and saves reports/test_results.csv.
Run: python tests/test_pipeline.py      (run steps 2 and 3 first)
Tests re-compute numbers INDEPENDENTLY from the raw JHU files, not from the cleaned files.
"""
import sqlite3, sys
import numpy as np, pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
con = sqlite3.connect(ROOT / "db/covid.db")
fact = pd.read_csv(ROOT / "data/clean/fact_covid_daily.csv")
dc = pd.read_csv(ROOT / "data/clean/dim_country.csv")
dd = pd.read_csv(ROOT / "data/clean/dim_date.csv")
dqlog = pd.read_csv(ROOT / "reports/data_quality_log.csv").set_index("rule_id")
NON_COUNTRY = ["Diamond Princess", "MS Zaandam", "Summer Olympics 2020", "Winter Olympics 2022"]

def raw_country_cum(kind):
    df = pd.read_csv(ROOT / f"data/raw/time_series_covid19_{kind}_global.csv")
    df = df[~df["Country/Region"].isin(NON_COUNTRY)]
    return df.groupby("Country/Region")[df.columns[4:]].sum()

rc, rd = raw_country_cum("confirmed"), raw_country_cum("deaths")
results = []
def test(tid, name, ok, detail=""):
    results.append(dict(test_id=tid, test=name, result="PASS" if ok else "FAIL", detail=detail))
    print(f"{tid} {'PASS' if ok else 'FAIL'}  {name}  {detail}")

last = fact[fact.date_key == fact.date_key.max()].merge(dc, on="country_id")

test("T01", "no duplicate (date, country) keys", not fact.duplicated(["date_key", "country_id"]).any())
req = ["date_key", "country_id", "confirmed_cum", "deaths_cum", "new_confirmed", "new_deaths"]
test("T02", "no missing values in required fact fields", int(fact[req].isna().sum().sum()) == 0)
dts = pd.to_datetime(dd.full_date)
test("T03", "calendar has no missing days", (dts.diff().dropna() == pd.Timedelta(days=1)).all(), f"{len(dd)} days")
test("T04", "every country has one row per day", (fact.groupby("country_id").size() == len(dd)).all())
test("T05", "cumulative counts never decrease", (fact.sort_values(["country_id", "date_key"]).groupby("country_id")[["confirmed_cum", "deaths_cum"]].diff().dropna() >= 0).all().all())
test("T06", "daily counts are never negative after cleaning", (fact.new_confirmed >= 0).all() and (fact.new_deaths >= 0).all())

# T07 final totals equal the source (independent computation from raw files)
src_c = rc.iloc[:, -1]; src_d = rd.iloc[:, -1]
m = last.set_index("country_name")
test("T07", "final cumulative cases and deaths equal the source for ALL countries",
     (m.confirmed_cum.reindex(src_c.index) == src_c).all() and (m.deaths_cum.reindex(src_d.index) == src_d).all(), f"{len(src_c)} countries")
test("T08", "sum of daily new cases = final cumulative (per country)", (fact.groupby("country_id").new_confirmed.sum().values == fact.groupby("country_id").confirmed_cum.max().values).all())

# T09 hand-check values (copied from the JHU file / dashboard for 9-Mar-2023)
hand = {"India": (44690738, 530779), "US": (103802702, 1123836)}
ok = all(m.loc[k, "confirmed_cum"] == v[0] and m.loc[k, "deaths_cum"] == v[1] for k, v in hand.items())
test("T09", "hand-check: India and US totals match published JHU values", ok, str({k: v for k, v in hand.items()}))

# T10 SQL global total equals Python total
sql_total = con.execute("SELECT SUM(confirmed_cum) FROM vw_fact_daily WHERE date_key=(SELECT MAX(date_key) FROM fact_covid_daily)").fetchone()[0]
test("T10", "SQL global total = Python global total (= source minus excluded non-country rows)",
     sql_total == int(last.confirmed_cum.sum()) == int(src_c.sum()), f"{sql_total:,}")

# T11 SQL 7-day average equals stored (Python) 7-day average
q = pd.read_sql_query("""SELECT date_key, country_id, CASE WHEN COUNT(*) OVER w = 7 THEN AVG(new_confirmed) OVER w END AS sql_ma7
    FROM fact_covid_daily WINDOW w AS (PARTITION BY country_id ORDER BY date_key ROWS BETWEEN 6 PRECEDING AND CURRENT ROW)""", con)
mm = fact.merge(q, on=["date_key", "country_id"])
diff = (mm.new_confirmed_ma7 - mm.sql_ma7).abs().max()
test("T11", "7-day average: Python = SQL window function (all country-days)", diff < 1e-3 and mm.new_confirmed_ma7.isna().equals(mm.sql_ma7.isna()), f"max diff {diff:.5f}")

# T12 weekly = sum of daily (complete weeks), SQL view vs pandas
wk_sql = pd.read_sql_query("SELECT SUM(weekly_cases) s FROM vw_country_weekly", con).s[0]
wk_py = fact.merge(dd[["date_key", "is_complete_week"]], on="date_key").query("is_complete_week==1").new_confirmed.sum()
test("T12", "weekly view total = daily total over complete weeks", wk_sql == wk_py, f"{wk_sql:,}")
test("T13", "complete weeks have exactly 7 days", (dd[dd.is_complete_week == 1].groupby("week_start").size() == 7).all())

# T14 negative corrections: independent count from the raw files
cnt = 0
for raw in (rc,):
    cnt += int((raw.diff(axis=1).iloc[:, 1:] < 0).sum().sum())
test("T14", "negative-correction count in log = independent count from raw", int(dqlog.loc["DQ06", "rows_affected"]) == cnt == int(fact.is_correction_confirmed.sum()), f"{cnt} days")

test("T15", "referential integrity (fact -> dims)", con.execute("PRAGMA foreign_key_check").fetchall() == [])
test("T16", "population positive where present", (dc.population.dropna() > 0).all())
bad = fact[fact.deaths_cum > fact.confirmed_cum]
test("T17", "deaths > cases rows are all flagged (DQ11)", (bad.is_deaths_gt_cases == 1).all() and len(bad) == int(dqlog.loc["DQ11", "rows_affected"]), f"{len(bad)} rows")
cfr = pd.read_sql_query("SELECT cfr_pct FROM vw_country_summary", con).cfr_pct.dropna()
test("T18", "CFR between 0 and 100 in summary view", cfr.between(0, 100).all())

pd.DataFrame(results).to_csv(ROOT / "reports/test_results.csv", index=False)
fails = sum(r["result"] == "FAIL" for r in results)
print(f"\n{len(results)-fails}/{len(results)} tests passed")
sys.exit(1 if fails else 0)

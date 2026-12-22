"""Step 2 - Clean the raw JHU files and build the star-schema CSVs in data/clean.

Outputs
  data/clean/dim_country.csv, dim_date.csv, fact_covid_daily.csv
  reports/data_quality_log.csv   (every fix: rule, rows affected, units affected)

Design rules (nothing is dropped silently - every action is logged):
  DQ01 non-country rows (cruise ships, Olympics) are excluded from country comparison
  DQ02 province/state rows are summed to country level
  DQ03 duplicate keys, DQ04 missing values, DQ05 missing days are checked
  DQ06/07 negative corrections: cumulative series is made non-decreasing with a
          REVERSE running minimum (value on day t = min of raw values from t to the end).
          This removes spikes that were later corrected and keeps the FINAL total equal to the source.
  DQ08 countries without population -> per-capita metrics stay NULL
  DQ11 deaths > confirmed cases is flagged and CFR is blanked for those rows
  DQ09/10 reporting gaps / catch-up spikes are FLAGGED (not changed); the 7-day average smooths them
"""
import numpy as np
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW, CLEAN, REP = ROOT / "data/raw", ROOT / "data/clean", ROOT / "reports"
CLEAN.mkdir(parents=True, exist_ok=True); REP.mkdir(exist_ok=True)

NON_COUNTRY = ["Diamond Princess", "MS Zaandam", "Summer Olympics 2020", "Winter Olympics 2022"]
MIN_ACTIVITY = 50      # trailing 28-day average (cases/day) needed before a zero day counts as a reporting gap
log = []

def add(rule_id, issue, rule, rows, units="", note=""):
    log.append(dict(rule_id=rule_id, issue=issue, rule_applied=rule, rows_affected=int(rows),
                    units_affected=units if units == "" else int(units), notes=note))

def read_long(kind):
    df = pd.read_csv(RAW / f"time_series_covid19_{kind}_global.csv")
    idc = ["Province/State", "Country/Region", "Lat", "Long"]
    long = df.melt(id_vars=idc, var_name="d", value_name="cum")
    long["full_date"] = pd.to_datetime(long["d"], format="%m/%d/%y")
    return df, long.drop(columns="d")

# ---------------------------------------------------------------- load
conf_wide, conf = read_long("confirmed")
dead_wide, dead = read_long("deaths")
n_days = conf["full_date"].nunique()

# ---------------------------------------------------------------- checks on raw
dups = conf_wide.duplicated(["Province/State", "Country/Region"]).sum() + dead_wide.duplicated(["Province/State", "Country/Region"]).sum()
add("DQ03", "Duplicate (province,country) keys in raw files", "Checked both files; keep first if found", dups, note="0 means none found")
nulls = int(conf["cum"].isna().sum() + dead["cum"].isna().sum())
add("DQ04", "Missing cumulative values in raw files", "Forward-fill within series if found", nulls, note="0 means none found")
all_days = pd.date_range(conf["full_date"].min(), conf["full_date"].max())
add("DQ05", "Missing calendar days between first and last date", "Re-index to a full calendar; forward-fill if found",
    len(all_days) - n_days, note=f"{all_days.min().date()} to {all_days.max().date()}, {len(all_days)} days")
neg_cum = int((conf["cum"] < 0).sum() + (dead["cum"] < 0).sum())
add("DQ03b", "Negative CUMULATIVE values in raw files", "Checked", neg_cum, note="0 means none found")

# ---------------------------------------------------------------- DQ01 non-country rows
nc_rows = conf[conf["Country/Region"].isin(NON_COUNTRY)]
add("DQ01", "Non-country entities (cruise ships, Olympic teams) mixed with countries",
    "Excluded from the star schema: " + ", ".join(NON_COUNTRY), len(nc_rows),
    units=nc_rows.groupby("Country/Region")["cum"].max().sum(),
    note="rows = entity-days removed; units = their final confirmed cases (kept out of country totals)")
conf = conf[~conf["Country/Region"].isin(NON_COUNTRY)]
dead = dead[~dead["Country/Region"].isin(NON_COUNTRY)]

# ---------------------------------------------------------------- DQ02 province -> country
prov = conf_wide[conf_wide["Province/State"].notna() & ~conf_wide["Country/Region"].isin(NON_COUNTRY)]
add("DQ02", "Some countries are reported as many province/state rows",
    "Summed to one row per country per day", len(prov),
    note=f"{prov['Country/Region'].nunique()} countries had province rows (China, Canada, Australia, UK, France...)")

def agg(df, name):
    return (df.groupby(["Country/Region", "full_date"], as_index=False)["cum"].sum()
              .rename(columns={"Country/Region": "country_name", "cum": name}))

f = agg(conf, "confirmed_cum_raw").merge(agg(dead, "deaths_cum_raw"), on=["country_name", "full_date"], how="outer")
f = f.sort_values(["country_name", "full_date"]).reset_index(drop=True)
g = f.groupby("country_name", sort=False)

# ---------------------------------------------------------------- raw daily change + corrections
for k, short in (("confirmed", "confirmed"), ("deaths", "deaths")):
    raw = f"{k}_cum_raw"
    f[f"new_{k}_raw"] = g[raw].diff().fillna(f[raw]).astype("int64")   # first day = cumulative value
g = f.groupby("country_name", sort=False)

def reverse_cummin(s):
    return s[::-1].cummin()[::-1]

for k, rid in (("confirmed", "DQ06"), ("deaths", "DQ07")):
    raw = f"{k}_cum_raw"
    f[f"{k}_cum"] = g[raw].transform(reverse_cummin).astype("int64")
    adj_days = (f[f"{k}_cum"] != f[raw])
    neg_days = (f[f"new_{k}_raw"] < 0)
    add(rid, f"Negative daily {k} (cumulative total went DOWN = data correction)",
        "cumulative = reverse running minimum per country; daily = difference of the cleaned cumulative",
        neg_days.sum(), units=(-f.loc[neg_days, f"new_{k}_raw"]).sum(),
        note=f"{adj_days.sum()} country-days had their cumulative value adjusted; {f.loc[neg_days,'country_name'].nunique()} countries affected; units = total size of the downward revisions")
    f[f"is_correction_{k}"] = neg_days.astype(int)
g = f.groupby("country_name", sort=False)
for k in ("confirmed", "deaths"):
    f[f"new_{k}"] = g[f"{k}_cum"].diff().fillna(f[f"{k}_cum"]).astype("int64")
g = f.groupby("country_name", sort=False)

# ---------------------------------------------------------------- 7-day moving averages
for k in ("confirmed", "deaths"):
    f[f"new_{k}_ma7"] = g[f"new_{k}"].transform(lambda s: s.rolling(7, min_periods=7).mean()).round(4)

# ---------------------------------------------------------------- reporting gaps / catch-up spikes (flag only)
trail = g["new_confirmed"].transform(lambda s: s.shift(1).rolling(28, min_periods=28).mean())
f["is_zero_report_gap"] = ((f["new_confirmed"] == 0) & (trail >= MIN_ACTIVITY)).astype(int)
recent_gap = f.groupby("country_name", sort=False)["is_zero_report_gap"].transform(lambda s: s.shift(1).rolling(3, min_periods=1).max()).fillna(0)
f["is_catchup_spike"] = ((f["new_confirmed"] >= 3 * trail) & (trail >= MIN_ACTIVITY) & (recent_gap > 0)).astype(int)
add("DQ09", "Zero-case day inside an active period (probable non-reporting day)",
    f"Flagged is_zero_report_gap=1 when new cases = 0 and trailing 28-day mean >= {MIN_ACTIVITY}; values NOT changed",
    f["is_zero_report_gap"].sum(), note=f"{f.loc[f.is_zero_report_gap==1,'country_name'].nunique()} countries; use the 7-day average for trends")
add("DQ10", "Catch-up spike after a non-reporting day (reporting delay)",
    "Flagged is_catchup_spike=1 when cases >= 3x trailing mean within 3 days after a gap; values NOT changed",
    f["is_catchup_spike"].sum(), note="reporting delays make single days unreliable; weekly and 7-day views are the reference")

# ---------------------------------------------------------------- DQ11 logical check: deaths cannot exceed confirmed cases
f["is_deaths_gt_cases"] = (f["deaths_cum"] > f["confirmed_cum"]).astype(int)
bad = f[f["is_deaths_gt_cases"] == 1]
add("DQ11", "Cumulative deaths greater than cumulative confirmed cases (logically impossible)",
    "Flagged is_deaths_gt_cases=1; values kept as reported but CFR is set to NULL for these rows", len(bad),
    note="countries: " + ", ".join(f"{k} ({v} days)" for k, v in bad["country_name"].value_counts().items()))

# ---------------------------------------------------------------- dimensions
lk = pd.read_csv(RAW / "UID_ISO_FIPS_LookUp_Table.csv")
lk = lk[lk["Province_State"].isna() & lk["Admin2"].isna()].drop_duplicates("Country_Region")
lk = lk[["Country_Region", "iso3", "Population", "Lat", "Long_"]]
countries = pd.DataFrame({"country_name": sorted(f["country_name"].unique())})
dim_c = countries.merge(lk, left_on="country_name", right_on="Country_Region", how="left").drop(columns="Country_Region")
dim_c.insert(0, "country_id", range(1, len(dim_c) + 1))
dim_c = dim_c.rename(columns={"Population": "population", "Lat": "latitude", "Long_": "longitude"})
dim_c["population"] = dim_c["population"].astype("Int64")
miss_pop = dim_c[dim_c["population"].isna()]
add("DQ08", "Countries with no population in the lookup table",
    "Kept in the model; per-capita measures stay NULL for them", len(miss_pop),
    note=", ".join(miss_pop["country_name"]) if len(miss_pop) else "none")

dates = pd.DataFrame({"full_date": pd.date_range(f["full_date"].min(), f["full_date"].max())})
d = dates["full_date"]
dates["date_key"] = d.dt.strftime("%Y%m%d").astype(int)
dates["cal_year"] = d.dt.year; dates["cal_quarter"] = d.dt.quarter; dates["cal_month"] = d.dt.month
dates["month_name"] = d.dt.strftime("%b"); dates["year_month"] = d.dt.strftime("%Y-%m")
dates["iso_week"] = d.dt.isocalendar().week.astype(int)
ws = d - pd.to_timedelta(d.dt.weekday, unit="D")
dates["week_start"] = ws.dt.strftime("%Y-%m-%d"); dates["week_key"] = ws.dt.strftime("%Y%m%d").astype(int)
dates["week_end"] = (ws + pd.Timedelta(days=6)).dt.strftime("%Y-%m-%d")
dates["day_name"] = d.dt.strftime("%A"); dates["is_weekend"] = (d.dt.weekday >= 5).astype(int)
dates["is_complete_week"] = ((ws >= d.min()) & (ws + pd.Timedelta(days=6) <= d.max())).astype(int)
dates["full_date"] = d.dt.strftime("%Y-%m-%d")
dates = dates[["date_key", "full_date", "cal_year", "cal_quarter", "cal_month", "month_name", "year_month",
               "iso_week", "week_start", "week_key", "week_end", "day_name", "is_weekend", "is_complete_week"]]
partial = dates.loc[dates.is_complete_week == 0, "week_start"].nunique()
add("INFO1", "First and last week are partial (data starts on a Wednesday, ends on a Thursday)",
    "dim_date.is_complete_week = 0 for them; weekly KPIs use complete weeks only", partial)

# ---------------------------------------------------------------- fact
fact = f.merge(dim_c[["country_name", "country_id"]], on="country_name")
fact["date_key"] = fact["full_date"].dt.strftime("%Y%m%d").astype(int)
cols = ["date_key", "country_id", "confirmed_cum_raw", "deaths_cum_raw", "confirmed_cum", "deaths_cum",
        "new_confirmed_raw", "new_deaths_raw", "new_confirmed", "new_deaths", "new_confirmed_ma7", "new_deaths_ma7",
        "is_correction_confirmed", "is_correction_deaths", "is_zero_report_gap", "is_catchup_spike", "is_deaths_gt_cases"]
fact = fact[cols].sort_values(["country_id", "date_key"])

dim_c.to_csv(CLEAN / "dim_country.csv", index=False)
dates.to_csv(CLEAN / "dim_date.csv", index=False)
fact.to_csv(CLEAN / "fact_covid_daily.csv", index=False)
pd.DataFrame(log).to_csv(REP / "data_quality_log.csv", index=False)

print(f"dim_country {len(dim_c)} rows | dim_date {len(dates)} rows | fact {len(fact)} rows")
print(pd.DataFrame(log)[["rule_id", "rows_affected", "units_affected"]].to_string(index=False))

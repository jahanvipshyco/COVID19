"""Step 4 - KPIs (reports/kpis.json) and 5 charts (reports/charts/*.png) from the clean data.
Run: python src/04_analysis_charts.py
"""
import json
import pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CH = ROOT / "reports" / "charts"; CH.mkdir(parents=True, exist_ok=True)
f = pd.read_csv(ROOT / "data/clean/fact_covid_daily.csv")
c = pd.read_csv(ROOT / "data/clean/dim_country.csv")
d = pd.read_csv(ROOT / "data/clean/dim_date.csv", parse_dates=["full_date"])
f = f.merge(c[["country_id", "country_name", "population"]], on="country_id").merge(d[["date_key", "full_date", "cal_year", "year_month"]], on="date_key")
PICK = ["India", "US", "Brazil", "United Kingdom", "Germany"]
fmt_m = mt.FuncFormatter(lambda x, _: f"{x/1e6:.1f}M" if x >= 1e6 else f"{x/1e3:.0f}K")

# ---- KPIs
last = f[f.date_key == f.date_key.max()]
g = f.groupby("full_date")[["new_confirmed", "new_deaths"]].sum()
g["ma7"] = g["new_confirmed"].rolling(7).mean()
peak_day = g["ma7"].idxmax()
valid = last[last.population.notna()]
kpis = {
    "as_of_date": str(last.full_date.iloc[0].date()),
    "countries": int(len(last)),
    "total_confirmed": int(last.confirmed_cum.sum()),
    "total_deaths": int(last.deaths_cum.sum()),
    "global_cfr_pct": round(100 * last.deaths_cum.sum() / last.confirmed_cum.sum(), 2),
    "global_peak_7day_avg_cases": int(g["ma7"].max()),
    "global_peak_date": str(peak_day.date()),
    "highest_cases_per_million": {k: int(v) for k, v in (1e6 * valid.set_index("country_name").confirmed_cum / valid.set_index("country_name").population).nlargest(3).items()},
    "pct_country_days_zero_report_gap": round(100 * f.is_zero_report_gap.mean(), 2),
    "correction_days_confirmed": int(f.is_correction_confirmed.sum()),
}
(ROOT / "reports/kpis.json").write_text(json.dumps(kpis, indent=2))
print(json.dumps(kpis, indent=2))

# ---- Chart 1: global daily + 7-day average
fig, ax = plt.subplots(figsize=(11, 5))
ax.bar(g.index, g.new_confirmed, width=1, color="#c9d6e8", label="Daily new cases")
ax.plot(g.index, g.ma7, color="#c0392b", lw=2, label="7-day average")
ax.set(title="Global daily new COVID-19 cases with 7-day average (22 Jan 2020 - 9 Mar 2023)", xlabel="Date", ylabel="New cases per day")
ax.yaxis.set_major_formatter(fmt_m); ax.legend(); fig.tight_layout(); fig.savefig(CH / "01_global_daily_ma7.png", dpi=130); plt.close()

# ---- Chart 2: India daily raw vs 7-day average
i = f[f.country_name == "India"].sort_values("date_key")
fig, ax = plt.subplots(figsize=(11, 5))
ax.plot(i.full_date, i.new_confirmed, color="#c9d6e8", lw=1, label="Daily new cases")
ax.plot(i.full_date, i.new_confirmed_ma7, color="#1f4e79", lw=2, label="7-day average")
ax.set(title="India: daily new cases and 7-day average", xlabel="Date", ylabel="New cases per day")
ax.yaxis.set_major_formatter(fmt_m); ax.legend(); fig.tight_layout(); fig.savefig(CH / "02_india_daily_ma7.png", dpi=130); plt.close()

# ---- Chart 3: country comparison, new cases per million (7-day avg)
fig, ax = plt.subplots(figsize=(11, 5))
for n in PICK:
    s = f[f.country_name == n].sort_values("date_key")
    ax.plot(s.full_date, s.new_confirmed_ma7 * 1e6 / s.population, lw=1.8, label=n)
ax.set(title="Country comparison: new cases per million people (7-day average)", xlabel="Date", ylabel="New cases per million per day")
ax.legend(); fig.tight_layout(); fig.savefig(CH / "03_country_comparison_per_million.png", dpi=130); plt.close()

# ---- Chart 4: top 10 total cases + CFR
q1 = pd.read_csv(ROOT / "reports/query_results/Q1_top10_countries.csv").iloc[::-1]
fig, ax = plt.subplots(figsize=(10, 5.5))
bars = ax.barh(q1.country_name, q1.total_confirmed, color="#1f4e79")
for b, cfr in zip(bars, q1.cfr_pct):
    ax.text(b.get_width(), b.get_y() + b.get_height() / 2, f"  CFR {cfr}%", va="center", fontsize=9)
ax.set(title="Top 10 countries by total confirmed cases (labels: deaths per 100 cases)", xlabel="Total confirmed cases", ylabel="Country")
ax.xaxis.set_major_formatter(fmt_m); ax.set_xlim(0, q1.total_confirmed.max() * 1.18); fig.tight_layout(); fig.savefig(CH / "04_top10_countries.png", dpi=130); plt.close()

# ---- Chart 5: data quality - corrections and non-reporting days by year
dq = f.groupby("cal_year")[["is_correction_confirmed", "is_correction_deaths", "is_zero_report_gap", "is_catchup_spike"]].sum()
fig, ax = plt.subplots(figsize=(9, 5))
dq.plot(kind="bar", ax=ax, color=["#c0392b", "#e67e22", "#1f4e79", "#7f8c8d"])
ax.set(title="Data quality flags by year (number of country-days)", xlabel="Year", ylabel="Country-days flagged")
ax.legend(["Cases corrected down", "Deaths corrected down", "Zero-report day", "Catch-up spike"]); plt.xticks(rotation=0)
fig.tight_layout(); fig.savefig(CH / "05_data_quality_flags.png", dpi=130); plt.close()
print("charts saved")

"""Step 3 - Load the clean CSVs into SQLite, create views, run sql/queries.sql, save each result.

Run : python src/03_load_sql.py
Out : db/covid.db  and  reports/query_results/Qn_*.csv
SQLite is the local test database. The same schema/queries are provided for Oracle in sql/oracle/.
"""
import re, sqlite3
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "db" / "covid.db"
OUT = ROOT / "reports" / "query_results"

def build_db():
    DB.parent.mkdir(exist_ok=True); OUT.mkdir(parents=True, exist_ok=True)
    if DB.exists():
        DB.unlink()
    con = sqlite3.connect(DB)
    con.execute("PRAGMA foreign_keys = ON")
    con.executescript((ROOT / "sql/schema.sql").read_text())
    for t in ("dim_country", "dim_date", "fact_covid_daily"):       # parents first (foreign keys)
        df = pd.read_csv(ROOT / f"data/clean/{t}.csv")
        df.to_sql(t, con, if_exists="append", index=False)
        print(f"loaded {t}: {len(df):,} rows")
    views = (ROOT / "sql/views.sql").read_text()
    views = re.sub(r"CREATE OR REPLACE VIEW (\w+)", r"DROP VIEW IF EXISTS \1;\nCREATE VIEW \1", views)
    con.executescript(views)
    con.commit()
    return con

def run_queries(con):
    text = (ROOT / "sql/queries.sql").read_text()
    blocks = re.split(r"^-- @", text, flags=re.M)[1:]
    for b in blocks:
        name, sql = b.split("\n", 1)
        df = pd.read_sql_query(sql.strip().rstrip(";"), con)
        df.to_csv(OUT / f"{name.strip()}.csv", index=False)
        print(f"{name.strip():35s} -> {len(df):5d} rows")

if __name__ == "__main__":
    c = build_db(); run_queries(c); c.close()

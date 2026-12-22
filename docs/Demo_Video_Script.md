# Demo video script (about 5 minutes)
1. (0:00) Introduce: name, enrollment number, project title, problem in one sentence.
2. (0:30) Show GitHub repo and folder structure; open README.
3. (1:00) Run `python src/02_clean_data.py`; show `reports/data_quality_log.csv` and explain 3 rules (negative corrections, non-country rows, deaths > cases).
4. (2:00) Run `python src/03_load_sql.py`; open `sql/queries.sql`, explain one window-function query (7-day average) and one LAG query.
5. (3:00) Run `python tests/test_pipeline.py`; show 18/18 PASS.
6. (3:30) Power BI: Overview page, change the country slicer, show map, 7-day average, drill-down.
7. (4:30) Two insights (Omicron peak 24 Jan 2022; per-million vs total) and one limitation (weekly reporting in 2022-23).

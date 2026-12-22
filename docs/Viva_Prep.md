# Viva preparation - be able to answer these in your own words
1. Why a star schema, and what is the grain of the fact table? (one row per country per day)
2. Why did you sum province rows to country level?
3. What is a negative correction and how did you fix it? Why reverse running minimum and not running maximum?
4. Why are the first and last weeks excluded from weekly KPIs?
5. Explain `AVG(...) OVER (PARTITION BY country_id ORDER BY date_key ROWS BETWEEN 6 PRECEDING AND CURRENT ROW)`. Why is the first 6 days NULL?
6. How does LAG give week-over-week growth? What happens in the first week?
7. Why cases per million for comparing countries?
8. Why is CFR here not the true infection fatality rate?
9. What do zero-report days and catch-up spikes mean? Why flag instead of delete?
10. How did you prove the totals are right? (T07 all countries, T09 hand-check, T10 SQL = Python)
11. What differs between SQLite and Oracle in your scripts? (DDL types, identity column, loader, PL/SQL)
12. What does `prc_outbreak_alert` do and what errors does it handle?
13. What are 3 limitations of the project?
14. Explain one DAX measure line by line (Cases 7-Day Avg).
15. What is AI used for in this project and what did you verify yourself?

# Data Quality Report
Source: JHU CSSE COVID-19 time series (confirmed, deaths) + UID lookup. Full log: `reports/data_quality_log.csv`.

| Rule | Issue found | Action | Rows affected |
|------|-------------|--------|---------------|
| DQ01 | Cruise ships and Olympic teams mixed with countries | Excluded (2,121 confirmed cases kept out of country totals) | 4,572 entity-days |
| DQ02 | 91 province/state rows for countries such as China, Canada, Australia | Summed to country | 91 source rows |
| DQ03-DQ05 | Duplicate keys, missing values, missing calendar days | Checked, none found | 0 |
| DQ06 | Cumulative confirmed cases went DOWN (negative daily value) | Reverse running minimum; final totals unchanged | 171 country-days; 851,329 cases revised down (France alone 453,138) |
| DQ07 | Cumulative deaths went down | Same rule | 199 country-days; 7,679 deaths |
| DQ08 | No population for Antarctica | Per-capita measures NULL | 1 country |
| DQ09 | Zero-case day during an active period (probable missed reporting) | Flagged, not changed | 18,662 country-days (8.3%) |
| DQ10 | Catch-up spike after a missed day (reporting delay) | Flagged, not changed | 2,939 country-days |
| DQ11 | Deaths greater than cases (North Korea 300 days, Sudan 1, UK 1) | Flagged; CFR blank | 302 rows |
| INFO1 | First and last week are partial | is_complete_week = 0; weekly KPIs skip them | 2 weeks |

**Why the reverse running minimum?** If a country over-reports (cumulative 1,000 then 900), the true history cannot have been 1,000. Taking the minimum of all later values removes the spike and keeps the final total equal to the source. A forward running maximum would keep the spike and break the final total.

**Limitations.** Zero-report days rose from 1,057 (2020) to 11,358 (2022) as many countries moved to weekly reporting, so single days are unreliable in 2022-23: use the 7-day average or weekly view. Data is reported cases, not true infections.

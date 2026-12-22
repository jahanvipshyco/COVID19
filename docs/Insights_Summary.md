# Insights Summary (data as of 9 March 2023)
All numbers come from `reports/kpis.json` and `reports/query_results/`.

1. **Scale.** 197 countries reported 676,568,028 confirmed cases and 6,881,787 deaths: about 1.02 deaths per 100 reported cases globally (Q1, kpis.json).
2. **Hardest hit in absolute terms.** US 103.8M cases, India 44.7M, France 39.9M, Germany 38.2M, Brazil 37.1M. Brazil and Russia had the highest deaths per 100 cases in the top 10 (1.89 and 1.76).
3. **Per million tells a different story.** San Marino, Austria and Slovenia had the most cases per million (about 696K, 662K, 641K). India is 2nd in total but only 32,384 cases per million versus 315,063 for the US, so population adjusting matters (Q1, Q5). Peru had the highest deaths per million (6,658).
4. **Peaks.** The global 7-day average peaked at about 3.44 million cases/day on 24 Jan 2022 (Omicron). The US peaked at 806,963 on 15 Jan 2022; India's second (Delta) wave peaked at 391,232 on 8 May 2021 (Q4). January 2022 was the worst month: 90.5M cases, +253% over December (Q7).
5. **Deaths per 100 cases fell sharply.** 2.27 in 2020, 1.74 in 2021 and 0.33 in 2022 (Q9). Likely causes are vaccination, less severe variants and wider testing, but this data alone cannot prove the cause.
6. **Early-warning view.** In the latest complete week (27 Feb 2023), 7 countries were SURGING and 12 RISING; Brazil was +69% week over week (Q6). Running the alert rule for the week of 27 Dec 2021 flagged 74 countries (growth >= 50%, >= 1,000 cases), the start of the Omicron wave.
7. **Data reliability.** France revised cases down on 12 days (453,138 cases in total) and Spain has 489 zero-report days. 8.3% of country-days look like missed reporting, so daily peaks can be distorted.

## Recommendations
- Compare countries with 7-day averages and per-million rates, never raw daily counts.
- Treat the last weeks of any series as provisional: late corrections are common.
- Use week-over-week growth with a minimum case count as an early-warning signal.

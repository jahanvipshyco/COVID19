# GitHub steps (local-first, as in the workshop)
Repository name: `COVID19-Disease-Trend-Analysis-<YourEnrollmentNo>` (Public). Never share your GitHub password.
```
cd COVID19-Disease-Trend-Analysis-<YourEnrollmentNo>
git config --global user.name "Your Name"
git config --global user.email "you@example.edu"
git init
git add .
git commit -m "Initial commit: COVID-19 trend analysis pipeline"
git branch -M main
git remote add origin https://github.com/<your-username>/COVID19-Disease-Trend-Analysis-<YourEnrollmentNo>.git
git push -u origin main
```
Raw/clean CSVs and db/ are in `.gitignore` (large, reproducible by the scripts). Commit often: after cleaning, after SQL, after tests, after Power BI.

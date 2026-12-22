"""Step 1 - Download the public COVID-19 data (Johns Hopkins CSSE) into data/raw.

Source : https://github.com/CSSEGISandData/COVID-19  (CC BY 4.0, archived 10-Mar-2023)
Run    : python src/01_download_data.py
Why    : the raw files are never edited by hand; cleaning is done only in code (step 2).
"""
import sys, datetime, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
BASE = "https://raw.githubusercontent.com/CSSEGISandData/COVID-19/master/csse_covid_19_data"
FILES = {
    "time_series_covid19_confirmed_global.csv": f"{BASE}/csse_covid_19_time_series/time_series_covid19_confirmed_global.csv",
    "time_series_covid19_deaths_global.csv":    f"{BASE}/csse_covid_19_time_series/time_series_covid19_deaths_global.csv",
    "UID_ISO_FIPS_LookUp_Table.csv":            f"{BASE}/UID_ISO_FIPS_LookUp_Table.csv",  # population + ISO3 codes
}

def main(force=False):
    RAW.mkdir(parents=True, exist_ok=True)
    for name, url in FILES.items():
        target = RAW / name
        if target.exists() and not force:
            print(f"[skip] {name} already exists (use --force to re-download)")
            continue
        print(f"[get ] {name}")
        urllib.request.urlretrieve(url, target)
    (RAW / "SOURCE.txt").write_text(
        "Source: Johns Hopkins University CSSE COVID-19 Data Repository\n"
        "URL: https://github.com/CSSEGISandData/COVID-19\n"
        f"Downloaded on: {datetime.date.today()}\n"
        "Licence: CC BY 4.0 (data), please cite JHU CSSE.\n"
        "Note: JHU stopped updating on 10-Mar-2023; last data date is 09-Mar-2023.\n"
    )
    print("Done. Raw files are in data/raw/")

if __name__ == "__main__":
    main(force="--force" in sys.argv)

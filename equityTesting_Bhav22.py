import os
import requests
from datetime import datetime, timedelta

START = datetime(2024, 1, 1)
END = datetime(2025, 12, 31)

SAVE_DIR = r"D:\NSE_CM_Equity_Bhavcopy"
os.makedirs(SAVE_DIR, exist_ok=True)

# session with headers
session = requests.Session()
session.headers.update({
    "User-Agent": "Mozilla/5.0",
    "Referer": "https://www.nseindia.com"
})

current = START

while current <= END:

    # skip weekends
    if current.weekday() >= 5:
        print(f"⏩ Weekend {current.strftime('%d-%b-%Y')} – Skipping")
        current += timedelta(days=1)
        continue

    dd = current.strftime("%d")
    mmm = current.strftime("%b").upper()     # JAN, FEB, MAR
    yyyy = current.strftime("%Y")

    file_name = f"cm{dd}{mmm}{yyyy}bhav.csv.zip"
    url = f"https://archives.nseindia.com/content/historical/EQUITIES/{yyyy}/{mmm}/{file_name}"

    save_path = os.path.join(SAVE_DIR, file_name)

    print(f"\n📅 Fetching: {file_name}")
    print(f"🌐 URL: {url}")

    try:
        r = session.get(url, timeout=20)

        if r.status_code == 200:
            with open(save_path, "wb") as f:
                f.write(r.content)
            print(f"✅ Saved: {save_path}")
        else:
            print(f"❌ Not Found (HTTP {r.status_code})")

    except Exception as e:
        print(f"⚠ Error: {e}")

    current += timedelta(days=1)

print("\n🎉 Completed downloading NSE CM Bhavcopy 2021–2023")

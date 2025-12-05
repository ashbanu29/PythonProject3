import os
import time
import requests
from datetime import datetime, timedelta

# === CONFIGURATION ===
save_dir = r"D:\NSE_CM_Equity_Bhavcopy"  # Folder to save files
start_date = datetime(2016, 6, 1)
end_date = datetime(2016, 7, 7)

os.makedirs(save_dir, exist_ok=True)

# === NSE API Template (NEW) for EQUITY CM Bhavcopy ===
API_URL = (
    "https://www.nseindia.com/api/reports?"
    "archives=[{\"name\":\"CM - Bhavcopy(csv)\",\"type\":\"archives\","
    "\"category\":\"capital-market\",\"section\":\"equities\"}]"
    "&type=equities&mode=single&date={date}"
)

# === ARCHIVE URL (OLD historical data for CM Bhavcopy) ===
ARCHIVE_URL = (
    "https://archives.nseindia.com/content/historical/EQUITIES/"
    "{yyyy}/{mon}/cm{dd}{mon}{yyyy}bhav.csv.zip"
)

# === HEADERS ===
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
    "Accept-Encoding": "gzip, deflate, br",
    "Accept-Language": "en-US,en;q=0.9",
    "Referer": "https://www.nseindia.com/all-reports",
}

session = requests.Session()
session.headers.update(headers)

# Load cookies once (important)
try:
    session.get("https://www.nseindia.com", timeout=10)
except Exception:
    pass

current_date = start_date

while current_date <= end_date:
    date_str = current_date.strftime("%d-%b-%Y")
    yyyy = current_date.strftime("%Y")
    mon = current_date.strftime("%b").upper()
    dd = current_date.strftime("%d")

    print(f"\n📅 Fetching for: {date_str}")

    # Skip Saturday(5) + Sunday(6)
    if current_date.weekday() >= 5:
        print("⏩ Weekend — Skipping")
        current_date += timedelta(days=1)
        continue

    try:
        # ===== OLD DATA (Archive download) up to 2015 =====
        if current_date.year <= 2015:
            file_url = ARCHIVE_URL.format(yyyy=yyyy, mon=mon, dd=dd)
            file_name = os.path.basename(file_url)
            save_path = os.path.join(save_dir, file_name)

            print(f"⬇️ Archive Download: {file_url}")
            r = session.get(file_url, timeout=15)

            if r.status_code == 200:
                with open(save_path, "wb") as f:
                    f.write(r.content)
                print(f"✅ Saved: {save_path}")
            else:
                print(f"❌ Archive file not found (HTTP {r.status_code})")

        # ===== NEW DATA (NSE API) after 2015 =====
        else:
            api_url = API_URL.format(date=date_str)
            resp = session.get(api_url, timeout=15)

            if resp.status_code != 200 or not resp.text.strip().startswith("{"):
                print(f"❌ Invalid API response (HTTP {resp.status_code})")
                current_date += timedelta(days=1)
                continue

            data = resp.json()

            download_link = None
            if "data" in data and isinstance(data["data"], list) and data["data"]:
                download_link = data["data"][0].get("path")

            if not download_link:
                print("⚠️ API returned no download link")
                current_date += timedelta(days=1)
                continue

            # Fix relative URLs
            if download_link.startswith("/"):
                download_link = "https://www.nseindia.com" + download_link

            file_name = os.path.basename(download_link)
            save_path = os.path.join(save_dir, file_name)

            print(f"⬇️ API Download: {download_link}")
            file_resp = session.get(download_link, timeout=30)

            if file_resp.status_code == 200:
                with open(save_path, "wb") as f:
                    f.write(file_resp.content)
                print(f"✅ Saved: {save_path}")
            else:
                print(f"❌ Failed to download file (HTTP {file_resp.status_code})")

    except Exception as e:
        print(f"⚠️ Error on {date_str}: {e}")

    time.sleep(1)  # Be polite
    current_date += timedelta(days=1)

print("\n🎉 Done! All CM Equity Bhavcopy files downloaded.")

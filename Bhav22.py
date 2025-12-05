import os
import time
import requests
from datetime import datetime, timedelta

# === CONFIGURATION ===
save_dir = r"D:\NSE_Bhavcopy2011to16"     # Folder to save files
start_date = datetime(2011, 1, 1)  # Change as needed
end_date = datetime(2017, 1, 1)   # Change as needed

os.makedirs(save_dir, exist_ok=True)

# --- NSE API Template (for recent data) ---
API_URL = (
    "https://www.nseindia.com/api/reports?"
    "archives=[{\"name\":\"F&O - Bhavcopy(csv)\",\"type\":\"archives\","
    "\"category\":\"derivatives\",\"section\":\"equity\"}]"
    "&type=equity&mode=single&date={date}"
)

# --- Archive URL Template (for older data) ---
ARCHIVE_URL = (
    "https://archives.nseindia.com/content/historical/DERIVATIVES/"
    "{yyyy}/{mon}/fo{dd}{mon}{yyyy}bhav.csv.zip"
)

# --- Common Headers ---
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
    "Accept-Encoding": "gzip, deflate, br",
    "Accept-Language": "en-US,en;q=0.9",
    "Referer": "https://www.nseindia.com/all-reports",
}

session = requests.Session()
session.headers.update(headers)

# Load cookies once (important for API)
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

    print(f"\n📅 Fetching for date: {date_str}")

    # --- For weekends, skip ---
    if current_date.weekday() >= 5:
        print("⏩ Weekend, skipping...")
        current_date += timedelta(days=1)
        continue

    try:
        # ======= OLD DATA (archive method) =======
        if current_date.year <= 2015:
            file_url = ARCHIVE_URL.format(yyyy=yyyy, mon=mon, dd=dd)
            file_name = os.path.basename(file_url)
            save_path = os.path.join(save_dir, file_name)

            print(f"⬇️ Downloading from archive: {file_url}")
            r = session.get(file_url, timeout=15)
            if r.status_code == 200:
                with open(save_path, "wb") as f:
                    f.write(r.content)
                print(f"✅ Saved: {save_path}")
            else:
                print(f"❌ File not found (HTTP {r.status_code})")

        # ======= NEW DATA (API method) =======
        else:
            api_url = API_URL.format(date=date_str)
            resp = session.get(api_url, timeout=15)

            # Validate JSON response
            if resp.status_code != 200 or not resp.text.strip().startswith("{"):
                print(f"❌ Invalid response (status {resp.status_code})")
                current_date += timedelta(days=1)
                continue

            data = resp.json()
            download_link = None

            if "data" in data and isinstance(data["data"], list) and data["data"]:
                download_link = data["data"][0].get("path", None)

            if not download_link:
                print("⚠️ No file link found in API response")
                current_date += timedelta(days=1)
                continue

            if download_link.startswith("/"):
                download_link = "https://www.nseindia.com" + download_link

            file_name = os.path.basename(download_link)
            save_path = os.path.join(save_dir, file_name)

            print(f"⬇️ Downloading from API: {download_link}")
            file_resp = session.get(download_link, timeout=30)
            if file_resp.status_code == 200:
                with open(save_path, "wb") as f:
                    f.write(file_resp.content)
                print(f"✅ Saved: {save_path}")
            else:
                print(f"❌ Failed to download file (HTTP {file_resp.status_code})")

    except Exception as e:
        print(f"⚠️ Error on {date_str}: {e}")

    # Be polite to NSE servers
    time.sleep(1)
    current_date += timedelta(days=1)

print("\n🎉 Done! All available Bhavcopy files downloaded.")

import os
import requests
import time
from datetime import datetime, timedelta

# === CONFIG ===
save_dir = r"D:\NSE_Bhavcopy1"   # Folder to save files
start_date = datetime(2002, 1, 1)
end_date = datetime(2002, 1, 7)
os.makedirs(save_dir,exist_ok=True)

# NSE API base URL (encoded JSON param inside)
API_URL = (
    "https://www.nseindia.com/api/reports?"
    "archives=%5B%7B%22name%22%3A%22F%26O%20-%20Bhavcopy(csv)%22%2C"
    "%22type%22%3A%22archives%22%2C%22category%22%3A%22derivatives%22%2C"
    "%22section%22%3A%22equity%22%7D%5D"
    "&type=equity&mode=single&date={date}"
)

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
    "Accept-Encoding": "gzip, deflate, br",
    "Accept-Language": "en-US,en;q=0.9",
    "Referer": "https://www.nseindia.com/all-reports",
}

session = requests.Session()
session.headers.update(headers)

current_date = start_date

while current_date <= end_date:
    date_str = current_date.strftime("%d-%b-%Y")  # e.g. 02-Jan-2001
    url = API_URL.format(date=date_str)
    print(f"Fetching for date: {date_str}")

    try:
        resp = session.get(url, timeout=15)
        if resp.status_code != 200:
            print(f"❌ Failed for {date_str} - HTTP {resp.status_code}")
            current_date += timedelta(days=1)
            continue

        data = resp.json()
        # Extract download link
        download_link = None
        if "data" in data and isinstance(data["data"], list) and data["data"]:
            download_link = data["data"][0].get("path", None)

        if not download_link:
            print(f"⚠️ No download link found for {date_str}")
            current_date += timedelta(days=1)
            continue

        # Complete URL if partial
        if download_link.startswith("/"):
            download_link = "https://www.nseindia.com" + download_link

        file_name = os.path.basename(download_link)
        save_path = os.path.join(save_dir, file_name)

        print(f"⬇️  Downloading {download_link}")
        file_resp = session.get(download_link, timeout=30)

        if file_resp.status_code == 200:
            with open(save_path, "wb") as f:
                f.write(file_resp.content)
            print(f"✅ Saved: {save_path}")
        else:
            print(f"❌ Download failed ({file_resp.status_code}) for {date_str}")

    except Exception as e:
        print(f"⚠️ Error on {date_str}: {e}")

    # Add small delay between requests (avoid blocking)
    time.sleep(1)
    current_date += timedelta(days=1)

import os
import requests
from datetime import datetime, timedelta

# === CONFIGURATION ===
save_dir = r"D:\NSE_Bhavcopy"   # Folder to save files
start_date = datetime(2017, 1, 2)
end_date = datetime(2024, 6, 7)

# Create folder if it doesn't exist
os.makedirs(save_dir, exist_ok=True)

# Loop through each date
current_date = start_date
while current_date <= end_date:
    yyyy = current_date.strftime("%Y")
    mon = current_date.strftime("%b").upper()
    dd = current_date.strftime("%d")
    date_str = current_date.strftime("%d%b%Y").upper()

    file_name = f"fo{date_str}bhav.csv.zip"
    url = f"https://archives.nseindia.com/content/historical/DERIVATIVES/{yyyy}/{mon}/{file_name}"
    save_path = os.path.join(save_dir, file_name)

    print(f"Downloading {url} ...")

    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        r = requests.get(url, headers=headers, timeout=10)

        if r.status_code == 200:
            with open(save_path, "wb") as f:
                f.write(r.content)
            print(f"✅ Saved: {save_path}")
        else:
            print(f"❌ No file for {date_str} (status {r.status_code})")

    except Exception as e:
        print(f"⚠️ Error for {date_str}: {e}")

    current_date += timedelta(days=1)

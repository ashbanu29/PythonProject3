import requests
from datetime import datetime, timedelta

# ------------------------
# CONFIGURATION
# ------------------------
START_DATE = "01-Jan-2022"
END_DATE = "31-Jan-2022"

OUTPUT_FOLDER = "bhavcopy_2022_jan/"   # Create folder in your project

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Referer": "https://www.nseindia.com/all-reports",
}

# Base URL (clean, readable)
URL_TEMPLATE = (
    "https://www.nseindia.com/api/reports?"
    "archives=[{'name':'CM - Bhavcopy(csv)','type':'archives','category':'capital-market','section':'equities'}]"
    "&date={date}&type=equities&mode=single"
)


# ------------------------
# MAIN DOWNLOAD FUNCTION
# ------------------------
def download_bhavcopy(start, end):
    start_dt = datetime.strptime(start, "%d-%b-%Y")
    end_dt = datetime.strptime(end, "%d-%b-%Y")

    session = requests.Session()
    home = session.get("https://www.nseindia.com", headers=HEADERS)  # to set cookies

    current = start_dt
    while current <= end_dt:
        date_str = current.strftime("%d-%b-%Y")
        print(f"\n📌 Fetching for {date_str} ...")

        url = URL_TEMPLATE.format(date=date_str)

        try:
            response = session.get(url, headers=HEADERS)

            if response.status_code != 200:
                print(f"❌ HTTP {response.status_code} for {date_str}")
            else:
                data = response.json()

                if "data" not in data or "csv" not in data["data"][0]:
                    print(f"⚠️ No CSV found for {date_str}")
                else:
                    csv_url = data["data"][0]["csv"]

                    # Now download actual CSV file
                    csv_response = session.get(csv_url, headers=HEADERS)

                    if csv_response.status_code == 200:
                        file_path = OUTPUT_FOLDER + f"CM_BHAVCOPY_{date_str}.csv"
                        with open(file_path, "wb") as f:
                            f.write(csv_response.content)

                        print(f"✅ Saved: {file_path}")
                    else:
                        print(f"❌ CSV Download failed for {date_str}")

        except Exception as e:
            print(f"⚠️ Error on {date_str}: {e}")

        current += timedelta(days=1)


# ------------------------
# RUN
# ------------------------
if __name__ == "__main__":
    import os
    if not os.path.exists(OUTPUT_FOLDER):
        os.makedirs(OUTPUT_FOLDER)

    download_bhavcopy(START_DATE, END_DATE)

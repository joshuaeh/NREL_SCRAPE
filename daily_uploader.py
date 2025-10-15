import os
import csv
import requests
from datetime import datetime

# === CONFIG ===
ROOT_DIR = "/media/volume/NREL-Scraper-Data/data"
CSV_PATH = "/home/exouser/dataverse_uploads/images_metadata.csv"
DATAVERSE_URL = "https://dataverse.tdl.org"
DATASET_DOI = "doi:10.18738/T8/FYEVFD"
API_TOKEN = # == API TOKEN IS OMITTED ==                           
BASE_URL = "http://149.165.173.137"

def build_csv():
    """scan folders + build csvs"""
    rows = []
    for dirpath, _, filenames in os.walk(ROOT_DIR):
        for fname in filenames:
            if not fname.lower().endswith((".jpg", ".jpeg", ".png")):
                continue

            full_path = os.path.join(dirpath, fname)
            timestamp = datetime.fromtimestamp(os.path.getmtime(full_path)).isoformat()

            relative_path = os.path.relpath(full_path, "/media/volume")
            public_url = f"{BASE_URL}/{relative_path}"

            rows.append([timestamp, full_path, fname, public_url])

    today = datetime.now().strftime("%Y-%m-%d")
    backup_path = CSV_PATH.replace(".csv", f"_{today}.csv")

    os.makedirs(os.path.dirname(CSV_PATH), exist_ok=True)
    with open(CSV_PATH, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["timestamp", "file_path", "filename", "public_url"])
        writer.writerows(rows)

    #backup copy
    with open(backup_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["timestamp", "file_path", "filename", "public_url"])
        writer.writerows(rows)

    print(f"CSV built with {len(rows)} entries")
    print(f"Saved main file: {CSV_PATH}")
    print(f"BAckup file: {backup_path}")
    return CSV_PATH

def delete_old_csvs():
    """delete ALL previously uploaded CSV files"""
    print("Checking for old CSV files to delete...")
    headers = {"X-Dataverse-key": API_TOKEN}
    url = f"{DATAVERSE_URL}/api/datasets/:persistentId?persistentId={DATASET_DOI}"
    r = requests.get(url, headers=headers)
    if r.status_code != 200:
        print(f"Could not fetch dataset info: {r.status_code}")
        return

    data = r.json()
    files = data.get("data", {}).get("latestVersion", {}).get("files", [])
    for fmeta in files:
        label = fmeta.get("dataFile", {}).get("filename", "")
        if label.endswith(".csv"):
            file_id = fmeta["dataFile"]["id"]
            del_url = f"{DATAVERSE_URL}/api/files/{file_id}"
            del_resp = requests.delete(del_url, headers=headers)
            if del_resp.status_code == 200:
                print(f"deleted prev CSV: {label}")
            else:
                print(f"Failed to delete {label}: {del_resp.status_code}")

def upload_csv(csv_path):
    """upload new csv (backup still chilling)"""
    print("Uploading new CSV...")
    url = f"{DATAVERSE_URL}/api/datasets/:persistentId/add?persistentId={DATASET_DOI}"
    headers = {"X-Dataverse-key": API_TOKEN}
    with open(csv_path, "rb") as f:
        resp = requests.post(url, headers=headers, files={"file": (os.path.basename(csv_path), f)})
    if resp.status_code == 200:
        print(f"Uploaded {os.path.basename(csv_path)} successfully!")
    else:
        print(f"Upload failed: {resp.status_code}")
        print(resp.text)



if __name__ == "__main__":
    csv_path = build_csv()
    delete_old_csvs()
    upload_csv(csv_path)
    print("Dataset Updated!")

"""Script to query the real-time NREL ASI-16 image with try/except"""
import datetime
import hashlib
import os
from zoneinfo import ZoneInfo  #replace pytz
import requests
import time

image_url = "https://midcdmz.nrel.gov/data/rt/srrlasi.jpg"
no_picture_md5_hash = "604c77fd179dd033f129c4397a8095eb"

def wait_until_next_minute(seconds=0):
    current_time = datetime.datetime.now()
    next_minute = current_time + datetime.timedelta(minutes=1)
    next_minute = next_minute.replace(second=seconds, microsecond=0)
    sleep_seconds = (next_minute - current_time).total_seconds()
    if sleep_seconds > 0:
        time.sleep(sleep_seconds)

def get_and_save_image(out_dir):
    previous_hash = None
    
    while True:
        try:
            response = requests.get(image_url, timeout=10)
            current_hash = hashlib.md5(response.content).hexdigest()

            if current_hash != no_picture_md5_hash:
                # timestamp for file
                current_time_mst = datetime.datetime.now(ZoneInfo("America/Denver"))  # <- zoneinfo
                current_time_mst = current_time_mst - datetime.timedelta(minutes=1)
                current_time_mst = current_time_mst.replace(second=33, microsecond=0)
                
                filepath = os.path.join(
                    out_dir, 
                    current_time_mst.strftime("%Y"), 
                    current_time_mst.strftime("%m"), 
                    current_time_mst.strftime("%d"), 
                    current_time_mst.strftime("%Y%m%d-%H%M%S.jpg")
                )

                if previous_hash != current_hash:
                    os.makedirs(os.path.dirname(filepath), exist_ok=True)
                    with open(filepath, "wb") as file:
                        file.write(response.content)
                    previous_hash = current_hash
                    
                    wait_until_next_minute(seconds=10)
                else:
                    time.sleep(10)
            else:
                time.sleep(10)

        except requests.RequestException as e:
            print("Network error:", e)
            time.sleep(10)

if __name__ == "__main__":
    get_and_save_image("data")

import os
import requests
import hashlib
import datetime
import pytz

image_url = "https://midcdmz.nrel.gov/data/rt/srrlasi.jpg"
no_picture_md5_hash = "604c77fd179dd033f129c4397a8095eb"
out_dir = "data"

response = requests.get(image_url)
current_hash = hashlib.md5(response.content).hexdigest()

if current_hash != no_picture_md5_hash:
    current_time_mst = datetime.datetime.now(pytz.timezone('US/Mountain'))
    current_time_mst = current_time_mst.replace(second=33, microsecond=0)
    filepath = os.path.join(
        out_dir,
        current_time_mst.strftime("%Y"),
        current_time_mst.strftime("%m"),
        current_time_mst.strftime("%d"),
        current_time_mst.strftime("%Y%m%d-%H%M%S.jpg")
    )
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, "wb") as f:
        f.write(response.content)
    print("Saved image:", filepath)
else:
    print("Got placeholder image")


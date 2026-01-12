#!/usr/bin/env python3
import requests
import time
from datetime import datetime

# InfluxDB client imports
from influxdb_client import InfluxDBClient, Point, WritePrecision
from influxdb_client.client.write_api import SYNCHRONOUS

# ------------------------------
# CONFIG (your values!)
# ------------------------------
INFLUX_URL = "http://10.0.30.1:8086"
INFLUX_TOKEN = ""
INFLUX_ORG = "speedtest"
INFLUX_BUCKET = "speedtest"

TEST_URL = "https://github.com/facebook/infer/releases/download/v1.2.0/infer-linux-x86_64-v1.2.0.tar.xz"


# ------------------------------
# Measure download speed
# ------------------------------
def measure_http_download_speed(url, max_duration=60):
    print(f"Starting download: {url}")

    start_time = time.time()
    response = requests.get(url, stream=True)
    total_bytes = 0
    chunk_size = 1024 * 64  # 64 KB

    for chunk in response.iter_content(chunk_size=chunk_size):
        current_time = time.time()
        elapsed = current_time - start_time
        if elapsed >= max_duration:
            print(f"Time limit reached: {elapsed:.2f} seconds — stopping download.")
            break

        if chunk:
            total_bytes += len(chunk)

    end_time = time.time()
    duration = end_time - start_time

    if duration == 0:
        return 0.0

    mbps = (total_bytes * 8) / 1_000_000 / duration
    print(f"Downloaded {total_bytes/1_000_000:.2f} MB in {duration:.2f} sec → {mbps:.2f} Mbps")

    return mbps

# ------------------------------
# Init InfluxDB
# ------------------------------
client = InfluxDBClient(
    url=INFLUX_URL,
    token=INFLUX_TOKEN,
    org=INFLUX_ORG
)
write_api = client.write_api(write_options=SYNCHRONOUS)


# ------------------------------
# Run test + write result
# ------------------------------
download_mbps = measure_http_download_speed(TEST_URL)
time_point = datetime.utcnow()
server_name = "github-cppcheck"

point = (
    Point("speedtest")
    .tag("server_name", server_name)
    .field("download_mbps", download_mbps)
    .time(time_point, WritePrecision.NS)
)

write_api.write(bucket=INFLUX_BUCKET, record=point)

print("HTTP download speed written to InfluxDB")

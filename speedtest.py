#!/usr/bin/env python3
import subprocess
import json
from datetime import datetime
from influxdb_client import InfluxDBClient, Point, WritePrecision
from influxdb_client.client.write_api import SYNCHRONOUS
# ------------------------------
# CONFIG
# ------------------------------
INFLUX_URL = "http://10.0.30.1:8086"
INFLUX_TOKEN = ""
INFLUX_ORG = "speedtest"
INFLUX_BUCKET = "speedtest"

servers = [
31717,
31271,
26895,
71879,
28951,
22794,
7842,
36406
]

# ------------------------------
# InfluxDB
# ------------------------------
client = InfluxDBClient(
    url=INFLUX_URL,
    token=INFLUX_TOKEN,
    org=INFLUX_ORG
)
write_api = client.write_api(write_options=SYNCHRONOUS)


# ------------------------------
# Helper for bps → Mbps conversion
# ------------------------------
def to_mbps(bps):
    return (bps * 8) / 1_000_000.0

time = datetime.utcnow()

# ------------------------------
# Main loop
# ------------------------------
for server_id in servers:
    print(f"Running speedtest with server {server_id}...")

    # Run speedtest in JSON mode
    proc = subprocess.run(
        ["speedtest", "-s", str(server_id), "-f", "json", "-p", "no"],
        capture_output=True,
        text=True
    )

    if proc.returncode != 0:
        print(f"Speedtest failed for server {server_id}")
        print(proc.stderr)
        continue

    try:
        result = json.loads(proc.stdout)
    except json.JSONDecodeError:
        print(f"Invalid JSON for server {server_id}")
        print(proc.stdout)
        continue

    # Extract metrics
    download_mbps = to_mbps(result["download"]["bandwidth"])
    upload_mbps   = to_mbps(result["upload"]["bandwidth"])
    latency_ms    = result["ping"]["latency"]
    jitter_ms     = result["ping"]["jitter"]

    # packet_loss: always float
    raw_packet_loss = result.get("packetLoss", 0.0)
    packet_loss = float(raw_packet_loss) if raw_packet_loss is not None else 0.0

    server_name = result["server"].get("name", "unknown")

    print(f"DL: {download_mbps:.2f} Mbps, UL: {upload_mbps:.2f} Mbps")

    # Write to InfluxDB
    point = (
        Point("speedtest")
        .tag("server_name", server_name)
        .field("download_mbps", download_mbps)
        .field("upload_mbps", upload_mbps)
        .field("latency_ms", latency_ms)
        .field("jitter_ms", jitter_ms)
        .field("packet_loss", packet_loss)
        .time(time, WritePrecision.NS)
    )

    write_api.write(bucket=INFLUX_BUCKET, record=point)
    print(f"Written to InfluxDB for server {server_id}\n")

print("All speedtests complete.")

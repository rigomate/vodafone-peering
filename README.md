# Speedtest to InfluxDB

This repository contains Python scripts that measure internet performance and store the results in InfluxDB for long-term monitoring and visualization (for example with Grafana).

The project is intended to run on Linux systems, including Raspberry Pi, using a Python virtual environment.

---

## Overview

The repository provides two different types of speed tests:

1. Speed tests using the Ookla Speedtest CLI against fixed servers
2. A real-world HTTP download speed test using a large file hosted on GitHub

All measured values are written to InfluxDB with timestamps, making them suitable for historical analysis.

---

## Scripts

### speedtest.py

Uses the Ookla Speedtest CLI in JSON mode and runs tests against a predefined list of server IDs.

For each server, the following metrics are collected and written to InfluxDB:

- Download speed in Mbps
- Upload speed in Mbps
- Latency in milliseconds
- Jitter in milliseconds
- Packet loss in percent
- Server name as a tag

Each server result is stored as a separate measurement point.

---

### speedtest-github.py

Measures HTTP download speed by downloading a large file from GitHub for a limited amount of time.

The following metric is written to InfluxDB:

- Download speed in Mbps

This test reflects real-world download performance against a CDN-backed host.

---

### runtests.sh

A helper shell script that prepares the Python environment and runs both speed tests.

It performs the following steps:

1. Creates a Python virtual environment if it does not exist
2. Activates the virtual environment
3. Installs Python dependencies from requirements.txt
4. Executes both speedtest scripts

---

## Requirements

### System Requirements

- Linux system (tested on Raspberry Pi)
- Python 3.8 or newer
- Ookla Speedtest CLI (`speedtest` command must be available in PATH)
- Access to an InfluxDB 2.x instance

### Python Dependencies

The following Python packages are required and listed in `requirements.txt`:

- influxdb-client
- requests

---

## Configuration

Both Python scripts contain a configuration section at the top.

You must adjust the following values before running the scripts:

- InfluxDB URL
- InfluxDB token
- InfluxDB organization
- InfluxDB bucket

In `speedtest.py`, you can also configure the list of Speedtest server IDs.

In `speedtest-github.py`, you can change the test download URL if needed.



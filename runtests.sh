#!/usr/bin/env bash
set -e

VENV_DIR="venv"
REQUIREMENTS="requirements.txt"

# Create venv if it does not exist
if [ ! -d "$VENV_DIR" ]; then
    python3 -m venv "$VENV_DIR"
fi

# Activate venv
source "$VENV_DIR/bin/activate"

# Upgrade pip (optional but recommended)
pip install --upgrade pip

# Install dependencies
pip install -r "$REQUIREMENTS"

# Run the script
python speedtest.py
python speedtest-github.py

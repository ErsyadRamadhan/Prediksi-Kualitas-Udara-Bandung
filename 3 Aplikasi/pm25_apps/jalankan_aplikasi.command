#!/bin/bash
# Klik dua kali untuk menjalankan dashboard. Tekan Ctrl+C untuk berhenti.
cd "$(dirname "$0")"
PY=$(command -v python3.11 || command -v python3.12 || command -v python3)
if [ ! -d .venv ]; then
  echo "Menyiapkan lingkungan Python (sekali saja)..."
  "$PY" -m venv .venv && ./.venv/bin/pip install -q --upgrade pip && ./.venv/bin/pip install -q -r requirements.txt
fi
echo "Menjalankan dashboard di http://localhost:8501 ..."
(sleep 5; open "http://localhost:8501") &
./.venv/bin/streamlit run app.py --server.headless true --server.port 8501 --browser.gatherUsageStats false

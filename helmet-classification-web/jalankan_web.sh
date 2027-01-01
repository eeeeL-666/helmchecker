#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"

echo "========================================================"
echo "  HelmCheck - Klasifikasi Ketepatan Penggunaan Helm"
echo "========================================================"
echo

if ! command -v python3 >/dev/null 2>&1; then
  echo "[ERROR] python3 belum terpasang di komputer ini."
  exit 1
fi

if [ ! -d ".venv" ]; then
  echo "[1/3] Menyiapkan environment Python (.venv)..."
  python3 -m venv .venv
fi

# shellcheck disable=SC1091
source .venv/bin/activate

echo "[2/3] Memeriksa & memasang dependensi..."
pip install --upgrade pip >/dev/null
pip install -r requirements.txt

echo "[3/3] Menjalankan server website di http://127.0.0.1:8000 ..."
echo "Tekan Ctrl+C untuk menghentikan server."
echo
if command -v open >/dev/null 2>&1; then
  (sleep 2 && open "http://127.0.0.1:8000") &
elif command -v xdg-open >/dev/null 2>&1; then
  (sleep 2 && xdg-open "http://127.0.0.1:8000") &
fi

exec uvicorn backend.main:app --reload --port 8000

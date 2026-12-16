---
name: pm25-app-workflow
description: >-
  Runbook untuk menjalankan, memverifikasi, dan melatih ulang aplikasi Dashboard Peringatan Dini PM2.5 Kota Bandung
  (Streamlit + 3-seed LSTM ensemble). Gunakan saat user meminta menjalankan dashboard, debugging app.py,
  memperbarui data, atau melatih ulang model di folder 3 Aplikasi/pm25_apps.
---

# PM2.5 Bandung App & Model Workflow

Semua perintah di bawah dijalankan dari direktori aplikasi:
`3 Aplikasi/pm25_apps`

## 1. Menyiapkan Lingkungan Python (Windows PowerShell)

Cek apakah `.venv` sudah tersedia:
```powershell
Set-Location "3 Aplikasi\pm25_apps"
Test-Path ".venv\Scripts\python.exe"
```

Jika belum ada, buat virtual environment (prioritas Python 3.11 / 3.12 untuk kompatibilitas TensorFlow >= 2.16):
```powershell
py -3.11 -m venv .venv
if (-not $?) { py -3.12 -m venv .venv }
if (-not $?) { python -m venv .venv }
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## 2. Menjalankan Dashboard Streamlit

Jalankan secara headless pada port `8501`:
```powershell
Set-Location "3 Aplikasi\pm25_apps"
.\.venv\Scripts\python.exe -m streamlit run app.py --server.headless true --server.port 8501 --browser.gatherUsageStats false
```

### Verifikasi Dashboard
1. Pastikan aplikasi terbuka di `http://localhost:8501` tanpa traceback Python.
2. Cek apakah status **Aman/Bahaya**, 4 kartu saran, profil per jam, grafik 14 hari terakhir, dan peta titik pantau tampil rapi.
3. Cek perilaku tombol **"Lihat contoh"** (dialog peringatan pop-up) dan fallback arsip lokal jika API Open-Meteo tidak dapat dijangkau.

## 3. Melatih Ulang Model LSTM (3-Seed Ensemble)

Gunakan saat `praproses.py`, dataset `data/pm25_bandung_per_jam_2022-2026.csv`, atau arsitektur/hiperparameter LSTM diubah:
```powershell
Set-Location "3 Aplikasi\pm25_apps"
.\.venv\Scripts\python.exe latih_model.py
```

### Verifikasi Setelah Pelatihan
1. Pastikan 4 file di `model/` terbarui:
   - `model/lstm_seed1.keras`
   - `model/lstm_seed2.keras`
   - `model/lstm_seed3.keras`
   - `model/info_model.json`
2. Periksa isi `model/info_model.json`: pastikan `lookback`, `seeds`, `min_train`, `max_train`, `mae_uji`, dan `rmse_uji` valid.
3. Jika `mae_uji` / `rmse_uji` berubah dari baseline (`MAE 10.62`, `RMSE 13.26`), informasikan kepada pengguna agar `2 Notebook dan Dataset/` serta `1 Laporan dan Slide/` dapat disinkronkan bila diperlukan.

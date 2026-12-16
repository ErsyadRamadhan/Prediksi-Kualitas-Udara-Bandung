---
description: Aturan kerja, arsitektur, dan invariansi proyek Prediksi PM2.5 Kota Bandung (IF-11 Kelompok 4, UNIKOM).
---

# Proyek PM2.5 Kota Bandung — IF-11 Kelompok 4

## Peta Folder
- `1 Laporan dan Slide/` — Laporan PSD (DOCX/PDF), Ringkasan Sistem & Panduan Demo, Slide Presentasi (PPTX/PDF).
- `2 Notebook dan Dataset/` — Notebook utama (`pm25_bandung.ipynb`), dataset mentah per jam (`pm25_bandung_per_jam_2022-2026.csv`), dan `hasil (data sudah diproses)/` (9 CSV).
- `3 Aplikasi/pm25_apps/` — Aplikasi Streamlit (`app.py`), modul praproses (`praproses.py`), skrip latih ulang (`latih_model.py`), artefak model (`model/`), salinan data (`data/`), dan aset (`assets/`).
- `4 Bahan Belajar Tim/` — Materi pembelajaran & persiapan tanya jawab bimbingan tim.

## Konvensi Bahasa & Format
- Gunakan **Bahasa Indonesia** untuk teks UI, docstring, komentar kode, penamaan variabel/fungsi domain (`bersihkan_per_jam`, `ke_harian`, `ramal_h1`, `tgl_id`), serta dokumentasi.
- Pertahankan format angka Indonesia di UI (koma sebagai pemisah desimal via `f1()`, tanggal via `tgl_id()`).
- Teks UI ditujukan untuk masyarakat umum: singkat, jelas, dan hindari jargon teknis ML yang tidak perlu.

## Invariansi Data & Model (Jangan Diubah Tanpa Alasan Eksplisit)
- **Single Source of Truth Praproses (`3 Aplikasi/pm25_apps/praproses.py`)**:
  - Rentang anomali `ANOMALI = ("2022-12-13 19:00", "2022-12-16 06:00")` wajib dikosongkan (`NaN`) lalu diinterpolasi berbasis waktu (`interpolate(method="time").ffill().bfill()`).
  - Agregasi harian (`ke_harian`) hanya menyertakan hari dengan **24 jam lengkap** (`jumlah == 24`).
- **Anti Data Leakage & Split Kronologis**:
  - Train: `2022-08-05` s.d. `2024-12-31` | Validasi: `2025-01-01` s.d. `2025-05-31` | Uji: `2025-06-01` s.d. `2026-02-18`.
  - Normalisasi Min-Max (`min_train`, `max_train`) **wajib** dihitung hanya dari data latih (`train`) dan disimpan di `model/info_model.json`. Jangan pernah mem-fit scaler pada keseluruhan seri.
- **Arsitektur Ensemble**:
  - 3-seed LSTM (`seeds = [1, 2, 3]`, `lookback = 14`, `LSTM(64) -> Dropout(0.2) -> Dense(1)`), disimpan sebagai `model/lstm_seed1..3.keras`.
  - Inferensi `app.py` membaca `lookback`, `seeds`, `min_train`, `max_train` langsung dari `model/info_model.json`.
- **Baku Mutu & Lokasi**:
  - Ambang batas `BATAS_PP = 55` µg/m³ (PP No. 22/2021 Lampiran VII, 24 jam): `<= 55` = `Aman`, `> 55` = `Bahaya`.
  - Koordinat titik pantau: `LAT = -6.9175, LON = 107.6191` (Kebon Pisang, Kec. Sumur Bandung), zona waktu `Asia/Jakarta` (WIB).

## Aturan Aplikasi & Sinkronisasi
- **Desain Single-Page**: Dashboard tidak memakai sidebar (header, toolbar, dan sidebar disembunyikan via CSS di `app.py`).
- **Resiliensi Offline**: Pengambilan data live dari Open-Meteo (`data_terbaru()`) wajib memiliki fallback aman ke arsip lokal `data/pm25_bandung_per_jam_2022-2026.csv`.
- **Sinkronisasi Artefak**: Jika dataset, praproses, atau model diubah/dilatih ulang, pastikan konsistensi antara `2 Notebook dan Dataset/`, `3 Aplikasi/pm25_apps/data/`, dan `3 Aplikasi/pm25_apps/model/info_model.json` (serta beri tahu pengguna jika angka metrik MAE/RMSE berubah terhadap laporan di `1 Laporan dan Slide/`).

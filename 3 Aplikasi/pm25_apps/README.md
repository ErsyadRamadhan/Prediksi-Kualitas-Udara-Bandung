# Dashboard Peringatan Dini PM2.5 Kota Bandung

Aplikasi Streamlit untuk perkiraan PM2.5 harian Kota Bandung satu hari ke depan dengan model LSTM. Isinya satu halaman tanpa menu samping: bar atas (nama aplikasi, jam WIB, tombol peringatan), status Aman atau Bahaya, 4 saran bergambar (masker, keluar rumah, jendela, kelompok rentan), udara per jam, grafik 2 minggu terakhir, dan peta lokasi titik pantau (Kebon Pisang, Kec. Sumur Bandung, sekitar 1,2 km dari Balai Kota dan 1,7 km dari Gedung Sate). Sumber data ditautkan di bagian paling bawah. Peringatan pop-up muncul saat perkiraan berstatus Bahaya.

## Cara menjalankan
- Mac: klik dua kali `jalankan_aplikasi.command`
- Windows: klik dua kali `jalankan_aplikasi.bat`

Pertama kali dijalankan, pustaka Python dipasang dulu (5 sampai 10 menit, butuh internet). Setelah itu dashboard terbuka di http://localhost:8501.

## Lewat Visual Studio Code
1. File, Open Folder, pilih folder `pm25_apps`.
2. Terminal, New Terminal.
3. Jalankan:
```bash
source .venv/bin/activate      # Windows: .venv\Scripts\activate
streamlit run app.py
```
4. Berhenti dengan Ctrl+C di terminal.

## Isi folder
| File | Isi |
|---|---|
| `app.py` | Kode dashboard |
| `praproses.py` | Pembersihan data dan rata-rata harian |
| `latih_model.py` | Melatih ulang model LSTM |
| `model/` | Model LSTM (3 seed) dan `info_model.json` |
| `data/` | Dataset PM2.5 per jam dan hasil analisis |
| `assets/` | Logo |
| `requirements.txt` | Daftar pustaka Python |

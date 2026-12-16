"""Pembersihan data per jam dan rata-rata harian."""
import numpy as np
import pandas as pd

ANOMALI = ("2022-12-13 19:00", "2022-12-16 06:00")


def bersihkan_per_jam(df):
    """Membersihkan data PM2.5 per jam."""
    s = df.assign(waktu=pd.to_datetime(df["waktu"])).set_index("waktu")["pm2_5"].astype(float)
    s = s.loc[s.first_valid_index():s.last_valid_index()]  # buang jam kosong di awal dan akhir
    s.loc[ANOMALI[0]:ANOMALI[1]] = np.nan                 # kosongkan data tidak wajar Des 2022
    return s.interpolate(method="time").ffill().bfill()   # isi dengan interpolasi


def ke_harian(s_jam):
    """Rata-rata harian, hanya hari dengan 24 jam lengkap."""
    jumlah = s_jam.resample("D").count()
    harian = s_jam.resample("D").mean()[jumlah == 24]
    harian.index.name = "tanggal"
    return harian.rename("pm25")

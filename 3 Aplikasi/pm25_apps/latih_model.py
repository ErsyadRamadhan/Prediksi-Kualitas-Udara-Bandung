"""Melatih ulang 3 model LSTM lalu menyimpannya ke folder model/.
Jalankan: python latih_model.py"""
import json, os
import numpy as np
import pandas as pd
import tensorflow as tf
from praproses import bersihkan_per_jam, ke_harian

LOOKBACK, SEEDS = 14, [1, 2, 3]
BASE = os.path.dirname(os.path.abspath(__file__))
harian = ke_harian(bersihkan_per_jam(pd.read_csv(os.path.join(BASE, "data/pm25_bandung_per_jam_2022-2026.csv"))))
train = harian[:"2024-12-31"]; val = harian["2025-01-01":"2025-05-31"]; test = harian["2025-06-01":]
lo, hi = float(train.min()), float(train.max())
z = (harian - lo) / (hi - lo)

def window(idx):
    pos = z.index.get_indexer(idx); pos = pos[pos >= LOOKBACK]
    return np.stack([z.values[i - LOOKBACK:i] for i in pos])[..., None], z.values[pos]

Xtr, ytr = window(train.index); Xva, yva = window(val.index); Xte, yte = window(test.index)
preds = []
os.makedirs(os.path.join(BASE, "model"), exist_ok=True)
for sd in SEEDS:
    tf.keras.utils.set_random_seed(sd)
    m = tf.keras.Sequential([tf.keras.layers.Input((LOOKBACK, 1)), tf.keras.layers.LSTM(64),
                             tf.keras.layers.Dropout(0.2), tf.keras.layers.Dense(1)])
    m.compile(optimizer=tf.keras.optimizers.Adam(1e-3), loss="mse")
    es = tf.keras.callbacks.EarlyStopping(monitor="val_loss", patience=30, start_from_epoch=20, restore_best_weights=True)
    m.fit(Xtr, ytr, validation_data=(Xva, yva), epochs=300, batch_size=32, callbacks=[es], verbose=0)
    m.save(os.path.join(BASE, f"model/lstm_seed{sd}.keras"))
    preds.append(m.predict(Xte, verbose=0).ravel())
p = np.mean(preds, axis=0) * (hi - lo) + lo
a = yte * (hi - lo) + lo
mae = float(np.mean(np.abs(p - a)))
info = {"lookback": LOOKBACK, "seeds": SEEDS, "min_train": lo, "max_train": hi,
        "mae_uji": round(mae, 2), "rmse_uji": round(float(np.sqrt(np.mean((p - a) ** 2))), 2),
        "periode_latih": "2022-08-05 s.d. 2024-12-31", "periode_validasi": "2025-01-01 s.d. 2025-05-31",
        "periode_uji": f"2025-06-01 s.d. {test.index[-1].date()}"}
json.dump(info, open(os.path.join(BASE, "model/info_model.json"), "w"), indent=2)
print(info)

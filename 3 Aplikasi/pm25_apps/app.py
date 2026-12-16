"""
Dashboard Peringatan Dini PM2.5 Kota Bandung
IF-11 Kelompok 4, Proyek Sains Data, UNIKOM

Jalankan: streamlit run app.py
"""
import base64
import json
import os
import warnings
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import requests
import streamlit as st
import streamlit.components.v1 as components

from praproses import bersihkan_per_jam, ke_harian

warnings.filterwarnings("ignore")
BASE = os.path.dirname(os.path.abspath(__file__))
LAT, LON = -6.9175, 107.6191
BATAS_PP = 55   # baku mutu PM2.5 24 jam, PP 22/2021 Lampiran VII
INFO = json.load(open(os.path.join(BASE, "model/info_model.json")))
LOOKBACK = INFO["lookback"]

# ---------------- warna ----------------
BG, CARD, LINE, INK, MUT = "#f5f7fa", "#ffffff", "#e8ecf2", "#0f172a", "#64748b"
NAVY, GRID, BIRU = "#1d4ed8", "#eef2f7", "#2563eb"
WARNA_KAT = {"Aman": "#16a34a", "Bahaya": "#dc2626"}
MUDA_KAT = {"Aman": "#dcfce7", "Bahaya": "#fee2e2"}
GARIS_KAT = {"Aman": "#bbf7d0", "Bahaya": "#fecaca"}
LOGO = "data:image/png;base64," + base64.b64encode(open(os.path.join(BASE, "assets/logo_ikon.png"), "rb").read()).decode()
FONT = "Inter"

st.set_page_config(page_title="Pantau Udara Bandung", page_icon=os.path.join(BASE, "assets/logo_ikon.png"),
                   layout="wide")

IKON = {
    "alert": "<path d='M12 4l9 16H3z'/><path d='M12 10v4M12 17h.01'/>",
    "check": "<path d='M5 12.5l4.5 4.5L19 7.5'/>",
    "mask": "<path d='M3 10c3-.6 6-2 9-2s6 1.4 9 2v3c0 3.5-4.5 5.5-9 5.5S3 16.5 3 13z'/><path d='M8 12h8M8 15h8'/>",
    "walk": "<circle cx='13' cy='4.5' r='2'/><path d='M10 21l2-6 3 2.5V21M7.5 12.5l2.5-4 4 1 2.5 3.5M10 8.5l2 6.5'/>",
    "window": "<rect x='4' y='4' width='16' height='16' rx='2'/><path d='M12 4v16M4 12h16'/>",
    "heart": "<path d='M20.8 4.6a5.5 5.5 0 0 0-7.8 0L12 5.7l-1-1.1a5.5 5.5 0 1 0-7.8 7.8L12 21l8.8-8.6a5.5 5.5 0 0 0 0-7.8z'/>",
}


def ikon(n, s=18, c="currentColor", sw=1.9):
    return (f"<svg width='{s}' height='{s}' viewBox='0 0 24 24' fill='none' stroke='{c}' stroke-width='{sw}' "
            f"stroke-linecap='round' stroke-linejoin='round' style='display:block;flex:none'>{IKON[n]}</svg>")


st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"], .stApp, button, input {{font-family: "{FONT}", -apple-system, Helvetica, Arial, sans-serif;}}
.stApp {{background: {BG}; color: {INK};}}
header[data-testid="stHeader"], footer, #MainMenu, [data-testid="stToolbar"], [data-testid="stDecoration"], [data-testid="stStatusWidget"],
[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"], [data-testid="stExpandSidebarButton"] {{display: none !important;}}
.block-container {{padding: 24px 32px 2rem; max-width: 100%;}}
h1, h2, h3, p {{margin: 0;}}
div[data-testid="stElementContainer"]:has(style) {{display: none;}}
[data-testid="stDialog"] *:not([data-testid*="Icon"]):not([class*="material"]):not(svg *),
.stApp *:not([data-testid*="Icon"]):not([class*="material"]):not(svg *):not(text) {{font-family: "{FONT}", -apple-system, Helvetica, Arial, sans-serif;}}
.stApp {{font-variant-numeric: tabular-nums; -webkit-font-smoothing: antialiased;}}

/* ---------- bar atas ---------- */
.st-key-atas {{background: #fff; border: 1px solid {LINE}; border-radius: 16px; padding: 12px 20px; margin-bottom: 20px;}}
.st-key-atas [data-testid="stMarkdownContainer"] {{margin-bottom: 0 !important;}}
.brand {{display: flex; align-items: center; gap: 11px; font-weight: 700; font-size: 15px; color: {INK}; line-height: 1.25; letter-spacing: -.01em;}}
.brand img {{width: 36px; height: 36px; flex: none;}}
.brand small {{display: block; font-weight: 500; color: {MUT}; font-size: 11.5px; letter-spacing: 0; margin-top: 2px;}}
.st-key-nbox {{gap: 14px !important; align-items: center;}}
.st-key-notif_on label {{display: flex; flex-direction: row-reverse; align-items: center; gap: 10px;}}
.st-key-notif_on label p {{font-size: 13px !important; font-weight: 700; color: {INK}; white-space: nowrap;}}
.st-key-notif_uji button {{min-height: 0 !important; padding: 0 !important; color: {BIRU} !important;}}
.st-key-notif_uji button p {{font-size: 12.5px !important; font-weight: 600 !important; white-space: nowrap;}}
.st-key-notif_uji button:hover {{color: {NAVY} !important; text-decoration: underline;}}

/* ---------- kaki halaman ---------- */
.kaki {{display: flex; align-items: center; justify-content: center; flex-wrap: wrap; gap: 6px 8px; font-size: 12.5px; color: {MUT};
  border-top: 1px solid {LINE}; margin-top: 22px; padding-top: 16px; text-align: center;}}
.kaki a {{color: {BIRU}; font-weight: 600; text-decoration: none;}} .kaki a:hover {{text-decoration: underline;}}
.live {{width: 7px; height: 7px; border-radius: 50%; background: #22c55e; flex: none; animation: siar 1.8s infinite;}}
.live.off {{background: #f59e0b; animation: none;}}
@keyframes siar {{0% {{box-shadow: 0 0 0 0 rgba(34,197,94,.6);}} 70% {{box-shadow: 0 0 0 6px rgba(34,197,94,0);}} 100% {{box-shadow: 0 0 0 0 rgba(34,197,94,0);}}}}

/* ---------- judul dan kartu ---------- */
.judul {{font-size: 24px; font-weight: 700; color: {INK}; line-height: 1.25; letter-spacing: -.02em;}}
.sub {{color: {MUT}; margin-top: 4px; font-size: 13.5px;}}
[class*="st-key-kartu"] {{background: {CARD}; border: 1px solid {LINE}; border-radius: 16px; box-shadow: 0 1px 2px rgba(15,23,42,.03);}}
[class*="st-key-kartu"] {{padding: 20px 22px 16px;}}
[class*="st-key-kartu"] [data-testid="stMarkdownContainer"] {{margin-bottom: 0 !important;}}
.h2 {{font-size: 15px; font-weight: 600; display: flex; justify-content: space-between; align-items: baseline; color: {INK}; margin-bottom: 10px;}}
.h2 span {{font-weight: 400; color: {MUT}; font-size: 12.5px;}}
[data-testid="stIFrame"], iframe[title="st.iframe"] {{border: 0; display: block;}}
[data-testid="stHorizontalBlock"]:has([class*="st-key-kartu"]) {{align-items: stretch;}}
[data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [data-testid="stLayoutWrapper"]:has(> [class*="st-key-kartu"]) {{flex: 1 1 auto; display: flex; flex-direction: column;}}
[class*="st-key-kartu"] {{flex: 1 0 auto;}}

/* ---------- kartu status ---------- */
.hero {{display: grid; grid-template-columns: auto minmax(0, 1fr) minmax(0, 340px); gap: 26px; align-items: center; padding: 26px 28px;
  border-radius: 20px; border: 1px solid var(--kg); background: linear-gradient(135deg, var(--km) 0%, #fff 75%); margin-bottom: 20px;}}
.h-ic {{position: relative; width: 84px; height: 84px; border-radius: 50%; background: #fff; display: flex; align-items: center; justify-content: center;
  box-shadow: 0 10px 24px -12px var(--k);}}
.h-ic::after {{content: ""; position: absolute; inset: 0; border-radius: 50%; border: 2px solid var(--k); opacity: 0; animation: gelombang 2.4s ease-out .8s infinite;}}
.h-lb {{font-size: 13px; font-weight: 600; color: {MUT};}}
.h-nl {{display: flex; align-items: baseline; gap: 10px; margin-top: 2px; flex-wrap: wrap;}}
.h-nl b {{font-size: 52px; font-weight: 800; color: var(--k); letter-spacing: -.03em; line-height: 1.05; font-variant-numeric: normal;}}
.h-nl i {{font-style: normal; font-size: 15px; color: {MUT}; font-weight: 500;}}
.h-st {{align-self: center; font-size: 13px; font-weight: 700; letter-spacing: .08em; color: #fff; background: var(--k); border-radius: 999px; padding: 5px 14px;}}
.h-ms {{font-size: 16px; font-weight: 600; color: {INK}; margin-top: 6px;}}
.sk {{position: relative; display: flex; height: 12px; border-radius: 999px; overflow: visible;}}
.sk-a {{background: {WARNA_KAT["Aman"]}; border-radius: 999px 0 0 999px; opacity: .85;}}
.sk-b {{flex: 1; background: {WARNA_KAT["Bahaya"]}; border-radius: 0 999px 999px 0; opacity: .85;}}
.sk-m {{position: absolute; top: 50%; width: 22px; height: 22px; margin: -11px 0 0 -11px; border-radius: 50%; background: #fff; border: 4px solid {INK};
  box-shadow: 0 4px 10px -3px rgba(15,23,42,.4); animation: pop .6s cubic-bezier(.22,.8,.24,1) .4s both;}}
.sk-l {{position: relative; display: flex; justify-content: space-between; font-size: 12px; color: {MUT}; margin-top: 10px;}}
.sk-l b {{color: {INK}; font-weight: 600;}}

/* ---------- saran ---------- */
.saran {{display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 16px; margin-bottom: 20px;}}
.sr {{background: #fff; border: 1px solid {LINE}; border-radius: 16px; padding: 16px; display: flex; flex-direction: column; gap: 10px;
  animation: naik .45s cubic-bezier(.22,.8,.24,1) both;}}
.sr:nth-child(2) {{animation-delay: .06s;}} .sr:nth-child(3) {{animation-delay: .12s;}} .sr:nth-child(4) {{animation-delay: .18s;}}
.sr i {{width: 46px; height: 46px; border-radius: 14px; background: var(--km); display: flex; align-items: center; justify-content: center;}}
.sr div {{line-height: 1.3;}}
.sr small {{font-size: 12.5px; color: {MUT}; font-weight: 500;}}
.sr b {{font-size: 16px; font-weight: 700; color: {INK}; line-height: 1.3; margin-top: -6px;}}
.kick {{font-size: 13px; font-weight: 700; color: {INK}; margin: 2px 0 10px;}}

/* ---------- jam rawan ---------- */
.hrs {{display: flex; gap: 3px; align-items: flex-end; height: 120px; margin-top: 4px;}}
.hb {{flex: 1; min-width: 0; border-radius: 4px 4px 2px 2px;}}
.hx {{display: flex; justify-content: space-between; font-size: 11px; color: #94a3b8; margin-top: 6px;}}
.jw {{display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-top: 14px;}}
.jw > div {{border-radius: 12px; padding: 10px 12px;}}
.jw small {{display: block; font-size: 12px; font-weight: 600; color: {MUT};}}
.jw b i {{font-style: normal; font-size: 12px; font-weight: 600; opacity: .8;}}
.jw b {{display: block; font-size: 18px; font-weight: 700; margin-top: 2px; font-variant-numeric: normal; white-space: nowrap;}}
.lok-t {{font-size: 16px; font-weight: 700; color: {INK}; line-height: 1.35; margin: 2px 0 4px;}}
.lok-s {{font-size: 13px; color: {MUT}; margin-bottom: 12px;}}
.lok-j {{display: flex; flex-direction: column; gap: 8px;}}
.lok-j div {{display: flex; justify-content: space-between; align-items: center; background: #f5f7fb; border-radius: 10px; padding: 8px 12px; font-size: 13.5px; color: {INK};}}
.lok-j b {{font-weight: 700;}}
.lok-n {{font-size: 12px; color: {MUT}; margin-top: 12px;}}

/* ---------- animasi ---------- */
@keyframes naik {{from {{opacity: 0; transform: translateY(14px);}} to {{opacity: 1; transform: none;}}}}
@keyframes muncul {{from {{opacity: 0;}} to {{opacity: 1;}}}}
@keyframes tumbuh {{from {{transform: scaleY(0);}} to {{transform: scaleY(1);}}}}
@keyframes pop {{0% {{opacity: 0; transform: scale(.4);}} 70% {{transform: scale(1.08);}} 100% {{opacity: 1; transform: none;}}}}
@keyframes gelombang {{0% {{transform: scale(1); opacity: .55;}} 100% {{transform: scale(1.45); opacity: 0;}}}}
@keyframes geser {{0% {{left: -30%; width: 30%;}} 60% {{left: 100%; width: 30%;}} 100% {{left: 100%; width: 30%;}}}}
@keyframes kilau {{0% {{background-position: -500px 0;}} 100% {{background-position: 500px 0;}}}}
@keyframes batang {{from {{transform: scaleY(0);}} to {{transform: scaleY(1);}}}}
.judul, .sub {{animation: naik .45s cubic-bezier(.22,.8,.24,1) both;}} .sub {{animation-delay: .05s;}}
.hero, [class*="st-key-kartu"] {{animation: naik .5s cubic-bezier(.22,.8,.24,1) .1s both;}}
.hb {{transform-origin: bottom; animation: tumbuh .6s cubic-bezier(.22,.8,.24,1) both; animation-delay: calc(.35s + var(--i, 0) * 16ms);}}
[data-testid="stPlotlyChart"] {{animation: muncul .35s ease .1s both;}}
[data-testid="stPlotlyChart"] .barlayer .point path {{transform-box: fill-box; transform-origin: 50% 100%; animation: batang .6s cubic-bezier(.22,.8,.24,1) .3s both;}}

/* ---------- notifikasi ---------- */
@keyframes spot-masuk {{0% {{opacity: 0; transform: translateY(24px) scale(.92);}} 60% {{opacity: 1; transform: translateY(-3px) scale(1.01);}} 100% {{transform: none;}}}}
@keyframes redup {{from {{opacity: 0;}} to {{opacity: 1;}}}}
[data-testid="stDialog"] {{background: rgba(15,23,42,.42); backdrop-filter: blur(6px); -webkit-backdrop-filter: blur(6px); animation: redup .3s ease both;}}
[data-testid="stDialog"] > div {{border-radius: 24px !important; border: 1px solid rgba(255,255,255,.6); max-height: calc(100dvh - 48px);
  box-shadow: 0 40px 80px -24px rgba(15,23,42,.55); animation: spot-masuk .55s cubic-bezier(.22,.8,.24,1) both;}}
[data-testid="stDialog"] h2, [data-testid="stDialog"] h2 p {{font-size: 12.5px !important; font-weight: 600 !important; color: #94a3b8 !important;}}
[data-testid="stDialog"] [aria-label="Close"] {{border-radius: 10px; color: #94a3b8;}}
.spot {{text-align: center; padding: 4px 0 6px;}}
.spot .h-ic {{margin: 4px auto 14px; width: 72px; height: 72px;}}
.sp-lv {{display: inline-block; font-size: 11px; font-weight: 700; letter-spacing: .12em; color: var(--k); background: var(--km); padding: 4px 12px; border-radius: 999px;}}
.sp-h {{font-size: 20px; font-weight: 700; color: {INK}; margin-top: 10px; letter-spacing: -.015em; line-height: 1.3;}}
.sp-n {{font-size: 15px; color: {MUT}; margin-top: 4px;}} .sp-n b {{color: var(--k); font-size: 18px;}}
.spot .saran {{grid-template-columns: repeat(2, minmax(0, 1fr)); text-align: left; margin: 18px 0 4px; gap: 10px;}}
.spot .sr {{flex-direction: row; align-items: center; padding: 12px; gap: 12px;}}
.spot .sr i {{width: 40px; height: 40px; border-radius: 12px; flex: none;}}
.spot .sr b {{margin-top: 2px; font-size: 14.5px;}}
.st-key-spot_ok button, .st-key-spot_off button {{border-radius: 12px !important; min-height: 44px !important;}}
.st-key-spot_ok button {{background: var(--notif, {BIRU}) !important; border-color: var(--notif, {BIRU}) !important; color: #fff !important;}}
.st-key-spot_off button {{background: #fff !important; border: 1px solid {LINE} !important; color: #475569 !important;}}
.st-key-spot_ok button p, .st-key-spot_off button p {{font-size: 14px !important; font-weight: 600 !important;}}
[data-testid="stDialog"] [data-testid="stHorizontalBlock"]:has(.st-key-spot_ok) {{flex-wrap: nowrap !important; gap: 10px !important;}}
[data-testid="stDialog"] [data-testid="stHorizontalBlock"]:has(.st-key-spot_ok) > [data-testid="stColumn"] {{flex: 1 1 0 !important; min-width: 0 !important; width: auto !important;}}

/* ---------- tab dan prediksi vs realita ---------- */
[data-testid="stTabs"] [data-baseweb="tab-list"] {{gap: 6px; border-bottom: 1px solid {LINE}; margin-bottom: 20px;}}
[data-testid="stTabs"] [data-baseweb="tab"] {{padding: 10px 16px; font-size: 14px; font-weight: 600; color: {MUT}; background: transparent; border-radius: 10px 10px 0 0;}}
[data-testid="stTabs"] [data-baseweb="tab"][aria-selected="true"] {{color: {BIRU};}}
[data-testid="stTabs"] [data-baseweb="tab-highlight"] {{background-color: {BIRU}; height: 2.5px; border-radius: 999px;}}
.kpi-grid {{display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 16px; margin: 14px 0 20px;}}
.kpi {{background: #fff; border: 1px solid {LINE}; border-radius: 16px; padding: 16px 18px; box-shadow: 0 1px 2px rgba(15,23,42,.03);}}
.kpi small {{display: block; font-size: 12.5px; font-weight: 600; color: {MUT};}}
.kpi b {{display: block; font-size: 28px; font-weight: 800; color: {INK}; letter-spacing: -.02em; line-height: 1.2; margin-top: 4px;}}
.kpi b i {{font-style: normal; font-size: 14px; font-weight: 500; color: {MUT}; margin-left: 4px;}}
.kpi span {{display: block; font-size: 12px; color: {MUT}; margin-top: 4px;}}
.tbl-wrap {{overflow: auto; max-height: 440px; margin-top: 6px;}}
.tbl-pvr {{width: 100%; border-collapse: collapse; font-size: 13.5px;}}
.tbl-pvr th {{position: sticky; top: 0; background: {CARD}; z-index: 1; text-align: left; font-size: 12px; font-weight: 600; color: {MUT}; padding: 10px 12px; border-bottom: 1px solid {LINE}; white-space: nowrap;}}
.tbl-pvr td {{padding: 10px 12px; border-bottom: 1px solid #f1f5f9; color: {INK}; white-space: nowrap;}}
.tbl-pvr tr:last-child td {{border-bottom: 0;}}
.tbl-pvr .num {{text-align: right; font-variant-numeric: tabular-nums;}}
.pill {{display: inline-block; font-size: 11.5px; font-weight: 700; padding: 3px 10px; border-radius: 999px;}}
.pill-ok {{background: {MUDA_KAT["Aman"]}; color: {WARNA_KAT["Aman"]};}}
.pill-no {{background: {MUDA_KAT["Bahaya"]}; color: {WARNA_KAT["Bahaya"]};}}
.kat-tag {{font-size: 11.5px; font-weight: 600; margin-left: 6px; opacity: .85;}}
.ms-list {{display: flex; flex-direction: column; gap: 10px; margin-top: 2px;}}
.ms-row {{background: #f8fafc; border: 1px solid {LINE}; border-radius: 12px; padding: 13px 15px;}}
.ms-row.aktif {{background: #fff; border-color: {INK};}}
.ms-top {{display: flex; justify-content: space-between; align-items: baseline; gap: 8px;}}
.ms-top b {{font-size: 14px; font-weight: 700; color: {INK};}}
.ms-top small {{font-size: 12px; color: {MUT}; font-weight: 500;}}
.ms-now {{font-size: 11px; font-weight: 600; color: {INK};}}
.ms-met {{display: flex; align-items: baseline; justify-content: space-between; gap: 10px; margin-top: 8px; flex-wrap: wrap;}}
.ms-val {{font-size: 24px; font-weight: 800; color: {INK}; letter-spacing: -.02em; line-height: 1.1;}}
.ms-val i {{font-style: normal; font-size: 12.5px; font-weight: 500; color: {MUT}; margin-left: 3px;}}
.ms-sub {{font-size: 12px; color: {MUT};}}
.ms-txt {{font-size: 12.5px; color: {MUT}; font-weight: 500;}}

/* ---------- tampilan HP ---------- */
@media (max-width: 900px) {{
  .hero {{grid-template-columns: auto minmax(0, 1fr);}} .h-skala {{grid-column: 1 / -1;}}
  .saran {{grid-template-columns: repeat(2, minmax(0, 1fr));}}
}}
@media (max-width: 767.98px) {{
  .block-container {{padding: 16px 14px 1.5rem !important;}}
  .st-key-atas {{padding: 12px 14px; gap: 10px !important;}}
  .st-key-atas [data-testid="stHorizontalBlock"] {{gap: 10px !important;}} .st-key-nbox {{justify-content: space-between !important;}}
  .judul {{font-size: 21px;}} .sub {{font-size: 13px; margin-bottom: 10px;}}
  .hero {{padding: 20px 18px; gap: 16px 16px;}} .h-ic {{width: 62px; height: 62px;}} .h-ic svg {{width: 28px; height: 28px;}}
  .h-nl b {{font-size: 40px;}} .h-ms {{font-size: 14.5px;}}
  .saran {{gap: 12px;}} .sr {{padding: 13px;}} .sr i {{width: 40px; height: 40px;}} .sr b {{font-size: 14.5px;}}
  .kpi-grid {{grid-template-columns: 1fr; gap: 10px;}} .kpi b {{font-size: 24px;}}
  [class*="st-key-kartu"] {{padding: 16px 14px 12px;}}
  [data-testid="stDialog"] > div {{width: calc(100vw - 24px) !important; max-width: calc(100vw - 24px) !important; margin: 0 auto; max-height: calc(100dvh - 16px) !important;}}
  .spot .saran {{grid-template-columns: 1fr;}} .spot .sr {{padding: 10px; gap: 10px;}} .spot .sr i {{width: 34px; height: 34px;}}
  .sp-h {{font-size: 17px;}}
  .st-key-spot_ok button, .st-key-spot_off button {{padding: 0 8px !important;}} .st-key-spot_ok button p, .st-key-spot_off button p {{font-size: 13px !important;}}
  [data-testid="stSpinner"] {{left: 50%; top: 70px; max-width: calc(100vw - 32px);}}
}}
@media (prefers-reduced-motion: reduce) {{*, *::before, *::after {{animation: none !important; transition: none !important;}}}}

/* ---------- indikator memuat ---------- */
.stApp[data-test-script-state="running"]::before {{content: ""; position: fixed; top: 0; height: 3px; z-index: 100000; border-radius: 0 3px 3px 0;
  background: linear-gradient(90deg, rgba(37,99,235,0), {BIRU}, #60a5fa); animation: geser 1.1s ease-in-out infinite;}}
[data-stale="true"] {{opacity: .45 !important; transition: opacity .2s ease;}}
[data-testid="stSpinner"] {{position: fixed; top: 22px; left: 50%; transform: translateX(-50%); z-index: 1000; background: #fff;
  border: 1px solid {LINE}; border-radius: 999px; padding: 9px 18px 9px 14px; box-shadow: 0 16px 34px -16px rgba(15,23,42,.35);}}
[data-testid="stSpinner"] * {{font-size: 13px !important; font-weight: 500 !important; color: {INK} !important;}}
.skel {{border-radius: 16px; background: linear-gradient(90deg, #eceff4 0px, #f6f8fb 200px, #eceff4 400px); background-size: 1000px 100%; animation: kilau 1.3s linear infinite;}}
</style>""", unsafe_allow_html=True)


# ---------------- format ----------------
BULAN = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September", "Oktober", "November", "Desember"]
HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]


def f1(x):
    return f"{x:,.1f}".replace(",", "X").replace(".", ",").replace("X", ".")


def tgl_id(t, hari=False, pendek=False):
    bln = BULAN[t.month - 1][:3] if pendek else BULAN[t.month - 1]
    teks = f"{t.day} {bln}" + ("" if pendek else f" {t.year}")
    return f"{HARI[t.weekday()]}, {teks}" if hari else teks


def sebutan(t):
    return {0: "Hari ini", 1: "Besok", 2: "Lusa"}.get((t.date() - date.today()).days, "")


def kategori(v):
    return "Aman" if v <= BATAS_PP else "Bahaya"


def label_musim(t):
    """Normal BMKG ZOM JABAR_20: kemarau 11 Mei s.d. 20 Oktober."""
    bt = t.month * 100 + t.day
    return "Kemarau" if 511 <= bt <= 1020 else "Hujan"


def label_musim_idx(idx):
    """Versi vektor untuk DatetimeIndex."""
    bt = idx.month * 100 + idx.day
    return np.where((bt >= 511) & (bt <= 1020), "Kemarau", "Hujan")


# pesan singkat dan saran per status: (ikon, judul, isi)
PESAN = {"Aman": "Udara cukup bersih, aman untuk keluar rumah.",
         "Bahaya": "Udara sedang kotor, sebaiknya di rumah saja."}
SARAN = {"Aman": [("mask", "Masker", "Pakai di jalan raya"), ("walk", "Keluar rumah", "Boleh"),
                  ("window", "Jendela", "Boleh dibuka"), ("heart", "Anak, lansia, sakit asma", "Siapkan obat")],
         "Bahaya": [("mask", "Masker", "Wajib dipakai"), ("walk", "Keluar rumah", "Kalau perlu saja"),
                    ("window", "Jendela", "Tutup dulu"), ("heart", "Anak, lansia, sakit asma", "Di rumah saja")]}


def kotak_saran(k):
    """Empat kotak saran bergambar sesuai status."""
    return "<div class='saran'>" + "".join(
        f"<div class='sr'><i>{ikon(ik, 22, WARNA_KAT[k], 2)}</i><div><small>{jd}</small><br><b>{isi}</b></div></div>"
        for ik, jd, isi in SARAN[k]) + "</div>"


# ---------------- data ----------------
@st.cache_data
def data_proyek():
    df = pd.read_csv(os.path.join(BASE, "data/pm25_bandung_per_jam_2022-2026.csv"))
    s = bersihkan_per_jam(df)
    return s, ke_harian(s)


@st.cache_data(ttl=3600, show_spinner="Mengambil data terbaru...")
def data_terbaru():
    """Data per jam 1 Agustus 2022 sampai kemarin dari Open-Meteo."""
    kemarin = date.today() - timedelta(days=1)
    r = requests.get("https://air-quality-api.open-meteo.com/v1/air-quality", timeout=60, params={
        "latitude": LAT, "longitude": LON, "hourly": "pm2_5", "timezone": "Asia/Jakarta",
        "start_date": "2022-08-01", "end_date": str(kemarin)})
    r.raise_for_status()
    h = r.json()["hourly"]
    s_jam = bersihkan_per_jam(pd.DataFrame({"waktu": h["time"], "pm2_5": h["pm2_5"]}))
    return s_jam, ke_harian(s_jam)


# ---------------- model ----------------
@st.cache_resource(show_spinner="Menyiapkan perkiraan...")
def muat_lstm():
    import tensorflow as tf
    return [tf.keras.models.load_model(os.path.join(BASE, f"model/lstm_seed{s}.keras")) for s in INFO["seeds"]]


def ramal_h1(harian):
    """Prakiraan PM2.5 satu hari setelah data terakhir dari rata-rata 3 model LSTM."""
    lo, hi = INFO["min_train"], INFO["max_train"]
    X = ((harian.values[-LOOKBACK:] - lo) / (hi - lo))[None, :, None]
    z = float(np.mean([m(X, training=False).numpy().ravel()[0] for m in muat_lstm()]))
    return z * (hi - lo) + lo


@st.cache_data(show_spinner="Menghitung perbandingan prediksi...")
def ramal_riwayat(harian, n_hari=30):
    """Prediksi H+1 LSTM untuk n hari terakhir dibandingkan data aktual."""
    lo, hi = INFO["min_train"], INFO["max_train"]
    z = (harian.values - lo) / (hi - lo)
    mulai = max(LOOKBACK, len(harian) - n_hari)
    X = np.stack([z[i - LOOKBACK:i] for i in range(mulai, len(harian))])[..., None]
    p = np.mean([m(X, training=False).numpy().ravel() for m in muat_lstm()], axis=0)
    return pd.DataFrame({
        "tanggal": harian.index[mulai:],
        "aktual": harian.values[mulai:],
        "prediksi": p * (hi - lo) + lo,
    })



def profil_jam(s_jam, sampai, hari=30):
    """Rata-rata PM2.5 per jam pada n hari terakhir."""
    potong = s_jam[sampai - pd.Timedelta(days=hari - 1): sampai + pd.Timedelta(hours=23)]
    return potong.groupby(potong.index.hour).mean().reindex(range(24))


def jendela_jam(prof, n=4, kotor=True):
    """Rentang n jam dengan rata-rata tertinggi atau terendah."""
    v = prof.values
    rata = [np.mean([v[(i + k) % 24] for k in range(n)]) for i in range(24)]
    i = int(np.argmax(rata) if kotor else np.argmin(rata))
    return f"{i:02d}.00-{(i + n) % 24:02d}.00"


# ---------------- bar atas ----------------
# jam WIB yang berjalan tiap detik
JAM_HTML = """<html><head><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>html,body{margin:0;background:transparent;overflow:hidden;font-family:Inter,-apple-system,Helvetica,Arial,sans-serif;-webkit-font-smoothing:antialiased}
.jam{display:inline-flex;align-items:center;gap:8px;height:28px;padding:0 12px 0 10px;border:1px solid #e8ecf2;border-radius:999px;background:#fff;
color:#64748b;font-size:12.5px;white-space:nowrap;font-variant-numeric:tabular-nums;box-sizing:border-box;max-width:100%;overflow:hidden}
.jam b{color:#0f172a;font-weight:600}.jam svg{flex:none}.t{width:6px;height:6px;border-radius:50%;background:#22c55e;flex:none;
animation:d 2s infinite}@keyframes d{0%{box-shadow:0 0 0 0 rgba(34,197,94,.6)}70%,100%{box-shadow:0 0 0 5px rgba(34,197,94,0)}}
.s{opacity:.45}</style></head><body>
<div class="jam"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="#2563eb" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>
<b id="j">--.--.--</b><span>WIB</span><span class="s">|</span><span id="h"></span><i class="t"></i></div>
<script>function f(){var d=new Date(),z={timeZone:'Asia/Jakarta'};
document.getElementById('j').textContent=d.toLocaleTimeString('id-ID',Object.assign({hour:'2-digit',minute:'2-digit',second:'2-digit',hour12:false},z));
document.getElementById('h').textContent=d.toLocaleDateString('id-ID',Object.assign({weekday:'long',day:'numeric',month:'long',year:'numeric'},z));}
f();setInterval(f,1000);</script></body></html>"""

st.session_state.setdefault("notif_on", True)
with st.container(key="atas"):
    c_brand, c_jam, c_notif = st.columns([1.1, 1.2, 1.3], vertical_alignment="center")
    c_brand.markdown(f"<div class='brand'><img src='{LOGO}'><div>Pantau Udara Bandung<small>Kualitas udara Kota Bandung</small></div></div>", unsafe_allow_html=True)
    with c_jam:
        components.html(JAM_HTML, height=30)
    # pengaturan peringatan
    with c_notif, st.container(key="nbox", horizontal=True, horizontal_alignment="right", vertical_alignment="center"):
        notif_on = st.toggle("Peringatan udara kotor", key="notif_on")
        uji_notif = st.button("Lihat contoh", key="notif_uji", type="tertiary")

# tampilan sementara saat data dimuat
kerangka = None
if not st.session_state.get("sudah_muat"):
    kerangka = st.empty()
    kerangka.markdown("""<div class='skel' style='width:280px;height:26px;border-radius:8px'></div>
      <div class='skel' style='width:220px;height:14px;border-radius:6px;margin-top:10px'></div>
      <div class='skel' style='height:150px;margin-top:22px'></div>
      <div style='display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin-top:16px'><div class='skel' style='height:120px'></div>
      <div class='skel' style='height:120px'></div><div class='skel' style='height:120px'></div><div class='skel' style='height:120px'></div></div>""",
                      unsafe_allow_html=True)

# ambil data terbaru, bila gagal pakai arsip data penelitian
live_ok = False
try:
    s_jam, harian = data_terbaru()
    live_ok = True
except Exception:
    st.warning("Data terbaru belum bisa diambil. Sementara memakai data lama (sampai 18 Februari 2026).")
    s_jam, harian = data_proyek()
terakhir = harian.index[-1]
if kerangka is not None:
    kerangka.empty()
    st.session_state["sudah_muat"] = True

# prakiraan dan status
tgl_p = terakhir + timedelta(days=1)          # hari setelah data terakhir
kapan = (sebutan(tgl_p) or "besok").lower()   # "hari ini" atau "besok"
musim_kini = label_musim(tgl_p)
pred = ramal_h1(harian)
k_status = kategori(pred)
w, wm, wg = WARNA_KAT[k_status], MUDA_KAT[k_status], GARIS_KAT[k_status]
prof30 = profil_jam(s_jam, terakhir, 30)
jam_kotor = jendela_jam(prof30, 4, True)
jam_bersih = jendela_jam(prof30, 4, False)
st.markdown(f"<style>:root {{--notif: {w}; --k: {w}; --km: {wm}; --kg: {wg};}}</style>", unsafe_allow_html=True)
IKON_STATUS = "check" if k_status == "Aman" else "alert"


def matikan_notif():
    st.session_state["notif_on"] = False


@st.dialog("Pantau Udara Bandung", width=560)
def spotlight():
    """Notifikasi peringatan dini."""
    st.markdown(f"""<div class='spot'>
      <div class='h-ic'>{ikon(IKON_STATUS, 32, w, 2.2)}</div>
      <div class='sp-lv'>UDARA {k_status.upper()}</div>
      <div class='sp-h'>{PESAN[k_status]}</div>
      <div class='sp-n'>{kapan.capitalize()} · <b>{f1(pred)} µg/m³</b></div>
      {kotak_saran(k_status)}
    </div>""", unsafe_allow_html=True)
    c1, c2 = st.columns(2, gap="small")
    if c1.button("Matikan peringatan", key="spot_off", on_click=matikan_notif, use_container_width=True):
        st.rerun()
    if c2.button("Oke", key="spot_ok", type="primary", use_container_width=True):
        st.rerun()





def kepala(judul, sub):
    """Judul halaman dan keterangan singkat."""
    st.markdown(f"<div class='judul'>{judul}</div><div class='sub'>{sub}</div><div style='height:12px'></div>", unsafe_allow_html=True)


tab_utama, tab_pvr = st.tabs(["Prakiraan Hari Ini", "Prediksi vs Realita"])

# ================= PRAKIRAAN =================
with tab_utama:
    kepala("Kualitas Udara Bandung", f"Perkiraan {kapan} · {tgl_id(tgl_p, hari=True)} · Musim {musim_kini}")

    # kartu status dan skala
    maks = max(110, pred * 1.15)
    st.markdown(f"""<div class='hero'>
      <div class='h-ic'>{ikon(IKON_STATUS, 38, w, 2.2)}</div>
      <div><div class='h-lb'>Polusi udara {kapan}</div>
        <div class='h-nl'><b>{f1(pred)}</b><i>µg/m³</i><span class='h-st'>{k_status.upper()}</span></div>
        <div class='h-ms'>{PESAN[k_status]}</div></div>
      <div class='h-skala'>
        <div class='sk'><div class='sk-a' style='width:{BATAS_PP / maks * 100:.1f}%'></div><div class='sk-b'></div>
          <div class='sk-m' style='left:{min(pred / maks, 1) * 100:.1f}%'></div></div>
        <div class='sk-l'><span>Aman</span><span>batas aman <b>55</b></span><span>Bahaya</span></div></div>
    </div>""", unsafe_allow_html=True)

    # saran bergambar
    st.markdown(f"<div class='kick'>Saran untuk {kapan}</div>{kotak_saran(k_status)}", unsafe_allow_html=True)

    kiri, kanan = st.columns(2, gap="small")
    # jam rawan dan waktu terbaik
    with kiri, st.container(key="kartu_jam"):
        mx = max(prof30.max(), 1)
        batang = "".join(f"<div class='hb' title='{j:02d}.00 · {f1(v)} µg/m³' style='--i:{j};"
                         f"background:{WARNA_KAT['Bahaya'] if v > BATAS_PP else '#cbd5e1'};height:{max(v / mx * 100, 3):.1f}%'></div>"
                         for j, v in enumerate(prof30.values))
        st.markdown(f"""<div class='h2'>Udara per Jam <span>rata-rata, WIB</span></div>
          <div class='hrs'>{batang}</div><div class='hx'><span>00</span><span>06</span><span>12</span><span>18</span><span>23</span></div>
          <div class='jw'><div style='background:{MUDA_KAT["Bahaya"]}'><small>Jangan keluar</small><b style='color:{WARNA_KAT["Bahaya"]}'>{jam_kotor} <i>WIB</i></b></div>
            <div style='background:{MUDA_KAT["Aman"]}'><small>Enak keluar</small><b style='color:{WARNA_KAT["Aman"]}'>{jam_bersih} <i>WIB</i></b></div></div>""",
                    unsafe_allow_html=True)

    # 14 hari terakhir dan prakiraan
    with kanan, st.container(key="kartu_grafik"):
        st.markdown("<div class='h2'>2 Minggu Terakhir <span>µg/m³</span></div>", unsafe_allow_html=True)
        h = harian.iloc[-14:]
        x = [f"{t.day} {BULAN[t.month - 1][:3]}" for t in h.index] + [kapan.capitalize()]
        y = list(h.values) + [pred]
        warna = [WARNA_KAT[kategori(v)] for v in y]
        fig = go.Figure(go.Bar(x=x, y=y, marker=dict(color=warna, opacity=[.55] * len(h) + [1], cornerradius=5,
                                                     pattern=dict(shape=[""] * len(h) + ["/"], fgcolor="#fff", size=6)),
                               hovertemplate="%{x}: %{y:.1f} µg/m³<extra></extra>"))
        fig.add_hline(y=BATAS_PP, line_dash="dash", line_color=INK, line_width=1)
        fig.update_layout(height=232, margin=dict(l=4, r=4, t=6, b=4), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                          font=dict(family=f"{FONT}, -apple-system, Helvetica, Arial", color=MUT, size=11), showlegend=False, bargap=.25,
                          hoverlabel=dict(bgcolor="#fff", font=dict(color=INK, family=FONT)))
        fig.update_xaxes(showgrid=False, tickangle=0, tickvals=[x[1], x[5], x[9], x[-1]])
        fig.update_yaxes(gridcolor=GRID, zeroline=False, range=[0, max(100, max(y) * 1.1)])
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    # pola musim Kota Bandung (BMKG ZOM JABAR_20)
    with st.container(key="kartu_musim"):
        st.markdown("<div class='h2'>Pola Bulanan &amp; Musim <span>rata-rata µg/m³ · BMKG</span></div>", unsafe_allow_html=True)
        ms_arr = label_musim_idx(harian.index)
        m_kiri, m_kanan = st.columns([1, 1.65], gap="medium")
        rata_ms = {}
        kotak_ms = []
        for nm, per in [("Kemarau", "11 Mei–20 Okt"), ("Hujan", "21 Okt–10 Mei")]:
            sub_m = harian.values[ms_arr == nm]
            rata_m = float(np.mean(sub_m)) if len(sub_m) else 0.0
            pct_b = float(np.mean(sub_m > BATAS_PP) * 100) if len(sub_m) else 0.0
            rata_ms[nm] = rata_m
            aktif = nm == musim_kini
            col_val = WARNA_KAT["Bahaya"] if rata_m > BATAS_PP else INK
            tag_now = "<span class='ms-now'>Saat ini</span>" if aktif else ""
            kotak_ms.append(
                f"<div class='ms-row{' aktif' if aktif else ''}'>"
                f"<div class='ms-top'><div><b>{nm}</b> <small>· {per}</small></div>{tag_now}</div>"
                f"<div class='ms-met'><div class='ms-val' style='color:{col_val}'>{f1(rata_m)}<i>µg/m³</i></div>"
                f"<div class='ms-sub'>{f1(pct_b)}% hari Bahaya</div></div></div>"
            )
        jml_hari_id = f"{len(harian):,}".replace(",", ".")
        beda_ms = abs(rata_ms["Kemarau"] - rata_ms["Hujan"])
        arah_ms = "kemarau" if rata_ms["Kemarau"] >= rata_ms["Hujan"] else "hujan"
        m_kiri.markdown(
            f"<div class='ms-list'>{''.join(kotak_ms)}</div>"
            f"<div class='lok-n'>Dari {jml_hari_id} hari data · musim {arah_ms} rata-rata {f1(beda_ms)} µg/m³ lebih tinggi.</div>",
            unsafe_allow_html=True,
        )
        rata_bln = harian.groupby(harian.index.month).mean().reindex(range(1, 13))
        x_bln = [b[:3] for b in BULAN]
        ms_bln = ["Kemarau" if 5 <= m <= 10 else "Hujan" for m in range(1, 13)]
        warna_bln = [WARNA_KAT["Bahaya"] if v > BATAS_PP else "#cbd5e1" for v in rata_bln.values]
        ymax_bln = max(85, float(rata_bln.max()) * 1.2)
        fm = go.Figure(go.Bar(
            x=x_bln, y=rata_bln.values, customdata=ms_bln,
            marker=dict(color=warna_bln, opacity=0.88, cornerradius=5),
            hovertemplate="%{x} (%{customdata}): %{y:.1f} µg/m³<extra></extra>",
        ))
        fm.add_vrect(x0=3.5, x1=9.5, fillcolor="rgba(15,23,42,0.035)", line_width=0, layer="below")
        fm.add_annotation(x=6.5, y=ymax_bln * 0.94, text="Kemarau", showarrow=False,
                          font=dict(size=11, color=MUT, family=FONT))
        fm.add_hline(y=BATAS_PP, line_dash="dash", line_color=INK, line_width=1)
        fm.add_annotation(x=0.45, y=BATAS_PP, yshift=9, text="Batas aman 55", showarrow=False,
                          xanchor="left", font=dict(size=10.5, color=MUT, family=FONT))
        fm.update_layout(
            height=228, margin=dict(l=4, r=4, t=10, b=4),
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family=f"{FONT}, -apple-system, Helvetica, Arial", color=MUT, size=11),
            showlegend=False, bargap=.28,
            hoverlabel=dict(bgcolor="#fff", font=dict(color=INK, family=FONT)),
        )
        fm.update_xaxes(showgrid=False)
        fm.update_yaxes(gridcolor=GRID, zeroline=False, range=[0, ymax_bln])
        m_kanan.plotly_chart(fm, use_container_width=True, config={"displayModeBar": False})

    # lokasi titik pantau
    with st.container(key="kartu_lokasi"):
        st.markdown("<div class='h2'>Lokasi Titik Pantau <span>Kota Bandung</span></div>", unsafe_allow_html=True)
        teks, peta = st.columns([1, 2], gap="medium")
        teks.markdown("""<div class='lok-t'>Kebon Pisang, Kec. Sumur Bandung</div>
          <div class='lok-s'>Pusat Kota Bandung</div>
          <div class='lok-j'><div><span>Koordinat</span><b>-6,9175, 107,6191</b></div></div>
          <div class='lok-n'>Nilai mewakili kualitas udara di sekitar wilayah ini.</div>""", unsafe_allow_html=True)
        fp = go.Figure()
        fp.add_trace(go.Scattermap(lat=[LAT], lon=[LON], mode="markers+text", text=["Titik pantau"], textposition="middle right",
                                   hoverinfo="text", marker=dict(size=20, color=w), textfont=dict(size=14, color=w, weight=700)))
        fp.update_layout(map=dict(style="carto-positron", center=dict(lat=LAT, lon=LON), zoom=13),
                         height=280, margin=dict(l=0, r=0, t=0, b=0), showlegend=False, paper_bgcolor="rgba(0,0,0,0)")
        peta.plotly_chart(fp, use_container_width=True, config={"displayModeBar": False, "scrollZoom": False})

# ================= PREDIKSI VS REALITA =================
with tab_pvr:
    kepala("Prediksi vs Realita", "Perbandingan perkiraan harian model LSTM dengan kondisi udara yang benar-benar terjadi")
    opsi_rentang = ["30 hari terakhir", "90 hari terakhir"]
    rentang = st.segmented_control("Rentang waktu", opsi_rentang, default=opsi_rentang[0], label_visibility="collapsed")
    if not rentang:
        rentang = opsi_rentang[0]

    df_pvr = ramal_riwayat(harian, 30 if rentang == opsi_rentang[0] else 90)

    selisih = (df_pvr["prediksi"] - df_pvr["aktual"]).abs()
    mae_pvr = float(selisih.mean())
    tepat = (df_pvr["prediksi"] <= BATAS_PP) == (df_pvr["aktual"] <= BATAS_PP)
    akurasi = float(tepat.mean() * 100)
    idx_max = selisih.idxmax()
    tgl_max = df_pvr.loc[idx_max, "tanggal"]

    st.markdown(f"""<div class='kpi-grid'>
      <div class='kpi'><small>Rata-rata selisih</small><b>{f1(mae_pvr)}<i>µg/m³</i></b>
        <span>Rata-rata jarak prediksi terhadap realita</span></div>
      <div class='kpi'><small>Ketepatan status Aman/Bahaya</small><b>{f1(akurasi)}<i>%</i></b>
        <span>{int(tepat.sum())} dari {len(df_pvr)} hari berstatus sama</span></div>
      <div class='kpi'><small>Selisih terbesar</small><b>{f1(float(selisih.loc[idx_max]))}<i>µg/m³</i></b>
        <span>Terjadi pada {tgl_id(tgl_max, pendek=True)} {tgl_max.year}</span></div>
    </div>""", unsafe_allow_html=True)

    with st.container(key="kartu_pvr"):
        st.markdown(f"<div class='h2'>Grafik Perbandingan <span>{rentang} · µg/m³</span></div>", unsafe_allow_html=True)
        fig_pvr = go.Figure()
        fig_pvr.add_trace(go.Scatter(
            x=df_pvr["tanggal"], y=df_pvr["aktual"], name="Realita",
            mode="lines+markers" if len(df_pvr) <= 35 else "lines",
            line=dict(color=INK, width=2.4), marker=dict(size=5, color=INK),
            hovertemplate="Realita: %{y:.1f} µg/m³<extra></extra>",
        ))
        fig_pvr.add_trace(go.Scatter(
            x=df_pvr["tanggal"], y=df_pvr["prediksi"], name="Prediksi LSTM",
            mode="lines+markers" if len(df_pvr) <= 35 else "lines",
            line=dict(color=BIRU, width=2.4, dash="dot"), marker=dict(size=5, color=BIRU),
            hovertemplate="Prediksi: %{y:.1f} µg/m³<extra></extra>",
        ))
        fig_pvr.add_hline(y=BATAS_PP, line_dash="dash", line_color=WARNA_KAT["Bahaya"], line_width=1.2,
                          annotation_text="Batas aman 55", annotation_position="top right",
                          annotation_font=dict(size=11, color=WARNA_KAT["Bahaya"]))
        ymax = max(100, float(max(df_pvr["aktual"].max(), df_pvr["prediksi"].max())) * 1.12)
        fig_pvr.update_layout(
            height=300, margin=dict(l=6, r=8, t=12, b=6),
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family=f"{FONT}, -apple-system, Helvetica, Arial", color=MUT, size=11.5),
            hovermode="x unified",
            hoverlabel=dict(bgcolor="#fff", font=dict(color=INK, family=FONT)),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, font=dict(size=12, color=INK)),
        )
        fig_pvr.update_xaxes(showgrid=False, tickformat="%d %b")
        fig_pvr.update_yaxes(gridcolor=GRID, zeroline=False, range=[0, ymax])
        st.plotly_chart(fig_pvr, use_container_width=True, config={"displayModeBar": False})

    with st.container(key="kartu_tabel"):
        st.markdown(f"<div class='h2'>Rincian {len(df_pvr)} Hari Terakhir <span>terbaru di atas</span></div>", unsafe_allow_html=True)
        ringkas = df_pvr.iloc[::-1]
        baris = []
        for _, r in ringkas.iterrows():
            kp, ka = kategori(r["prediksi"]), kategori(r["aktual"])
            cocok = kp == ka
            diff = abs(r["prediksi"] - r["aktual"])
            ms = label_musim(r["tanggal"])
            baris.append(
                f"<tr><td>{tgl_id(r['tanggal'])}</td>"
                f"<td><span class='ms-txt'>{ms}</span></td>"
                f"<td class='num'><b>{f1(r['prediksi'])}</b><span class='kat-tag' style='color:{WARNA_KAT[kp]}'>{kp}</span></td>"
                f"<td class='num'><b>{f1(r['aktual'])}</b><span class='kat-tag' style='color:{WARNA_KAT[ka]}'>{ka}</span></td>"
                f"<td class='num'>{f1(diff)}</td>"
                f"<td><span class='pill {'pill-ok' if cocok else 'pill-no'}'>{'Tepat' if cocok else 'Beda status'}</span></td></tr>"
            )
        st.markdown(
            "<div class='tbl-wrap'><table class='tbl-pvr'>"
            "<thead><tr><th>Tanggal</th><th>Musim</th><th class='num'>Prediksi (µg/m³)</th><th class='num'>Realita (µg/m³)</th>"
            "<th class='num'>Selisih (µg/m³)</th><th>Ketepatan</th></tr></thead>"
            f"<tbody>{''.join(baris)}</tbody></table></div>",
            unsafe_allow_html=True,
        )

# sumber data
st.markdown(f"""<div class='kaki'><span class='live{'' if live_ok else ' off'}'></span>
  Data terakhir {tgl_id(terakhir, pendek=True)} {terakhir.year} · Sumber data:
  <a href='https://open-meteo.com/en/docs/air-quality-api' target='_blank'>Open-Meteo Air Quality</a></div>""", unsafe_allow_html=True)


# ================= NOTIFIKASI PERINGATAN =================
# muncul otomatis sekali per sesi bila prakiraan berstatus Bahaya
otomatis = notif_on and k_status == "Bahaya" and not st.session_state.get("notif_sudah")
if uji_notif or otomatis:
    st.session_state["notif_sudah"] = True
    spotlight()

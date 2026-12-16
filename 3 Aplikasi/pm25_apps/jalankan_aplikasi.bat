@echo off
REM Klik dua kali untuk menjalankan dashboard. Tutup jendela ini untuk berhenti.
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Menyiapkan lingkungan Python ^(sekali saja^)...
  py -3.11 -m venv .venv 2>nul || py -3.12 -m venv .venv 2>nul || python -m venv .venv
  ".venv\Scripts\python.exe" -m pip install -q --upgrade pip
  ".venv\Scripts\python.exe" -m pip install -q -r requirements.txt
)
echo Menjalankan dashboard di http://localhost:8501 ...
start "" cmd /c "timeout /t 8 >nul & start http://localhost:8501"
".venv\Scripts\python.exe" -m streamlit run app.py --server.headless true --server.port 8501 --browser.gatherUsageStats false
pause

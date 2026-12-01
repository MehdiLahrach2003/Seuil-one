@echo off
cd /d "%~dp0"
python -m pip install -r requirements.txt
if errorlevel 1 goto error
python -m streamlit run app.py --server.address 0.0.0.0 --browser.gatherUsageStats false
:error
pause

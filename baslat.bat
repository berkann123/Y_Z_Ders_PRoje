@echo off
REM SofrAI'yi başlatır. Kullanım: baslat        (8501 portu)
REM                               baslat 8500   (istediğin port)
cd /d "%~dp0"
set PORT=%1
if "%PORT%"=="" set PORT=8501
".venv\Scripts\python.exe" -m streamlit run app.py --server.port %PORT%

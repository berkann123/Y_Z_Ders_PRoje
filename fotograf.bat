@echo off
REM Fotoğraf kontrol arayüzünü başlatır. Kullanım: fotograf        (8500 portu)
REM                                                 fotograf 8502   (istediğin port)
cd /d "%~dp0"
set PORT=%1
if "%PORT%"=="" set PORT=8500
".venv\Scripts\python.exe" -m streamlit run review_photos.py --server.port %PORT%

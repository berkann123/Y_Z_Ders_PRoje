@echo off
REM Ana uygulamayı (8501) ve fotoğraf arayüzünü (8500) iki ayrı pencerede aynı anda başlatır.
cd /d "%~dp0"
start "SofrAI 8501" cmd /k baslat.bat 8501
start "Fotograf 8500" cmd /k fotograf.bat 8500

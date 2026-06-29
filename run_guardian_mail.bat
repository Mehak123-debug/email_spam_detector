@echo off
title GuardianMail AI Launching...
echo ==========================================
echo Starting GuardianMail AI Security Console...
echo ==========================================
cd /d "%~dp0"
start "" /min cmd /c streamlit run main.py
timeout /t 3 >nul
start http://localhost:8501
exit

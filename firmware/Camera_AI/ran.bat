@echo off
REM Change to the directory where this script lives
cd /d "%~dp0"

echo Installing Python dependencies...
py -3.10 -m pip install --upgrade pip
py -3.10 -m pip install ^
  opencv-python mediapipe numpy joblib scikit-learn requests ^
  sounddevice soundfile librosa torch flask flask-cors ics

echo Starting Smart Assistant API...
start "SmartAssistantAPI" py -3.10 smart_assistant_api.py

echo Starting Planner API...
start "PlannerAPI" py -3.10 planner.py

REM Small delay to let Flask servers start
timeout /t 3 /nobreak >nul

echo Starting Camera AI...
start "CameraAI" py -3.10 "focus+center_camera.py"

echo Opening dashboard in browser...
start "" "dashboard.html"

echo All processes started. You can close this window.
exit

@echo off
title TalentFlow
echo Starting TalentFlow...

:: Start backend in new window
start "TalentFlow Backend" cmd /k "cd /d %~dp0..\backend && uvicorn app.main:app --reload"

:: Wait 3 seconds for backend to start
timeout /t 3 /nobreak > nul

:: Start frontend in new window
start "TalentFlow Frontend" cmd /k "cd /d %~dp0..\frontend && npm run dev"

:: Wait 4 seconds for frontend to compile
timeout /t 4 /nobreak > nul

:: Open browser
start http://localhost:5173

echo TalentFlow is running!
echo Close the Backend and Frontend windows to stop the app.

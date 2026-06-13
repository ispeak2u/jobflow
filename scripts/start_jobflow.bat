@echo off
title JobFlow
echo Starting JobFlow...

:: Start backend in new window
start "JobFlow Backend" cmd /k "cd /d %~dp0..\backend && uvicorn app.main:app --reload"

:: Wait 3 seconds for backend to start
timeout /t 6 /nobreak > nul

:: Start frontend in new window
start "JobFlow Frontend" cmd /k "cd /d %~dp0..\frontend && npm run dev"

:: Wait 4 seconds for frontend to compile
timeout /t 8 /nobreak > nul

:: Open browser
start chrome http://localhost:5173

echo JobFlow is running!
echo Close the Backend and Frontend windows to stop the app.

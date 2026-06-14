@echo off
title JobFlow Launcher
echo ================================
echo    Starting JobFlow...
echo ================================

:: Start Backend with virtual environment activated
start "JobFlow Backend" cmd /k "cd /d "C:\Paul Alfred 2024\AI Projects\Talentful\backend" && .venv\Scripts\activate && uvicorn app.main:app --reload"

echo Waiting for backend to start...
timeout /t 15 /nobreak > nul

:: Start Frontend
start "JobFlow Frontend" cmd /k "cd /d "C:\Paul Alfred 2024\AI Projects\Talentful\frontend" && npm run dev"

echo Waiting for frontend to compile...
timeout /t 12 /nobreak > nul

:: Open in Chrome
start chrome http://localhost:5173

echo ================================
echo    JobFlow is running!
echo    http://localhost:5173
echo ================================
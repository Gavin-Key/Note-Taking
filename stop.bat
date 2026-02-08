@echo off
echo ========================================
echo   Stopping Note-Taking App
echo ========================================
echo.

:: Kill processes by port
echo Stopping Backend (port 8000)...
for /f "tokens=5" %%a in ('netstat -aon ^| findstr :8000 ^| findstr LISTENING') do taskkill /F /PID %%a 2>nul
echo.

echo Stopping Frontend (port 5173)...
for /f "tokens=5" %%a in ('netstat -aon ^| findstr :5173 ^| findstr LISTENING') do taskkill /F /PID %%a 2>nul
echo.

:: Also kill any node/python processes related to the app
echo Cleaning up remaining processes...
taskkill /F /FI "WindowTitle eq Note-Taking Backend*" 2>nul
taskkill /F /FI "WindowTitle eq Note-Taking Frontend*" 2>nul

echo.
echo ========================================
echo   All servers stopped!
echo ========================================
echo.
pause

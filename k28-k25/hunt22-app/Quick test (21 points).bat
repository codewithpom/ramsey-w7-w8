@echo off
cd /d "%~dp0"
where pyw >nul 2>nul && (start "" pyw -3 hunt22.pyw --n 21 & exit /b)
where pythonw >nul 2>nul && (start "" pythonw hunt22.pyw --n 21 & exit /b)
echo Python 3.8 or newer was not found. Install it from python.org and try again.
pause

@echo off
cd /d "%~dp0"
where py >nul 2>nul && (py -3 run.py %* & goto :done)
where python >nul 2>nul && (python run.py %* & goto :done)
echo Python 3 is not installed. Get it from https://www.python.org/downloads/ (tick "Add python.exe to PATH"), then double-click this file again.
:done
pause

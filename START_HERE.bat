@echo off
title Loan Approval Prediction - Access System
echo.
echo Starting the Access Form...
echo.
python access_app.py
if errorlevel 1 (
    echo.
    echo Trying python3...
    python3 access_app.py
)
pause

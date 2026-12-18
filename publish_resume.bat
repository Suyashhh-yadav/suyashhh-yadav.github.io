@echo off
setlocal
cd /d "%~dp0"
echo.
echo Portfolio Resume Publisher
echo --------------------------
where py >nul 2>nul
if %errorlevel%==0 (
  py -3 "_maintenance\resume-publisher\publish_resume.py"
) else (
  python "_maintenance\resume-publisher\publish_resume.py"
)
echo.
pause

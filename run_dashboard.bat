@echo off
echo Running Customer Analytics & Growth Pipeline...
python run_pipeline.py
if %ERRORLEVEL% EQU 0 (
    echo Opening Executive Dashboard in your browser...
    start reports\executive_dashboard.html
) else (
    echo Pipeline execution failed. Please check the error above.
)
pause

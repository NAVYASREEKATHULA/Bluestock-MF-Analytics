@echo off

cd /d "C:\Users\Navya\OneDrive\Desktop\Bluestock_MF_Analytics"

call venv\Scripts\activate.bat

python scripts\run_scheduled_etl.py >> logs\scheduled_etl.log 2>&1

echo ETL execution completed.
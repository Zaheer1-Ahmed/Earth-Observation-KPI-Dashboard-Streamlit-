# Earth Observation KPI Dashboard (Streamlit)

A portable Streamlit dashboard that visualizes Earth Observation (EO) pipeline KPIs from a CSV log file. It supports filtering by satellite and date range, interactive charts, and exporting the filtered data.

## Important note about the dataset
The included CSV file (`src/data/eo_full_kpi_logs.csv`) contains **synthetic (not real) data** and is provided only for demo and testing purposes.

## What it does
- Filters KPI logs by satellite(s) and date range
- Shows KPI summary cards:
  - Total scenes processed
  - Average processing time
  - Failure rate
  - Average system uptime
- Interactive Plotly charts:
  - Scenes processed per day (by satellite)
  - Average processing time per satellite
  - Success vs failed jobs
  - System uptime trend
  - Cloud cover distribution
  - Data volume processed per day
  - Geolocation error vs radiometric error
- Downloads the filtered dataset as a CSV

## Project structure
EO-KPI_DASHBOARD/
requirements.txt
README.md
.gitignore
src/
app.py
data/
eo_full_kpi_logs.csv


## Requirements
- Python 3.9+ recommended
- Works on Windows, macOS, and Linux

## Setup (first time)
Open PowerShell in the project root (example on USB drive):

```powershell
F:
cd F:\EO-KPI_Dashboard

py -m venv .venv
.\.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
pip install -r requirements.txt

## Run the dashboard
From the project root
.\.venv\Scripts\Activate.ps1
streamlit run .\src\app.py

Streamlit will print a local URL (usually):

http://localhost:8501

CSV format (required columns)

Your src/data/eo_full_kpi_logs.csv must include at least:

date (parseable datetime)

satellite

processing_time_sec

status (e.g., success, failed)

system_uptime_pct

cloud_cover_pct

data_volume_mb

geolocation_error_m

radiometric_error_pct

scene_id
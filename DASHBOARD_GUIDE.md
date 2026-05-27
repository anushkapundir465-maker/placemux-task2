# Student Analytics Dashboard Guide

## Run the dashboard

1. Install dependencies:
   ```bash
   python -m pip install -r requirements.txt
   ```
2. Start the Streamlit app:
   ```bash
   streamlit run dashboard.py
   ```
3. Open the local URL shown in the terminal (usually `http://localhost:8501`).

## What it shows

- **Overview**: total students, 7-day DAU, average learning level, pass rate.
- **Student Journey**: funnel from signups to level 50, interview, and placement.
- **Skills**: difficulty analysis, pass rates, and assessment score distributions.
- **Colleges**: ranking by average level and placement performance.
- **Trends**: weekly active student progression and pass rate anomalies.

## Filters

Use the sidebar to select:
- college(s)
- skill(s)
- activity date range

## Data behavior

- If the CSV files in `data/` are empty or missing, the app will generate a representative sample dataset automatically.
- This makes the dashboard reproducible even when source files are not yet populated.

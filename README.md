# Library Management System – Streamlit Dashboard (Level 8)

## Project Description
This project develops an interactive Streamlit dashboard for analyzing historical library sales data. It displays revenue trends, books sold by category, and important sales metrics.

## Objectives
- Analyze historical library sales.
- Visualize monthly revenue trends.
- Compare book category performance.
- Provide interactive filters.
- Display total revenue and books sold.
- Automate tests using GitHub Actions.

## Technologies Used
- Python
- Streamlit
- Pandas
- NumPy
- Plotly
- Pytest
- GitHub Actions

## Dataset
The dataset contains:
- Date
- Book_Category
- Books_Sold
- Revenue

## Dashboard Features
- Total Revenue KPI
- Total Books Sold KPI
- Sales Records KPI
- Date range filter
- Book category filter
- Interactive line and bar charts
- Book sales distribution pie chart
- Filtered sales data table

## Error Handling
The application validates missing files, empty datasets, missing columns, missing values, incorrect data types, and negative values. Errors are recorded in dashboard_errors.log.

## Configuration
Dashboard settings are maintained separately in config.json.

## Automated Testing
Run the tests using:

```bash
python -m pytest -v
```

All 8 test cases passed locally.

## How to Run

Install dependencies:

```bash
pip install -r requirements.txt
```

Launch the dashboard:

```bash
python -m streamlit run app.py
```

Open:

```text
http://localhost:8501
```

Run tests:

```bash
python -m pytest -v
```

## Conclusion
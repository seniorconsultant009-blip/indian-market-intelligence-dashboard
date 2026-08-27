# Indian Market Intelligence Dashboard

Streamlit mini-project for Indian market analytics:
- Add your own NSE stocks
- Day, 1W, 1M, 3M, 6M, 1Y, 3Y, 5Y, 10Y performance
- NIFTY performance
- Top 15 intraday stocks, ranked using 15-minute change, day change and relative volume
- Top 10 ETF screen
- Top 20 mutual-fund data table
- Daily Market Mood Index (0-100)
- Automatic market-mood conclusion
- 15-minute auto refresh option

## Run on Windows

```powershell
cd C:\path\to\Indian_Market_Intelligence_Dashboard
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe -m streamlit run app.py
```

Open the URL shown by Streamlit, normally http://localhost:8501.

## Notes
The project uses yfinance for market data. Public data can be delayed, incomplete, rate-limited, or subject to intraday history restrictions. For production/live trading use a licensed market-data API.

The mutual-fund section is CSV/API-ready. Replace `data/mutual_funds.csv` with current data using columns:
name,nav,return_1y,return_3y,return_5y,return_10y,aum_cr,category

This project is for education and analytics, not investment advice.

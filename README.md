# Quotex Advanced Signals (Demo)

A mobile-friendly technical-analysis dashboard with:
- EMA 9/21/50 trend alignment
- RSI(14), MACD(12,26,9)
- Bollinger Bands (20, 2)
- ATR(14) volatility measure
- Strategy vote/consensus output
- Flask JSON API and Render deployment configuration

## Run locally
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
python app.py
```
Open http://localhost:10000

## Deploy on Render
Push this project to a GitHub repository, then in Render choose **New + -> Blueprint** and select the repository containing `render.yaml`.

## API
POST `/api/analyze` with JSON:
```json
{"candles":[{"open":1.1,"high":1.2,"low":1.0,"close":1.15}]}
```
Provide at least 55 valid OHLC candles.

## Important limitations
This project does not connect to Quotex, fetch live market prices, log in to accounts, or place trades. It analyzes OHLC candles supplied by the user. Demo-generated candles are only for testing the interface. Signals are not guaranteed and must be backtested and paper-traded before any real-money use.

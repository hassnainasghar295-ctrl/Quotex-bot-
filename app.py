from flask import Flask, render_template, request, jsonify
import numpy as np
import pandas as pd
import os

app = Flask(__name__)

def indicators(df):
    close = df["close"]
    high, low = df["high"], df["low"]
    df["ema9"] = close.ewm(span=9, adjust=False).mean()
    df["ema21"] = close.ewm(span=21, adjust=False).mean()
    df["ema50"] = close.ewm(span=50, adjust=False).mean()
    delta = close.diff()
    gain = delta.clip(lower=0).ewm(alpha=1/14, adjust=False).mean()
    loss = (-delta.clip(upper=0)).ewm(alpha=1/14, adjust=False).mean()
    rs = gain / loss.replace(0, np.nan)
    df["rsi"] = 100 - (100 / (1 + rs))
    fast = close.ewm(span=12, adjust=False).mean()
    slow = close.ewm(span=26, adjust=False).mean()
    df["macd"] = fast - slow
    df["macd_signal"] = df["macd"].ewm(span=9, adjust=False).mean()
    mid = close.rolling(20).mean()
    std = close.rolling(20).std()
    df["bb_upper"] = mid + 2 * std
    df["bb_lower"] = mid - 2 * std
    prev_close = close.shift(1)
    tr = pd.concat([(high-low), (high-prev_close).abs(), (low-prev_close).abs()], axis=1).max(axis=1)
    df["atr"] = tr.rolling(14).mean()
    return df

def analyze(rows):
    if not isinstance(rows, list) or len(rows) < 55:
        raise ValueError("At least 55 OHLC candles are required.")
    df = pd.DataFrame(rows)
    required = ["open", "high", "low", "close"]
    if any(c not in df.columns for c in required):
        raise ValueError("Each candle needs open, high, low, close.")
    for c in required:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df = df.dropna(subset=required).reset_index(drop=True)
    if len(df) < 55:
        raise ValueError("Not enough valid candles after data cleaning.")
    if ((df["high"] < df["low"]) | (df["high"] < df["open"]) |
        (df["high"] < df["close"]) | (df["low"] > df["open"]) |
        (df["low"] > df["close"])).any():
        raise ValueError("Invalid OHLC candle values.")
    df = indicators(df)
    x = df.iloc[-1]
    votes = {"trend": 0, "momentum": 0, "mean_reversion": 0}
    if x.ema9 > x.ema21 > x.ema50: votes["trend"] = 1
    elif x.ema9 < x.ema21 < x.ema50: votes["trend"] = -1
    if x.macd > x.macd_signal and x.rsi > 50: votes["momentum"] = 1
    elif x.macd < x.macd_signal and x.rsi < 50: votes["momentum"] = -1
    if x.close < x.bb_lower and x.rsi < 30: votes["mean_reversion"] = 1
    elif x.close > x.bb_upper and x.rsi > 70: votes["mean_reversion"] = -1
    score = sum(votes.values())
    signal = "CALL" if score >= 2 else "PUT" if score <= -2 else "WAIT"
    confidence = round(abs(score) / 3 * 100)
    return {
        "signal": signal, "confidence": confidence, "score": score,
        "strategies": votes,
        "indicators": {
            "price": round(float(x.close), 6),
            "ema9": round(float(x.ema9), 6), "ema21": round(float(x.ema21), 6),
            "ema50": round(float(x.ema50), 6),
            "rsi14": round(float(x.rsi), 2) if pd.notna(x.rsi) else None,
            "macd": round(float(x.macd), 6) if pd.notna(x.macd) else None,
            "atr14": round(float(x.atr), 6) if pd.notna(x.atr) else None,
            "bollinger_upper": round(float(x.bb_upper), 6) if pd.notna(x.bb_upper) else None,
            "bollinger_lower": round(float(x.bb_lower), 6) if pd.notna(x.bb_lower) else None
        },
        "note": "Educational technical analysis only. Not a guaranteed prediction."
    }

@app.get("/")
def home():
    return render_template("index.html")

@app.post("/api/analyze")
def api_analyze():
    try:
        result = analyze(request.get_json(force=True).get("candles", []))
        return jsonify(result)
    except Exception as exc:
        return jsonify({"error": str(exc)}), 400

@app.get("/health")
def health():
    return jsonify({"status": "ok"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))

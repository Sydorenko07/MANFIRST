import yfinance as yf
import pandas as pd
import numpy as np
from flask import Flask, request, jsonify
from flask_cors import CORS
import os

app = Flask(__name__)
CORS(app)

# Функція для RSI
def calculate_rsi(series, period=14):
    delta = series.diff()
    gain = delta.where(delta > 0, 0)
    loss = -delta.where(delta < 0, 0)
    avg_gain = gain.rolling(period).mean()
    avg_loss = loss.rolling(period).mean()
    rs = avg_gain / avg_loss
    return 100 - (100 / (1 + rs))

# Функція для EMA
def calculate_ema(series, period):
    return series.ewm(span=period, adjust=False).mean()

@app.route("/analysis", methods=["POST"])
def analyze():
    try:
        data = request.get_json()
        if not data or "ticker" not in data:
            return jsonify({"error": "No ticker provided"}), 400

        ticker = data["ticker"].strip()
        if not ticker:
            return jsonify({"error": "Ticker is empty"}), 400

        # Завантажуємо дані
        df = yf.download(ticker, period="3mo", interval="1d")
        if df.empty:
            return jsonify({"error": f"No data found for {ticker}"}), 400

        # Розрахунки
        df["EMA20"] = calculate_ema(df["Close"], 20)
        df["EMA50"] = calculate_ema(df["Close"], 50)
        df["RSI"] = calculate_rsi(df["Close"])

        last = df.iloc[-1]

        # Сигнали
        ema_signal = "BUY" if last["EMA20"] > last["EMA50"] else "SELL"
        rsi_signal = (
            "SELL" if last["RSI"] > 70 else
            "BUY" if last["RSI"] < 30 else
            "NEUTRAL"
        )
        final_signal = "BUY" if ema_signal == "BUY" and rsi_signal == "BUY" else "SELL"

        result = {
            "ticker": ticker,
            "indicators": {
                "ema20": float(last["EMA20"]),
                "ema50": float(last["EMA50"]),
                "rsi": float(last["RSI"]),
                "macd": 0.0,     # поки не обчислюємо
                "signal": 0.0,   # поки не обчислюємо
            },
            "analysis": final_signal
        }

        return jsonify(result)

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/", methods=["GET"])
def home():
    return "Backend is running!", 200

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5001))
    app.run(host="0.0.0.0", port=port)

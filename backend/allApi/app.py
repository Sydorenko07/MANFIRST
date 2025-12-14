import yfinance as yf
import pandas as pd
import numpy as np
from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

def calculate_rsi(series, period=14):
    delta = series.diff()
    gain = delta.where(delta > 0, 0)
    loss = -delta.where(delta < 0, 0)
    avg_gain = gain.rolling(period).mean()
    avg_loss = loss.rolling(period).mean()
    rs = avg_gain / avg_loss
    return 100 - (100 / (1 + rs))

def calculate_ema(series, period):
    return series.ewm(span=period, adjust=False).mean()

@app.route("/analysis", methods=["POST"])
def analyze():
    try:
        data = request.get_json()

        if not data or "ticker" not in data:
            return jsonify({"error": "No ticker provided"}), 400

        ticker = data["ticker"]

        # Load data
        # df = yf.download(ticker, period="3mo", interval="1d")
        df = yf.download(ticker, start="2023-01-01", end="2025-12-10", interval="1d")


        if df.empty:
            return jsonify({"error": f"{ticker}: no price data found"}), 400

        # Calculations
        df["EMA20"] = calculate_ema(df["Close"], 20)
        df["EMA50"] = calculate_ema(df["Close"], 50)
        df["RSI"] = calculate_rsi(df["Close"])

        last = df.iloc[-1]

        # Signal logic
        ema_signal = "BUY" if last["EMA20"] > last["EMA50"] else "SELL"
        rsi_signal = (
            "SELL" if last["RSI"] > 70 else 
            "BUY" if last["RSI"] < 30 else 
            "NEUTRAL"
        )

        final_signal = "BUY" if ema_signal == "BUY" and rsi_signal == "BUY" else "SELL"

        result = {
            "ticker": ticker,
            "price": float(last["Close"]),
            "EMA20": float(last["EMA20"]),
            "EMA50": float(last["EMA50"]),
            "RSI": float(last["RSI"]),
            "EMA Signal": ema_signal,
            "RSI Signal": rsi_signal,
            "Final Signal": final_signal,
        }

        return jsonify(result)

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/", methods=["GET"])
def home():
    return "Backend is running!", 200


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5001)

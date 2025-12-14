from flask import Flask, jsonify, request
import yfinance as yf
from flask_cors import CORS
import certifi
import os
import logging
from typing import Tuple, Optional
import shutil
import tempfile

try:
    cert_src = certifi.where()
    cert_dst = os.path.join(tempfile.gettempdir(), 'cacert.pem')
    shutil.copyfile(cert_src, cert_dst)
    os.environ['REQUESTS_CA_BUNDLE'] = cert_dst
    os.environ['CURL_CA_BUNDLE'] = cert_dst
    os.environ['SSL_CERT_FILE'] = cert_dst
except Exception:
    os.environ['REQUESTS_CA_BUNDLE'] = certifi.where()

app = Flask(__name__)
CORS(app)
logging.basicConfig(level=logging.INFO)
app.logger.setLevel(logging.INFO)
forex = ["EURUSD=X", "GBPUSD=X", "USDJPY=X", "AUDUSD=X", "USDCAD=X", "USDCHF=X", "NZDUSD=X", "EURGBP=X", "EURJPY=X", "GBPJPY=X"]


@app.get("/")
def home():
    return "API працює! Використовуй /api/coins, /get-crypto або /get-stock"

@app.get("/favicon.ico")
def favicon():
    return "", 204

@app.get("/api/coins")
def get_coins():
    result = []
    for c in forex:
        try:
            price, ema20, ema50 = fetch_price_with_ema(c)
            if price is not None:
                result.append({
                    "symbol": c,
                    "price": price,
                    "EMA20": ema20,
                    "EMA50": ema50
                })
        except Exception as e:
            app.logger.exception("Error fetching coin %s: %s", c, e)
    return jsonify(result)

@app.get("/get-crypto")
def get_crypto():
    symbol = request.args.get('symbol', '')
    symbol = clean_symbol(symbol)
    if not symbol:
        return jsonify({"error": "query param 'symbol' is required"}), 400
    try:
        price, ema20, ema50 = fetch_price_with_ema(symbol)
        if price is None:
            return jsonify({"error": f"{symbol}: no price data found"}), 404
        return jsonify({"symbol": symbol, "price": price, "EMA20": ema20, "EMA50": ema50})
    except Exception as e:
        app.logger.exception("Error in /get-crypto for %s", symbol)
        return jsonify({"error": str(e)}), 500

@app.get("/get-stock")
def get_stock():
    symbol = request.args.get('symbol', '')
    symbol = clean_symbol(symbol)
    if not symbol:
        return jsonify({"error": "query param 'symbol' is required"}), 400
    try:
        price, ema20, ema50 = fetch_price_with_ema(symbol)
        if price is None:
            return jsonify({"error": f"{symbol}: no price data found"}), 404
        return jsonify({"symbol": symbol, "price": price, "EMA20": ema20, "EMA50": ema50})
    except Exception as e:
        app.logger.exception("Error in /get-stock for %s", symbol)
        return jsonify({"error": str(e)}), 500

def clean_symbol(symbol: str) -> str:
    if not symbol:
        return ""
    s = symbol.strip()
    s = s.replace("$", "").replace("\\", "").replace("/", "")
    return s.upper()

def fetch_price_with_ema(symbol: str) -> Tuple[Optional[float], Optional[float], Optional[float]]:
    if not symbol:
        return None, None, None
    ticker = yf.Ticker(symbol)
    periods = ["1d", "5d", "10d", "30d", "60d"]
    for period in periods:
        try:
            data = ticker.history(period=period)
            if data is None or data.empty or "Close" not in data.columns:
                continue
            closes = data["Close"].dropna()
            if closes.empty:
                continue
            price = round(float(closes.iloc[-1]), 2)
            ema20 = round(closes.ewm(span=20, adjust=False).mean().iloc[-1], 2) if len(closes) >= 20 else None
            ema50 = round(closes.ewm(span=50, adjust=False).mean().iloc[-1], 2) if len(closes) >= 50 else None
            return price, ema20, ema50
        except Exception:
            app.logger.debug("history() failed for %s period=%s", symbol, period, exc_info=True)
    try:
        fast = getattr(ticker, 'fast_info', None)
        if isinstance(fast, dict):
            price = fast.get('last_price') or fast.get('lastClose') or fast.get('previousClose')
            if price:
                return round(float(price), 2), None, None
    except Exception:
        app.logger.debug("fast_info failed for %s", symbol, exc_info=True)
    try:
        info = getattr(ticker, 'info', None) or {}
        price = info.get('regularMarketPrice') or info.get('previousClose') or info.get('currentPrice')
        if price:
            return round(float(price), 2), None, None
    except Exception:
        app.logger.debug("info failed for %s", symbol, exc_info=True)
    return None, None, None

import os

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5003))
    app.run(host="0.0.0.0", port=port)


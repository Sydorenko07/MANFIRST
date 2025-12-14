# import os
# import certifi
# import yfinance as yf
# import pandas as pd
# import matplotlib.pyplot as plt
# import tkinter as tk
# from tkinter import simpledialog

# os.environ['SSL_CERT_FILE'] = certifi.where()


# def get_macd(data, short_period=12, long_period=26, signal_period=9):
#     data['EMA_short'] = data['Close'].ewm(span=short_period, adjust=False).mean()
#     data['EMA_long'] = data['Close'].ewm(span=long_period, adjust=False).mean()

#     data['MACD'] = data['EMA_short'] - data['EMA_long']
#     data['Signal'] = data['MACD'].ewm(span=signal_period, adjust=False).mean()
#     data['Hist'] = data['MACD'] - data['Signal']

#     if data['MACD'].iloc[-2] < data['Signal'].iloc[-2] and data['MACD'].iloc[-1] > data['Signal'].iloc[-1]:
#         signal_macd = "BUY (MACD перетнув Signal знизу вверх)"
#     elif data['MACD'].iloc[-2] > data['Signal'].iloc[-2] and data['MACD'].iloc[-1] < data['Signal'].iloc[-1]:
#         signal_macd = "SELL (MACD перетнув Signal зверху вниз)"
#     else:
#         signal_macd = "Тренд без сигнала"

#     return data, signal_macd


# def get_rsi(data, period=14):
#     difference = data['Close'].diff()
#     gain = difference.clip(lower=0)
#     loss = -difference.clip(upper=0)

#     avg_gain = gain.rolling(window=period).mean()
#     avg_loss = loss.rolling(window=period).mean()

#     rs = avg_gain / avg_loss
#     rsi = 100 - (100 / (1 + rs))
#     return rsi


# def ema20_50():
#     root = tk.Tk()
#     root.withdraw()

#     Ychoise = simpledialog.askstring(
#         "Введення монети",
#         "Введи тикер монети/акції (наприклад BTC-USD або AAPL):"
#     )

#     if not Ychoise:
#         print(" Тикер не введений")
#         return

#     data = yf.download(Ychoise, period="6mo", interval="1d")

#     if data.empty:
#         print(" Дані не завантажились. Перевір тикер або інтернет.")
#         return

#     data['EMA20'] = data['Close'].ewm(span=20, adjust=False).mean()
#     data['EMA50'] = data['Close'].ewm(span=50, adjust=False).mean()
#     data['RSI14'] = get_rsi(data)

#     ema_tod20 = data['EMA20'].iloc[-1]
#     ema_tod50 = data['EMA50'].iloc[-1]
#     rsi_tod = data['RSI14'].iloc[-1]

#     data, signal_macd = get_macd(data)

#     if ema_tod20 > ema_tod50 and rsi_tod < 30:
#         signal = "Сильний BUY (EMA20 вище EMA50 і RSI < 30)"
#     elif ema_tod20 < ema_tod50 and rsi_tod > 70:
#         signal = "Сильний SELL (EMA20 нижче EMA50 і RSI > 70)"
#     elif ema_tod20 > ema_tod50:
#         signal = "Тренд вгору"
#     elif ema_tod20 < ema_tod50:
#         signal = "Тренд вниз"
#     else:
#         signal = "Бічний рух "

#     print("\n ОСТАННІ ЗНАЧЕННЯ:")
#     print(f"EMA20: {ema_tod20}")
#     print(f"EMA50: {ema_tod50}")
#     print(f"RSI14: {rsi_tod:.2f}")
#     print(f"СИГНАЛ: {signal}")
#     print(f"MACD СИГНАЛ: {signal_macd}\n")

#     plt.figure(figsize=(12, 6))
#     plt.plot(data['Close'], label=f'{Ychoise} Close')
#     plt.plot(data['EMA20'], label='EMA20')
#     plt.plot(data['EMA50'], label='EMA50')
#     plt.title(f'{Ychoise} Price with EMA20 and EMA50')
#     plt.xlabel('Date')
#     plt.ylabel('Price')
#     plt.legend()
#     plt.grid(True)
#     plt.show()

#     plt.figure(figsize=(12, 4))
#     plt.plot(data['MACD'], label='MACD')
#     plt.plot(data['Signal'], label='Signal')
#     plt.bar(data.index, data['Hist'], label='Histogram')
#     plt.title(f'{Ychoise} MACD')
#     plt.xlabel('Date')
#     plt.ylabel('MACD')
#     plt.legend()
#     plt.grid(True)
#     plt.show()

# ema20_50()

# інший api 


import pandas as pd
import matplotlib.pyplot as plt
import tkinter as tk
from tkinter import simpledialog
from alpha_vantage.timeseries import TimeSeries

API_KEY = "DU6KSHZ5F36VRE4L"

def get_macd(data, short_period=12, long_period=26, signal_period=9):
    data['EMA_short'] = data['Close'].ewm(span=short_period, adjust=False).mean()
    data['EMA_long'] = data['Close'].ewm(span=long_period, adjust=False).mean()
    data['MACD'] = data['EMA_short'] - data['EMA_long']
    data['Signal'] = data['MACD'].ewm(span=signal_period, adjust=False).mean()
    data['Hist'] = data['MACD'] - data['Signal']

    if data['MACD'].iloc[-2] < data['Signal'].iloc[-2] and data['MACD'].iloc[-1] > data['Signal'].iloc[-1]:
        signal_macd = "BUY (MACD перетнув Signal знизу вверх)"
    elif data['MACD'].iloc[-2] > data['Signal'].iloc[-2] and data['MACD'].iloc[-1] < data['Signal'].iloc[-1]:
        signal_macd = "SELL (MACD перетнув Signal зверху вниз)"
    else:
        signal_macd = "Тренд без сигнала"

    return data, signal_macd

def get_rsi(data, period=14):
    difference = data['Close'].diff()
    gain = difference.clip(lower=0)
    loss = -difference.clip(upper=0)
    avg_gain = gain.rolling(window=period).mean()
    avg_loss = loss.rolling(window=period).mean()
    rs = avg_gain / avg_loss
    rsi = 100 - (100 / (1 + rs))
    return rsi

def ema20_50():
    root = tk.Tk()
    root.withdraw()

    Ychoice = simpledialog.askstring(
        "Введення монети",
        "Введи тикер монети/акції (наприклад BTC-USD або AAPL):"
    )

    if not Ychoice:
        print("Тикер не введений")
        return

    ts = TimeSeries(key=API_KEY, output_format='pandas')
    try:
        data, meta = ts.get_daily(symbol=Ychoice, outputsize='compact')
        if data.empty:
            print("Дані не завантажились. Перевір тикер або інтернет.")
            return
        # Alpha Vantage дає колонки: '1. open', '2. high', '3. low', '4. close', '5. volume'
        data = data.rename(columns={'4. close': 'Close'})
        data = data.sort_index()  # щоб дати були по зростанню
    except Exception as e:
        print("Помилка при завантаженні:", e)
        return

    data['EMA20'] = data['Close'].ewm(span=20, adjust=False).mean()
    data['EMA50'] = data['Close'].ewm(span=50, adjust=False).mean()
    data['RSI14'] = get_rsi(data)

    ema_tod20 = data['EMA20'].iloc[-1]
    ema_tod50 = data['EMA50'].iloc[-1]
    rsi_tod = data['RSI14'].iloc[-1]

    data, signal_macd = get_macd(data)

    if ema_tod20 > ema_tod50 and rsi_tod < 30:
        signal = "Сильний BUY (EMA20 вище EMA50 і RSI < 30)"
    elif ema_tod20 < ema_tod50 and rsi_tod > 70:
        signal = "Сильний SELL (EMA20 нижче EMA50 і RSI > 70)"
    elif ema_tod20 > ema_tod50:
        signal = "Тренд вгору"
    elif ema_tod20 < ema_tod50:
        signal = "Тренд вниз"
    else:
        signal = "Бічний рух"

    print("\nОСТАННІ ЗНАЧЕННЯ:")
    print(f"EMA20: {ema_tod20}")
    print(f"EMA50: {ema_tod50}")
    print(f"RSI14: {rsi_tod:.2f}")
    print(f"СИГНАЛ: {signal}")
    print(f"MACD СИГНАЛ: {signal_macd}\n")

    # Графік ціни + EMA
    plt.figure(figsize=(12, 6))
    plt.plot(data['Close'], label=f'{Ychoice} Close')
    plt.plot(data['EMA20'], label='EMA20')
    plt.plot(data['EMA50'], label='EMA50')
    plt.title(f'{Ychoice} Price with EMA20 and EMA50')
    plt.xlabel('Date')
    plt.ylabel('Price')
    plt.legend()
    plt.grid(True)
    plt.show()

    # Графік MACD
    plt.figure(figsize=(12, 4))
    plt.plot(data['MACD'], label='MACD')
    plt.plot(data['Signal'], label='Signal')
    plt.bar(data.index, data['Hist'], label='Histogram')
    plt.title(f'{Ychoice} MACD')
    plt.xlabel('Date')
    plt.ylabel('MACD')
    plt.legend()
    plt.grid(True)
    plt.show()

ema20_50()

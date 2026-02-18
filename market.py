import yfinance as yf
import pandas as pd

def get_market_regime():
    symbol = "^NSEI"
    df = yf.download(symbol, period="6mo", interval="1d")

    # Fix multi-level columns
    if hasattr(df.columns, 'levels'):
        df.columns = df.columns.get_level_values(0)

    df.dropna(inplace=True)

    # ===== Indicators =====
    df["ema50"] = df["Close"].ewm(span=50, adjust=False).mean()
    df["ema200"] = df["Close"].ewm(span=200, adjust=False).mean()

    # RSI
    delta = df["Close"].diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    rs = gain.rolling(14).mean() / loss.rolling(14).mean()
    df["rsi"] = 100 - (100 / (1 + rs))

    # Latest values
    close = float(df["Close"].iloc[-1])
    ema50 = float(df["ema50"].iloc[-1])
    ema200 = float(df["ema200"].iloc[-1])
    rsi = float(df["rsi"].iloc[-1])
    recent_high = float(df["High"].rolling(20).max().iloc[-1])

    # ===== Scoring =====
    score = 0

    # Trend alignment
    if ema50 > ema200:
        score += 25

    # Price strength
    if close > ema50:
        score += 20

    # Market structure
    if close >= recent_high * 0.95:
        score += 20

    # Momentum
    if 50 <= rsi <= 65:
        score += 15

    # ===== Regime Classification =====
    if score >= 60:
        regime = "Bullish"
    elif score >= 40:
        regime = "Neutral"
    else:
        regime = "Bearish"

    return {
        "market_regime": regime,
        "market_score": score
    }

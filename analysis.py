import yfinance as yf
from sector_map import SECTOR_MAP


# ==============================
# Relative Strength vs NIFTY
# ==============================
def calculate_relative_strength(stock_df):
    try:
        nifty = yf.download("^NSEI", period="3mo", interval="1d")

        if hasattr(nifty.columns, 'levels'):
            nifty.columns = nifty.columns.get_level_values(0)

        nifty.dropna(inplace=True)

        length = min(len(stock_df), len(nifty))

        stock_return = stock_df["Close"].iloc[-1] / stock_df["Close"].iloc[-length]
        nifty_return = nifty["Close"].iloc[-1] / nifty["Close"].iloc[-length]

        rs_value = stock_return / nifty_return

        if rs_value > 1.05:
            return "Strong", float(rs_value)
        elif rs_value > 0.98:
            return "Neutral", float(rs_value)
        else:
            return "Weak", float(rs_value)

    except:
        return "Neutral", 1.0


# ==============================
# Sector Strength
# ==============================
def calculate_sector_strength(symbol, stock_df):
    sector = SECTOR_MAP.get(symbol)

    if not sector:
        return "Neutral"

    try:
        nifty = yf.download("^NSEI", period="1mo", interval="1d")

        if hasattr(nifty.columns, 'levels'):
            nifty.columns = nifty.columns.get_level_values(0)

        stock_return = stock_df["Close"].iloc[-1] / stock_df["Close"].iloc[-20]
        nifty_return = nifty["Close"].iloc[-1] / nifty["Close"].iloc[-20]

        strength = stock_return / nifty_return

        if strength > 1.05:
            return "Strong"
        elif strength > 0.98:
            return "Neutral"
        else:
            return "Weak"

    except:
        return "Neutral"


# ==============================
# Main Stock Analysis
# ==============================
def analyze_stock(df, symbol):

    # ===== Trend Structure =====
    df["ema50"] = df["Close"].ewm(span=50, adjust=False).mean()
    df["ema200"] = df["Close"].ewm(span=200, adjust=False).mean()

    close = float(df["Close"].iloc[-1])
    ema50 = float(df["ema50"].iloc[-1])
    ema200 = float(df["ema200"].iloc[-1])
    recent_high = float(df["High"].rolling(20).max().iloc[-1])
    recent_low = float(df["Low"].rolling(20).min().iloc[-1])

    trend_score = 0

    if ema50 > ema200:
        trend_score += 10

    if close > ema50:
        trend_score += 10

    if close >= recent_high * 0.95:
        trend_score += 5

    if trend_score >= 20:
        trend = "Bullish"
    elif trend_score >= 10:
        trend = "Neutral"
    else:
        trend = "Bearish"


    # ===== RSI =====
    delta = df["Close"].diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)

    rs = gain.rolling(14).mean() / loss.rolling(14).mean()
    df["rsi"] = 100 - (100 / (1 + rs))
    rsi_value = float(df["rsi"].iloc[-1])


    # ===== Volume =====
    avg_volume = float(df["Volume"].rolling(20).mean().iloc[-1])
    current_volume = float(df["Volume"].iloc[-1])
    volume_strong = current_volume > (1.5 * avg_volume)


    # ===== Trade Levels =====
    entry = recent_high
    stop_loss = recent_low
    risk = max(entry - stop_loss, 0.01)

    tp1 = entry + risk * 2
    tp2 = entry + risk * 3
    rr = (tp1 - entry) / risk


    # ===== Relative Strength =====
    rs_status, rs_value = calculate_relative_strength(df)

    # ===== Sector Strength =====
    sector_status = calculate_sector_strength(symbol, df)


    # ===== Confluence Score =====
    score = 0

    # Trend
    if trend == "Bullish":
        score += 25
    elif trend == "Neutral":
        score += 10

    # RSI
    if 50 <= rsi_value <= 65:
        score += 15

    # Volume
    if volume_strong:
        score += 15

    # Risk reward
    if rr >= 2:
        score += 20

    # Breakout proximity
    if close >= entry * 0.98:
        score += 25

    # Relative strength
    if rs_status == "Strong":
        score += 15
    elif rs_status == "Neutral":
        score += 5

    # Sector strength
    if sector_status == "Strong":
        score += 10


    # ===== Confidence =====
    if score >= 90:
        confidence = "High"
    elif score >= 70:
        confidence = "Medium"
    else:
        confidence = "Low"


    return {
        "trend": trend,
        "relative_strength": rs_status,
        "rs_value": round(rs_value, 2),
        "sector_strength": sector_status,
        "rsi": round(rsi_value, 2),
        "volume_strong": volume_strong,
        "entry": round(entry, 2),
        "stop_loss": round(stop_loss, 2),
        "tp1": round(tp1, 2),
        "tp2": round(tp2, 2),
        "risk_per_share": round(risk, 2),
        "risk_reward": round(rr, 2),
        "score": score,
        "confidence": confidence
    }

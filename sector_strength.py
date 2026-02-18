import yfinance as yf
from sector_map import SECTOR_MAP

def get_sector_strength(symbol):
    sector = SECTOR_MAP.get(symbol)

    if not sector:
        return "Neutral", 1.0

    # Get stock data
    stock = yf.download(symbol + ".NS", period="1mo", interval="1d")
    nifty = yf.download("^NSEI", period="1mo", interval="1d")

    if hasattr(stock.columns, 'levels'):
        stock.columns = stock.columns.get_level_values(0)
    if hasattr(nifty.columns, 'levels'):
        nifty.columns = nifty.columns.get_level_values(0)

    stock_return = stock["Close"].iloc[-1] / stock["Close"].iloc[0]
    nifty_return = nifty["Close"].iloc[-1] / nifty["Close"].iloc[0]

    strength = stock_return / nifty_return

    if strength > 1.05:
        return "Strong", strength
    elif strength > 0.98:
        return "Neutral", strength
    else:
        return "Weak", strength

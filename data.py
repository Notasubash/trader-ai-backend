import yfinance as yf

def get_stock_data(symbol, period="6mo", interval="1d"):
    ticker = symbol + ".NS"
    df = yf.download(ticker, period=period, interval=interval)

    # Fix for multi-level columns from yfinance
    if isinstance(df.columns, tuple) or hasattr(df.columns, 'levels'):
        df.columns = df.columns.get_level_values(0)

    df.dropna(inplace=True)
    return df

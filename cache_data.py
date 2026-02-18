import os
import pandas as pd
import yfinance as yf
from datetime import datetime

# ===== Settings =====
CACHE_DIR = "cache"
CACHE_DAYS = 1  # refresh after 1 day

# Create cache folder if not exists
if not os.path.exists(CACHE_DIR):
    os.makedirs(CACHE_DIR)


def get_cache_path(symbol):
    return os.path.join(CACHE_DIR, f"{symbol}.csv")


def is_cache_valid(filepath):
    if not os.path.exists(filepath):
        return False

    file_time = datetime.fromtimestamp(os.path.getmtime(filepath))
    age_days = (datetime.now() - file_time).days

    return age_days < CACHE_DAYS


def load_from_cache(symbol):
    path = get_cache_path(symbol)

    if is_cache_valid(path):
        try:
            df = pd.read_csv(path, index_col=0, parse_dates=True)
            return df
        except:
            return None

    return None


def save_to_cache(symbol, df):
    path = get_cache_path(symbol)
    df.to_csv(path)


def get_stock_data_cached(symbol):
    # 1. Try cache
    df = load_from_cache(symbol)
    if df is not None and not df.empty:
        return df

    # 2. Download fresh data
    try:
        ticker = symbol + ".NS"
        df = yf.download(ticker, period="6mo", interval="1d")

        # Fix multi-level columns
        if hasattr(df.columns, 'levels'):
            df.columns = df.columns.get_level_values(0)

        df.dropna(inplace=True)

        # Save to cache
        if not df.empty:
            save_to_cache(symbol, df)

        return df

    except:
        return pd.DataFrame()

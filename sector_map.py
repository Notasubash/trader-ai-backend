import pandas as pd

INDEX_URLS = [
    "https://archives.nseindia.com/content/indices/ind_nifty50list.csv",
    "https://archives.nseindia.com/content/indices/ind_niftynext50list.csv",
    "https://archives.nseindia.com/content/indices/ind_niftymidcap150list.csv",
    "https://archives.nseindia.com/content/indices/ind_niftysmallcap200list.csv"
]


def load_sector_map():
    sector_map = {}

    for url in INDEX_URLS:
        try:
            df = pd.read_csv(url)

            # NSE files contain Industry column
            if "Symbol" in df.columns and "Industry" in df.columns:
                for _, row in df.iterrows():
                    symbol = row["Symbol"]
                    industry = row["Industry"]

                    # Simplify industry into sector groups
                    sector = map_industry_to_sector(industry)
                    sector_map[symbol] = sector

        except Exception:
            continue

    return sector_map


def map_industry_to_sector(industry):
    industry = str(industry).lower()

    if "bank" in industry or "financial" in industry:
        return "FINANCIAL"

    if "it" in industry or "software" in industry or "technology" in industry:
        return "IT"

    if "pharma" in industry or "health" in industry:
        return "PHARMA"

    if "oil" in industry or "gas" in industry or "energy" in industry:
        return "ENERGY"

    if "metal" in industry or "steel" in industry:
        return "METAL"

    if "cement" in industry:
        return "CEMENT"

    if "auto" in industry or "vehicle" in industry:
        return "AUTO"

    if "fmcg" in industry or "consumer" in industry or "food" in industry:
        return "FMCG"

    if "telecom" in industry:
        return "TELECOM"

    if "power" in industry or "utility" in industry:
        return "POWER"

    return "OTHER"


# Load once at startup
SECTOR_MAP = load_sector_map()

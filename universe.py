import pandas as pd

INDEX_URLS = {
    "nifty50": "https://archives.nseindia.com/content/indices/ind_nifty50list.csv",
    "next50": "https://archives.nseindia.com/content/indices/ind_niftynext50list.csv",
    "midcap150": "https://archives.nseindia.com/content/indices/ind_niftymidcap150list.csv",
    "smallcap200": "https://archives.nseindia.com/content/indices/ind_niftysmallcap200list.csv"
}


def fetch_symbols(url):
    try:
        df = pd.read_csv(url)
        return df["Symbol"].tolist()
    except:
        return []


def get_universe(index_name: str):

    index_name = index_name.lower()

    # Single index
    if index_name in INDEX_URLS:
        return fetch_symbols(INDEX_URLS[index_name])

    # All indices combined
    if index_name == "all":
        symbols = set()

        for url in INDEX_URLS.values():
            symbols.update(fetch_symbols(url))

        return list(symbols)

    # Default empty
    return []

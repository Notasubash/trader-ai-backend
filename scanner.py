from universe import get_universe
from cache_data import get_stock_data_cached
from analysis import analyze_stock
from sector_map import SECTOR_MAP

from concurrent.futures import ThreadPoolExecutor, as_completed


def process_symbol(symbol, capital, max_loss_per_trade):
    try:
        df = get_stock_data_cached(symbol)

        if df is None or df.empty or len(df) < 100:
            return None

        analysis = analyze_stock(df, symbol)

        # Filter weak setups
        if analysis["score"] < 70:
            return None

        entry = analysis["entry"]
        risk_per_share = analysis["risk_per_share"]

        if risk_per_share <= 0:
            return None

        # Position sizing (risk based)
        quantity = int(max_loss_per_trade / risk_per_share)

        if quantity <= 0:
            return None

        capital_required = quantity * entry

        if capital_required > capital:
            return None

        # Get actual sector
        sector_name = SECTOR_MAP.get(symbol, "OTHER")

        return {
            "symbol": symbol,
            "sector": sector_name,
            "score": analysis["score"],
            "trend": analysis["trend"],
            "relative_strength": analysis["relative_strength"],
            "sector_strength": analysis["sector_strength"],
            "confidence": analysis["confidence"],
            "entry": entry,
            "stop_loss": analysis["stop_loss"],
            "tp1": analysis["tp1"],
            "tp2": analysis["tp2"],
            "risk_per_share": risk_per_share,
            "quantity": quantity,
            "capital_required": round(capital_required, 2)
        }

    except Exception:
        return None


def scan_market(capital, risk_percent, index_name):
    symbols = get_universe(index_name)
    results = []

    max_loss_per_trade = capital * (risk_percent / 100)

    # Parallel workers (safe for Yahoo)
    max_workers = 6

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = [
            executor.submit(process_symbol, symbol, capital, max_loss_per_trade)
            for symbol in symbols
        ]

        for future in as_completed(futures):
            result = future.result()
            if result:
                results.append(result)

    # Sort by score
    results = sorted(results, key=lambda x: x["score"], reverse=True)

    # Return top opportunities
    return results[:15]

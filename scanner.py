from universe import get_universe
from cache_data import get_stock_data_cached
from analysis import analyze_stock
from sector_map import SECTOR_MAP

from concurrent.futures import ThreadPoolExecutor, as_completed


def process_symbol(symbol, capital, max_loss_per_trade,
                   min_score, min_rr, only_strong_rs):

    try:
        df = get_stock_data_cached(symbol)

        if df is None or df.empty or len(df) < 100:
            return None

        analysis = analyze_stock(df, symbol)

        # ===== Basic Filters =====
        if analysis["score"] < min_score:
            return None

        if only_strong_rs and analysis["relative_strength"] != "Strong":
            return None

        entry = analysis["entry"]
        risk_per_share = analysis["risk_per_share"]

        if risk_per_share <= 0:
            return None

        # ===== Position sizing (risk based) =====
        quantity = int(max_loss_per_trade / risk_per_share)
        if quantity <= 0:
            return None

        capital_required = quantity * entry
        if capital_required > capital:
            return None

        # ===== Trade Quality Metrics =====
        risk_amount = quantity * risk_per_share
        reward_amount = quantity * (analysis["tp1"] - entry)
        rr_ratio = reward_amount / risk_amount if risk_amount > 0 else 0

        if rr_ratio < min_rr:
            return None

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
            "capital_required": round(capital_required, 2),
            "risk_amount": round(risk_amount, 2),
            "reward_amount": round(reward_amount, 2),
            "rr_ratio": round(rr_ratio, 2)
        }

    except Exception:
        return None


def scan_market(capital,
                risk_percent,
                index_name,
                min_score=70,
                min_rr=1.5,
                only_strong_rs=False):

    symbols = get_universe(index_name)
    results = []

    max_loss_per_trade = capital * (risk_percent / 100)

    max_workers = 6  # safe for Yahoo

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = [
            executor.submit(
                process_symbol,
                symbol,
                capital,
                max_loss_per_trade,
                min_score,
                min_rr,
                only_strong_rs
            )
            for symbol in symbols
        ]

        for future in as_completed(futures):
            result = future.result()
            if result:
                results.append(result)

    results = sorted(results, key=lambda x: x["score"], reverse=True)

    return results[:20]

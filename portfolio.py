from collections import defaultdict


def allocate_portfolio(
    opportunities,
    total_capital,
    max_trades=5,
    max_capital_per_trade_pct=20
):
    """
    Portfolio Allocation Engine

    Features:
    - Max number of trades
    - Max capital per trade (%)
    - Sector exposure calculation
    - Portfolio risk summary
    """

    # Sort opportunities by score (highest first)
    opportunities = sorted(opportunities, key=lambda x: x["score"], reverse=True)

    selected_trades = []
    used_capital = 0

    # Maximum capital allowed per trade
    max_capital_per_trade = total_capital * (max_capital_per_trade_pct / 100)

    # Sector tracking
    sector_usage = defaultdict(float)

    for trade in opportunities:

        # Stop if max trades reached
        if len(selected_trades) >= max_trades:
            break

        required_capital = trade["capital_required"]
        sector = trade.get("sector", "OTHER")

        # Skip if trade exceeds per-trade capital limit
        if required_capital > max_capital_per_trade:
            continue

        # Skip if total capital exceeded
        if used_capital + required_capital > total_capital:
            continue

        # Accept trade
        selected_trades.append(trade)
        used_capital += required_capital
        sector_usage[sector] += required_capital

    remaining_capital = total_capital - used_capital

    # ============================
    # Sector Exposure (% of used capital)
    # ============================
    if used_capital > 0:
        sector_exposure_pct = {
            sector: round((amount / used_capital) * 100, 2)
            for sector, amount in sector_usage.items()
        }
    else:
        sector_exposure_pct = {}

    # ============================
    # Portfolio Risk Summary
    # ============================
    total_risk = sum(t.get("risk_amount", 0) for t in selected_trades)
    total_reward = sum(t.get("reward_amount", 0) for t in selected_trades)

    portfolio_rr = total_reward / total_risk if total_risk > 0 else 0
    risk_percent = (total_risk / total_capital) * 100 if total_capital > 0 else 0

    return {
        "total_trades": len(selected_trades),
        "capital_used": round(used_capital, 2),
        "capital_remaining": round(remaining_capital, 2),

        # Portfolio Risk Metrics
        "total_risk_value": round(total_risk, 2),
        "total_risk_percent": round(risk_percent, 2),
        "total_reward_value": round(total_reward, 2),
        "portfolio_rr": round(portfolio_rr, 2),

        # Sector Exposure
        "sector_exposure_value": dict(sector_usage),
        "sector_exposure_percent": sector_exposure_pct,

        "selected_trades": selected_trades
    }

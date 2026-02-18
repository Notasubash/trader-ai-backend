def calculate_position(capital, risk_percent, risk_per_share):
    max_risk_amount = capital * (risk_percent / 100)

    if risk_per_share == 0:
        return 0

    quantity = int(max_risk_amount / risk_per_share)
    return quantity

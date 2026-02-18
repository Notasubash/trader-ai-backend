import json
from datetime import datetime
from scanner import scan_market


def run_daily_scan():
    capital = 100000
    risk_percent = 1

    results = scan_market(
        capital=capital,
        risk_percent=risk_percent,
        index_name="all",
        min_score=75,
        min_rr=2
    )

    today = datetime.now().strftime("%Y-%m-%d")

    file_name = f"daily_scan_{today}.json"

    with open(file_name, "w") as f:
        json.dump(results, f, indent=2)

    print("Daily scan saved:", file_name)


if __name__ == "__main__":
    run_daily_scan()

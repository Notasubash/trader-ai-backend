from fastapi import FastAPI, HTTPException, Depends, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from slowapi import Limiter
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from slowapi import _rate_limit_exceeded_handler

from cache_data import get_stock_data_cached
from analysis import analyze_stock
from scanner import scan_market
from portfolio import allocate_portfolio
from market import get_market_regime
from auth import verify_api_key


# ==============================
# Rate Limiter Setup
# ==============================
limiter = Limiter(key_func=get_remote_address)

app = FastAPI(title="Trader AI - Institutional Swing Engine")

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_middleware(SlowAPIMiddleware)


# ==============================
# CORS Configuration
# ==============================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Change to your frontend domain in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==============================
# Request Models
# ==============================

class AnalyzeRequest(BaseModel):
    symbol: str
    capital: float
    risk_percent: float


class ScanRequest(BaseModel):
    capital: float
    risk_percent: float
    index: str

    # Portfolio controls
    max_trades: int = 5
    max_capital_per_trade_pct: float = 20

    # Advanced filters
    min_score: int = 70
    min_rr: float = 1.5
    only_strong_rs: bool = False


# ==============================
# Health Check
# ==============================

@app.get("/")
@limiter.limit("25/minute")
def home(request: Request):
    return {"message": "Trader AI Backend Running"}


# ==============================
# Single Stock Analysis
# ==============================

@app.post("/analyze")
@limiter.limit("10/minute")
def analyze(
    request: Request,
    body: AnalyzeRequest,
    api_key: str = Depends(verify_api_key)
):
    try:
        df = get_stock_data_cached(body.symbol)

        if df is None or df.empty:
            raise HTTPException(status_code=400, detail="No data found")

        result = analyze_stock(df, body.symbol)

        # Market regime influence
        market = get_market_regime()
        result["market_regime"] = market["market_regime"]
        result["market_score"] = market["market_score"]

        result["score"] = round(result["score"] + market["market_score"] * 0.3)

        # Position sizing
        max_loss = body.capital * (body.risk_percent / 100)
        risk_per_share = result["risk_per_share"]

        quantity = int(max_loss / risk_per_share) if risk_per_share > 0 else 0
        capital_required = quantity * result["entry"]

        risk_amount = quantity * risk_per_share
        reward_amount = quantity * (result["tp1"] - result["entry"])
        rr_ratio = reward_amount / risk_amount if risk_amount > 0 else 0

        result["quantity"] = quantity
        result["capital_required"] = round(capital_required, 2)
        result["risk_amount"] = round(risk_amount, 2)
        result["reward_amount"] = round(reward_amount, 2)
        result["rr_ratio"] = round(rr_ratio, 2)

        return result

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ==============================
# Market Scanner
# ==============================

@app.post("/scan")
@limiter.limit("5/minute")
def scan(
    request: Request,
    body: ScanRequest,
    api_key: str = Depends(verify_api_key)
):
    try:
        results = scan_market(
            capital=body.capital,
            risk_percent=body.risk_percent,
            index_name=body.index,
            min_score=body.min_score,
            min_rr=body.min_rr,
            only_strong_rs=body.only_strong_rs
        )

        return {
            "index": body.index,
            "total_opportunities": len(results),
            "filters": {
                "min_score": body.min_score,
                "min_rr": body.min_rr,
                "only_strong_rs": body.only_strong_rs
            },
            "results": results
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ==============================
# Portfolio Builder
# ==============================

@app.post("/portfolio")
@limiter.limit("5/minute")
def build_portfolio(
    request: Request,
    body: ScanRequest,
    api_key: str = Depends(verify_api_key)
):
    try:
        opportunities = scan_market(
            capital=body.capital,
            risk_percent=body.risk_percent,
            index_name=body.index,
            min_score=body.min_score,
            min_rr=body.min_rr,
            only_strong_rs=body.only_strong_rs
        )

        portfolio_result = allocate_portfolio(
            opportunities,
            total_capital=body.capital,
            max_trades=body.max_trades,
            max_capital_per_trade_pct=body.max_capital_per_trade_pct
        )

        return {
            "index": body.index,
            "total_opportunities": len(opportunities),
            "config": body.dict(),
            "portfolio": portfolio_result
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

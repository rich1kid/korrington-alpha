from typing import Dict, Optional
from datetime import datetime, timezone

from engine.data import get_candles, get_price, get_multi_timeframe
from engine.confluence_scorer import score_confluence
from engine.risk_manager import build_risk_params
from engine.killzones import get_current_session


async def generate_signal(symbol: str = "XAUUSD", interval: str = "1h",
                          direction: str = None) -> Dict:
    """Master signal generation function."""
    try:
        # Fetch multi-timeframe data
        mtf = await get_multi_timeframe(symbol, ["15min", "1h", "4h", "1day"])
        candles = mtf.get(interval, [])
        daily_candles = mtf.get("1day", [])

        if not candles:
            return {"signal": "NO_TRADE", "reason": "No candle data available"}

        price = await get_price(symbol)
        if not price:
            price = candles[-1]["close"]

        dt = datetime.now(timezone.utc)

        # Run confluence scoring
        confluence = score_confluence(candles, daily_candles, dt, direction)
        grade = confluence["grade"]
        direction = confluence["direction"]
        score = confluence["total_score"]

        if grade in ("NO_TRADE", "C") or direction == "NO_TRADE":
            return {
                "symbol": symbol,
                "signal": "NO_TRADE",
                "grade": grade,
                "score": score,
                "reason": f"Confluence score {score}/34 — minimum not met",
                "timestamp": dt.isoformat(),
                "price": price
            }

        # Build risk parameters
        risk = build_risk_params(candles, price, direction)
        session = get_current_session(dt)

        # Collect key signal notes
        notes = []
        for layer, data in confluence["breakdown"].items():
            for sig in data.get("signals", []):
                notes.append(sig)

        return {
            "symbol": symbol,
            "signal": direction,
            "grade": grade,
            "score": score,
            "max_score": 34,
            "entry": risk["entry"],
            "sl": risk["sl"],
            "tp": risk["tp"],
            "rr": risk["rr"],
            "lot_size": risk["lot_size"],
            "atr": risk["atr"],
            "confluence": confluence["breakdown"],
            "timestamp": dt.isoformat(),
            "session": session,
            "interval": interval,
            "notes": notes[:10]
        }

    except Exception as e:
        return {"signal": "ERROR", "reason": str(e)}


async def get_analysis(symbol: str = "XAUUSD", interval: str = "1h") -> Dict:
    """Full analysis without signal decision — just raw confluence data."""
    mtf = await get_multi_timeframe(symbol, [interval, "4h", "1day"])
    candles = mtf.get(interval, [])
    daily_candles = mtf.get("1day", [])
    dt = datetime.now(timezone.utc)
    confluence = score_confluence(candles, daily_candles, dt)
    price = await get_price(symbol) or (candles[-1]["close"] if candles else 0)
    return {
        "symbol": symbol,
        "price": price,
        "interval": interval,
        "timestamp": dt.isoformat(),
        "session": get_current_session(dt),
        "confluence": confluence
    }

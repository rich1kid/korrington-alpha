from typing import Dict, List, Optional
from engine.indicators import compute_atr, get_latest
import os


MAX_RISK_PCT = float(os.environ.get("MAX_RISK_PCT", "0.01"))
ACCOUNT_BALANCE = float(os.environ.get("ACCOUNT_BALANCE", "10000"))


def calculate_sl(entry: float, atr: float, direction: str, multiplier: float = 1.5) -> float:
    if direction == "BUY":
        return round(entry - atr * multiplier, 2)
    return round(entry + atr * multiplier, 2)


def calculate_tp(entry: float, sl: float, direction: str, rr: float = 2.5) -> float:
    risk = abs(entry - sl)
    if direction == "BUY":
        return round(entry + risk * rr, 2)
    return round(entry - risk * rr, 2)


def calculate_position_size(balance: float, risk_pct: float, entry: float, sl: float,
                             pip_value: float = 1.0) -> float:
    """Calculate lot size based on risk percentage."""
    risk_amount = balance * risk_pct
    sl_distance = abs(entry - sl)
    if sl_distance == 0:
        return 0.01
    # For XAU/USD: 1 lot = 100 oz, pip value ~$1 per 0.01 move per 0.01 lot
    # Approximate: lots = risk_amount / (sl_distance * 100)
    lots = risk_amount / (sl_distance * 100)
    lots = round(max(0.01, min(lots, 10.0)), 2)
    return lots


def check_rr(entry: float, sl: float, tp: float) -> float:
    risk = abs(entry - sl)
    reward = abs(tp - entry)
    return round(reward / risk, 2) if risk > 0 else 0


def daily_pnl(trades: List[Dict], starting_balance: float) -> Dict:
    total_pnl = sum(t.get("pnl", 0) for t in trades)
    pct = (total_pnl / starting_balance * 100) if starting_balance > 0 else 0
    return {"total_pnl": round(total_pnl, 2), "pct": round(pct, 2), "trade_count": len(trades)}


def build_risk_params(candles: List[Dict], entry: float, direction: str,
                      balance: float = None, risk_pct: float = None) -> Dict:
    balance = balance or ACCOUNT_BALANCE
    risk_pct = risk_pct or MAX_RISK_PCT
    atrs = compute_atr(candles)
    atr = get_latest(atrs, entry * 0.005)
    sl = calculate_sl(entry, atr, direction)
    tp = calculate_tp(entry, sl, direction)
    lots = calculate_position_size(balance, risk_pct, entry, sl)
    rr = check_rr(entry, sl, tp)
    return {
        "entry": entry, "sl": sl, "tp": tp,
        "lot_size": lots, "rr": rr, "atr": round(atr, 2),
        "risk_amount": round(balance * risk_pct, 2),
        "direction": direction
    }

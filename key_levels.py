from typing import List, Dict, Tuple, Optional
from datetime import datetime, timezone


def get_pdh_pdl(daily_candles: List[Dict]) -> Dict:
    if len(daily_candles) < 2:
        return {}
    prev = daily_candles[-2]
    return {"PDH": prev["high"], "PDL": prev["low"], "datetime": prev["datetime"]}


def get_pwh_pwl(daily_candles: List[Dict]) -> Dict:
    if len(daily_candles) < 7:
        return {}
    week = daily_candles[-7:-1]
    return {"PWH": max(c["high"] for c in week), "PWL": min(c["low"] for c in week)}


def get_pmh_pml(daily_candles: List[Dict]) -> Dict:
    if len(daily_candles) < 22:
        return {}
    month = daily_candles[-22:-1]
    return {"PMH": max(c["high"] for c in month), "PML": min(c["low"] for c in month)}


def get_midnight_open(candles: List[Dict]) -> Optional[float]:
    """00:00 EST price level."""
    for c in reversed(candles):
        try:
            dt_str = c["datetime"]
            if "00:00" in dt_str or dt_str.endswith("T05:00:00"):
                return c["open"]
        except Exception:
            pass
    return None


def get_round_numbers(price: float, step: float = 50.0) -> List[float]:
    """Nearest psychological round numbers for XAU/USD."""
    import math
    base = math.floor(price / step) * step
    return [base - step, base, base + step, base + 2 * step]


def is_near_level(price: float, level: float, tolerance: float = 0.002) -> bool:
    if level == 0:
        return False
    return abs(price - level) / level < tolerance


def score_key_levels(daily_candles: List[Dict], candles: List[Dict], price: float) -> Tuple[int, List[str]]:
    score = 0
    signals = []
    pdh_pdl = get_pdh_pdl(daily_candles)
    if pdh_pdl:
        if is_near_level(price, pdh_pdl.get("PDH", 0)):
            score += 1
            signals.append(f"Near PDH {pdh_pdl['PDH']:.2f}")
        if is_near_level(price, pdh_pdl.get("PDL", 0)):
            score += 1
            signals.append(f"Near PDL {pdh_pdl['PDL']:.2f}")
    rounds = get_round_numbers(price)
    for r in rounds:
        if is_near_level(price, r, tolerance=0.001):
            score += 1
            signals.append(f"Near round number {r:.0f}")
            break
    pwh_pwl = get_pwh_pwl(daily_candles)
    if pwh_pwl:
        if is_near_level(price, pwh_pwl.get("PWH", 0)):
            score += 1
            signals.append(f"Near PWH {pwh_pwl['PWH']:.2f}")
        if is_near_level(price, pwh_pwl.get("PWL", 0)):
            score += 1
            signals.append(f"Near PWL {pwh_pwl['PWL']:.2f}")
    return min(score, 2), signals

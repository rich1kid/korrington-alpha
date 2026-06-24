from typing import Dict, List, Optional, Tuple


FIB_RATIOS = [0.0, 0.236, 0.382, 0.5, 0.618, 0.705, 0.786, 1.0]
FIB_EXTENSIONS = [-0.27, -0.618, -1.0, -1.618, -2.618]


def get_fib_levels(swing_high: float, swing_low: float) -> Dict[str, float]:
    rng = swing_high - swing_low
    levels = {}
    for ratio in FIB_RATIOS:
        levels[str(ratio)] = swing_high - rng * ratio
    return levels


def get_fib_extensions(swing_high: float, swing_low: float) -> Dict[str, float]:
    rng = swing_high - swing_low
    ext = {}
    for ratio in FIB_EXTENSIONS:
        ext[str(ratio)] = swing_low + rng * abs(ratio) if ratio < 0 else swing_high + rng * ratio
    return ext


def nearest_fib_level(price: float, fibs: Dict[str, float], tolerance: float = 0.002) -> Optional[Tuple[str, float]]:
    for label, level in fibs.items():
        if level == 0:
            continue
        if abs(price - level) / level < tolerance:
            return label, level
    return None


def score_fibonacci(swings: List[Dict], price: float, direction: str) -> Tuple[int, List[str]]:
    score = 0
    signals = []
    if not swings:
        return 0, []
    highs = [s["price"] for s in swings if s["type"] == "high"]
    lows = [s["price"] for s in swings if s["type"] == "low"]
    if not highs or not lows:
        return 0, []
    sh, sl = max(highs[-3:]), min(lows[-3:])
    fibs = get_fib_levels(sh, sl)
    match = nearest_fib_level(price, fibs)
    if match:
        label, level = match
        score += 1
        signals.append(f"Price at Fib {label} ({level:.2f})")
        # Extra point for key ICT levels
        if label in ("0.618", "0.705", "0.786"):
            score += 1
            signals.append(f"Key OTE Fib level: {label}")
    return min(score, 2), signals

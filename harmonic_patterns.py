from typing import List, Dict, Tuple, Optional


HARMONIC_RATIOS = {
    "gartley":    {"AB": (0.618, 0.618), "BC": (0.382, 0.886), "CD": (0.786, 0.786), "XD": (0.786, 0.786)},
    "bat":        {"AB": (0.382, 0.500), "BC": (0.382, 0.886), "CD": (0.886, 0.886), "XD": (0.886, 0.886)},
    "crab":       {"AB": (0.382, 0.618), "BC": (0.382, 0.886), "CD": (1.618, 1.618), "XD": (1.618, 1.618)},
    "deep_crab":  {"AB": (0.886, 0.886), "BC": (0.382, 0.886), "CD": (1.618, 1.618), "XD": (1.618, 1.618)},
    "butterfly":  {"AB": (0.786, 0.786), "BC": (0.382, 0.886), "CD": (1.272, 1.618), "XD": (1.272, 1.618)},
    "shark":      {"AB": (0.446, 0.618), "BC": (1.130, 1.618), "CD": (0.886, 1.130), "XD": (0.886, 1.130)},
    "cypher":     {"AB": (0.382, 0.618), "BC": (1.130, 1.414), "CD": (0.786, 0.786), "XD": (0.786, 0.786)},
}


def _ratio_in_range(actual: float, lo: float, hi: float, tol: float = 0.05) -> bool:
    return (lo - tol) <= actual <= (hi + tol)


def _check_harmonic(X, A, B, C, D, pattern_ratios, tol=0.05) -> bool:
    XA = abs(A - X)
    AB = abs(B - A)
    BC = abs(C - B)
    CD = abs(D - C)
    XD = abs(D - X)
    if XA == 0:
        return False
    ab_ratio = AB / XA
    bc_ratio = BC / AB if AB > 0 else 0
    cd_ratio = CD / BC if BC > 0 else 0
    xd_ratio = XD / XA
    r = pattern_ratios
    return (
        _ratio_in_range(ab_ratio, r["AB"][0], r["AB"][1], tol) and
        _ratio_in_range(bc_ratio, r["BC"][0], r["BC"][1], tol) and
        _ratio_in_range(cd_ratio, r["CD"][0], r["CD"][1], tol) and
        _ratio_in_range(xd_ratio, r["XD"][0], r["XD"][1], tol)
    )


def detect_harmonic_patterns(candles: List[Dict], swings: List[Dict]) -> List[Dict]:
    patterns = []
    if len(swings) < 5:
        return patterns

    # Use last N swing points to form XABCD
    for i in range(len(swings) - 4):
        pts = swings[i:i + 5]
        prices = [p["price"] for p in pts]
        X, A, B, C, D = prices
        # Determine direction
        bullish = A < X and B > A and C < B and D > C
        bearish = A > X and B < A and C > B and D < C
        if not bullish and not bearish:
            continue
        direction = "bull" if bullish else "bear"
        for name, ratios in HARMONIC_RATIOS.items():
            if _check_harmonic(X, A, B, C, D, ratios):
                prz = D  # Potential Reversal Zone
                patterns.append({
                    "pattern": name, "direction": direction,
                    "PRZ": prz, "X": X, "A": A, "B": B, "C": C, "D": D,
                    "index": pts[4]["index"], "datetime": pts[4]["datetime"]
                })

    # ABCD Pattern (simpler: AB=CD)
    for i in range(len(swings) - 3):
        pts = swings[i:i + 4]
        A, B, C, D = [p["price"] for p in pts]
        AB = abs(B - A)
        CD = abs(D - C)
        if AB > 0 and abs(AB - CD) / AB < 0.05:
            direction = "bull" if D < C else "bear"
            patterns.append({
                "pattern": "abcd", "direction": direction,
                "PRZ": D, "A": A, "B": B, "C": C, "D": D,
                "index": pts[3]["index"], "datetime": pts[3]["datetime"]
            })

    return patterns


def score_harmonics(candles: List[Dict], swings: List[Dict], price: float, direction: str) -> Tuple[int, List[str]]:
    score = 0
    signals = []
    try:
        patterns = detect_harmonic_patterns(candles, swings)
    except Exception:
        return 0, []
    expected = "bull" if direction == "BUY" else "bear"
    recent = [p for p in patterns if p.get("index", 0) >= len(swings) - 5]
    for p in recent:
        if p["direction"] == expected:
            prz = p["PRZ"]
            if abs(price - prz) / prz < 0.005:
                score += 3
                signals.append(f"{p['pattern'].upper()} harmonic at PRZ {prz:.2f}")
            else:
                score += 1
                signals.append(f"{p['pattern'].upper()} harmonic detected (PRZ {prz:.2f})")
            break
    return min(score, 3), signals

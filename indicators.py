from typing import List, Dict, Tuple
import numpy as np


def compute_ema(values: List[float], period: int) -> List[float]:
    if len(values) < period:
        return []
    ema = []
    k = 2 / (period + 1)
    ema.append(sum(values[:period]) / period)
    for v in values[period:]:
        ema.append(v * k + ema[-1] * (1 - k))
    return ema


def compute_rsi(closes: List[float], period: int = 14) -> List[float]:
    if len(closes) < period + 1:
        return []
    deltas = [closes[i] - closes[i - 1] for i in range(1, len(closes))]
    gains = [max(d, 0) for d in deltas]
    losses = [abs(min(d, 0)) for d in deltas]
    avg_gain = sum(gains[:period]) / period
    avg_loss = sum(losses[:period]) / period
    rsi_values = []
    for i in range(period, len(deltas)):
        avg_gain = (avg_gain * (period - 1) + gains[i]) / period
        avg_loss = (avg_loss * (period - 1) + losses[i]) / period
        rs = avg_gain / avg_loss if avg_loss != 0 else 100
        rsi_values.append(100 - (100 / (1 + rs)))
    return rsi_values


def compute_macd(closes: List[float], fast: int = 12, slow: int = 26, signal: int = 9) -> Dict:
    if len(closes) < slow + signal:
        return {"macd": [], "signal": [], "histogram": []}
    ema_fast = compute_ema(closes, fast)
    ema_slow = compute_ema(closes, slow)
    min_len = min(len(ema_fast), len(ema_slow))
    macd_line = [ema_fast[-(min_len - i)] - ema_slow[-(min_len - i)] for i in range(min_len)]
    signal_line = compute_ema(macd_line, signal)
    min_sig = min(len(macd_line), len(signal_line))
    histogram = [macd_line[-(min_sig - i)] - signal_line[-(min_sig - i)] for i in range(min_sig)]
    return {"macd": macd_line, "signal": signal_line, "histogram": histogram}


def compute_atr(candles: List[Dict], period: int = 14) -> List[float]:
    if len(candles) < period + 1:
        return []
    trs = []
    for i in range(1, len(candles)):
        c = candles[i]
        prev_close = candles[i - 1]["close"]
        tr = max(c["high"] - c["low"], abs(c["high"] - prev_close), abs(c["low"] - prev_close))
        trs.append(tr)
    atrs = [sum(trs[:period]) / period]
    for tr in trs[period:]:
        atrs.append((atrs[-1] * (period - 1) + tr) / period)
    return atrs


def compute_bollinger_bands(closes: List[float], period: int = 20, std_dev: float = 2.0) -> Dict:
    if len(closes) < period:
        return {"upper": [], "middle": [], "lower": []}
    upper, middle, lower = [], [], []
    for i in range(period - 1, len(closes)):
        window = closes[i - period + 1:i + 1]
        sma = sum(window) / period
        std = (sum((x - sma) ** 2 for x in window) / period) ** 0.5
        middle.append(sma)
        upper.append(sma + std_dev * std)
        lower.append(sma - std_dev * std)
    return {"upper": upper, "middle": middle, "lower": lower}


def compute_stochastic(candles: List[Dict], k_period: int = 14, d_period: int = 3) -> Dict:
    if len(candles) < k_period:
        return {"k": [], "d": []}
    k_values = []
    for i in range(k_period - 1, len(candles)):
        window = candles[i - k_period + 1:i + 1]
        highest = max(c["high"] for c in window)
        lowest = min(c["low"] for c in window)
        close = candles[i]["close"]
        k = ((close - lowest) / (highest - lowest) * 100) if highest != lowest else 50
        k_values.append(k)
    d_values = []
    for i in range(d_period - 1, len(k_values)):
        d_values.append(sum(k_values[i - d_period + 1:i + 1]) / d_period)
    return {"k": k_values, "d": d_values}


def compute_vwap(candles: List[Dict]) -> List[float]:
    vwap = []
    cum_pv = 0
    cum_vol = 0
    for c in candles:
        typical = (c["high"] + c["low"] + c["close"]) / 3
        vol = c.get("volume", 1)
        cum_pv += typical * vol
        cum_vol += vol
        vwap.append(cum_pv / cum_vol if cum_vol > 0 else typical)
    return vwap


def compute_all(candles: List[Dict]) -> Dict:
    closes = [c["close"] for c in candles]
    rsi = compute_rsi(closes)
    macd = compute_macd(closes)
    atr = compute_atr(candles)
    bb = compute_bollinger_bands(closes)
    stoch = compute_stochastic(candles)
    vwap = compute_vwap(candles)
    ema9 = compute_ema(closes, 9)
    ema21 = compute_ema(closes, 21)
    ema50 = compute_ema(closes, 50)
    ema200 = compute_ema(closes, 200)
    return {
        "rsi": rsi, "macd": macd, "atr": atr,
        "bb": bb, "stoch": stoch, "vwap": vwap,
        "ema9": ema9, "ema21": ema21, "ema50": ema50, "ema200": ema200
    }


def get_latest(values: List[float], default=None):
    return values[-1] if values else default

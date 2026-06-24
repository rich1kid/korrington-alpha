import os
import httpx
import asyncio
from typing import List, Dict, Optional

BASE_URL = "https://api.twelvedata.com"
API_KEY = os.environ.get("TWELVE_DATA_API_KEY", "")


async def _get(endpoint: str, params: dict) -> dict:
    params["apikey"] = API_KEY
    async with httpx.AsyncClient(timeout=20) as client:
        r = await client.get(f"{BASE_URL}/{endpoint}", params=params)
        return r.json()


async def get_candles(symbol: str = "XAUUSD", interval: str = "1h", outputsize: int = 100) -> List[Dict]:
    data = await _get("time_series", {"symbol": symbol, "interval": interval, "outputsize": outputsize})
    if "values" not in data:
        return []
    candles = []
    for v in reversed(data["values"]):
        candles.append({
            "datetime": v["datetime"],
            "open": float(v["open"]),
            "high": float(v["high"]),
            "low": float(v["low"]),
            "close": float(v["close"]),
            "volume": float(v.get("volume", 0))
        })
    return candles


async def get_price(symbol: str = "XAUUSD") -> Optional[float]:
    data = await _get("price", {"symbol": symbol})
    return float(data["price"]) if "price" in data else None


async def get_multi_timeframe(symbol: str = "XAUUSD", intervals: List[str] = None) -> Dict[str, List[Dict]]:
    if intervals is None:
        intervals = ["15min", "1h", "4h", "1day"]
    tasks = [get_candles(symbol, iv, 100) for iv in intervals]
    results = await asyncio.gather(*tasks, return_exceptions=True)
    return {iv: (r if not isinstance(r, Exception) else []) for iv, r in zip(intervals, results)}

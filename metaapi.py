import os
import httpx
from typing import Dict, List, Optional

METAAPI_TOKEN = os.environ.get("METAAPI_TOKEN", "")
METAAPI_ACCOUNT_ID = os.environ.get("METAAPI_ACCOUNT_ID", "")
BASE_URL = f"https://mt-client-api-v1.agiliumtrade.agiliumtrade.ai/users/current/accounts/{METAAPI_ACCOUNT_ID}"

HEADERS = {
    "auth-token": METAAPI_TOKEN,
    "Content-Type": "application/json"
}


async def get_account_info() -> Dict:
    if not METAAPI_TOKEN or not METAAPI_ACCOUNT_ID:
        return {"error": "MetaApi credentials not configured"}
    async with httpx.AsyncClient(timeout=15) as client:
        r = await client.get(f"{BASE_URL}/account-information", headers=HEADERS)
        return r.json()


async def get_open_trades() -> List[Dict]:
    if not METAAPI_TOKEN or not METAAPI_ACCOUNT_ID:
        return []
    async with httpx.AsyncClient(timeout=15) as client:
        r = await client.get(f"{BASE_URL}/positions", headers=HEADERS)
        return r.json() if r.status_code == 200 else []


async def place_order(signal: Dict) -> Dict:
    """Place a market order via MetaApi cloud."""
    if not METAAPI_TOKEN or not METAAPI_ACCOUNT_ID:
        return {"error": "MetaApi credentials not configured — paper trade only"}
    direction = signal.get("signal", "BUY")
    order = {
        "symbol": signal.get("symbol", "XAUUSD"),
        "actionType": "ORDER_TYPE_BUY" if direction == "BUY" else "ORDER_TYPE_SELL",
        "volume": signal.get("lot_size", 0.01),
        "stopLoss": signal.get("sl"),
        "takeProfit": signal.get("tp"),
        "comment": f"KORRINGTON-ALPHA {signal.get('grade', '')} {signal.get('score', 0)}/34"
    }
    async with httpx.AsyncClient(timeout=20) as client:
        r = await client.post(f"{BASE_URL}/trade", headers=HEADERS, json=order)
        return r.json()


async def close_order(position_id: str) -> Dict:
    if not METAAPI_TOKEN or not METAAPI_ACCOUNT_ID:
        return {"error": "MetaApi credentials not configured"}
    order = {"actionType": "POSITION_CLOSE_ID", "positionId": position_id}
    async with httpx.AsyncClient(timeout=15) as client:
        r = await client.post(f"{BASE_URL}/trade", headers=HEADERS, json=order)
        return r.json()


async def get_trade_history(start_time: str = None) -> List[Dict]:
    if not METAAPI_TOKEN or not METAAPI_ACCOUNT_ID:
        return []
    params = {}
    if start_time:
        params["startTime"] = start_time
    async with httpx.AsyncClient(timeout=15) as client:
        r = await client.get(f"{BASE_URL}/history-deals/time", headers=HEADERS, params=params)
        return r.json() if r.status_code == 200 else []

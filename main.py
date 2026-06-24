import os
import json
import asyncio
from datetime import datetime, timezone
from fastapi import FastAPI, Request, BackgroundTasks
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware

from engine.signal_generator import generate_signal, get_analysis
from engine.data import get_price
from prop.guardian import is_trade_allowed
from execution.metaapi import place_order, get_account_info, get_open_trades
from notifications.telegram import send_signal_alert, send_trade_opened, send_guardian_alert

app = FastAPI(title="KORRINGTON-ALPHA", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

# In-memory state
_trade_context = {
    "trades_today": [], "today_pnl": 0, "best_day_pnl": 0,
    "recent_losses": [], "news_events": [], "starting_balance": 10000
}

# ── MCP Tool Definitions ──────────────────────────────────────────────────────

TOOLS = [
    {
        "name": "analyze_xauusd",
        "description": "Get full multi-layer technical analysis for XAU/USD including market structure, ICT concepts, order blocks, FVGs, liquidity, harmonics, chart patterns, and all 14 confluence layers.",
        "input_schema": {
            "type": "object",
            "properties": {
                "interval": {"type": "string", "description": "Timeframe: 15min, 1h, 4h, 1day", "default": "1h"}
            }
        }
    },
    {
        "name": "get_signal",
        "description": "Generate a complete trade signal for XAU/USD with entry, SL, TP, lot size, grade (A+/A/B/NO_TRADE), and full confluence breakdown. Automatically determines direction from multi-timeframe analysis.",
        "input_schema": {
            "type": "object",
            "properties": {
                "interval": {"type": "string", "description": "Primary timeframe: 15min, 1h, 4h", "default": "1h"},
                "direction": {"type": "string", "description": "Force direction: BUY or SELL (optional, auto-detected if not provided)"}
            }
        }
    },
    {
        "name": "get_confluence_breakdown",
        "description": "Get detailed scoring breakdown across all 14 strategy layers: market structure, killzones, liquidity, OBs, FVGs, premium/discount, S&D, chart patterns, harmonics, candlesticks, divergence, fibonacci, key levels, trendlines, and PO3.",
        "input_schema": {
            "type": "object",
            "properties": {
                "interval": {"type": "string", "description": "Timeframe: 15min, 1h, 4h, 1day", "default": "1h"}
            }
        }
    },
    {
        "name": "get_account_status",
        "description": "Get MetaApi account information including balance, equity, margin, and drawdown.",
        "input_schema": {"type": "object", "properties": {}}
    },
    {
        "name": "get_open_trades",
        "description": "Get all currently open positions on the MetaApi MT5 account.",
        "input_schema": {"type": "object", "properties": {}}
    },
    {
        "name": "execute_signal",
        "description": "Generate a signal and execute it on MT5 via MetaApi after passing Blue Guardian prop firm rules. Only executes A or A+ grade signals.",
        "input_schema": {
            "type": "object",
            "properties": {
                "interval": {"type": "string", "default": "1h"},
                "force": {"type": "boolean", "description": "Skip grade check and force execution (use with caution)", "default": False}
            }
        }
    },
    {
        "name": "get_price",
        "description": "Get the current live price of XAU/USD.",
        "input_schema": {"type": "object", "properties": {}}
    }
]


# ── Tool Handlers ─────────────────────────────────────────────────────────────

async def handle_tool(name: str, args: dict) -> str:
    if name == "analyze_xauusd":
        result = await get_analysis("XAUUSD", args.get("interval", "1h"))
        return json.dumps(result, indent=2)

    elif name == "get_signal":
        result = await generate_signal("XAUUSD", args.get("interval", "1h"), args.get("direction"))
        return json.dumps(result, indent=2)

    elif name == "get_confluence_breakdown":
        result = await get_analysis("XAUUSD", args.get("interval", "1h"))
        return json.dumps(result.get("confluence", {}), indent=2)

    elif name == "get_account_status":
        result = await get_account_info()
        return json.dumps(result, indent=2)

    elif name == "get_open_trades":
        result = await get_open_trades()
        return json.dumps(result, indent=2)

    elif name == "get_price":
        price = await get_price("XAUUSD")
        return json.dumps({"symbol": "XAUUSD", "price": price, "timestamp": datetime.now(timezone.utc).isoformat()})

    elif name == "execute_signal":
        signal = await generate_signal("XAUUSD", args.get("interval", "1h"))
        grade = signal.get("grade", "NO_TRADE")
        force = args.get("force", False)

        if not force and grade not in ("A+", "A"):
            return json.dumps({"executed": False, "reason": f"Grade {grade} below threshold — minimum A required", "signal": signal})

        # Guardian check
        guardian = is_trade_allowed({**_trade_context, "dt": datetime.now(timezone.utc)})
        if not guardian["allowed"]:
            reason = " | ".join(guardian["reasons"])
            await send_guardian_alert(reason)
            return json.dumps({"executed": False, "reason": reason, "signal": signal})

        # Execute
        result = await place_order(signal)
        if "positionId" in result or "orderId" in result:
            ticket = result.get("positionId") or result.get("orderId", "unknown")
            _trade_context["trades_today"].append({"ticket": ticket, "pnl": 0})
            await send_signal_alert(signal)
            await send_trade_opened(signal, ticket)
            return json.dumps({"executed": True, "ticket": ticket, "signal": signal, "metaapi": result})
        return json.dumps({"executed": False, "reason": "MetaApi order failed", "metaapi": result, "signal": signal})

    return json.dumps({"error": f"Unknown tool: {name}"})


# ── MCP Endpoint ──────────────────────────────────────────────────────────────

@app.post("/mcp")
async def mcp_post(request: Request):
    body = await request.json()
    method = body.get("method")
    msg_id = body.get("id")

    if method == "initialize":
        return JSONResponse({"jsonrpc": "2.0", "id": msg_id, "result": {
            "protocolVersion": "2024-11-05",
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "korrington-alpha", "version": "1.0.0"}
        }})

    elif method == "tools/list":
        return JSONResponse({"jsonrpc": "2.0", "id": msg_id, "result": {"tools": TOOLS}})

    elif method == "tools/call":
        tool_name = body.get("params", {}).get("name")
        tool_args = body.get("params", {}).get("arguments", {})
        try:
            result = await handle_tool(tool_name, tool_args)
            return JSONResponse({"jsonrpc": "2.0", "id": msg_id,
                                  "result": {"content": [{"type": "text", "text": result}]}})
        except Exception as e:
            return JSONResponse({"jsonrpc": "2.0", "id": msg_id,
                                  "result": {"content": [{"type": "text", "text": f"Error: {str(e)}"}], "isError": True}})

    elif method == "notifications/initialized":
        return JSONResponse({"jsonrpc": "2.0", "id": msg_id, "result": {}})

    return JSONResponse({"jsonrpc": "2.0", "id": msg_id,
                          "error": {"code": -32601, "message": f"Method not found: {method}"}})


# ── Background Signal Loop ────────────────────────────────────────────────────

async def signal_loop():
    """Run signal generation every 15 minutes. Auto-execute A+ signals."""
    await asyncio.sleep(60)  # Wait 60s after startup
    while True:
        try:
            signal = await generate_signal("XAUUSD", "1h")
            grade = signal.get("grade")
            if grade in ("A+", "A"):
                guardian = is_trade_allowed({**_trade_context, "dt": datetime.now(timezone.utc)})
                if guardian["allowed"]:
                    await send_signal_alert(signal)
                    result = await place_order(signal)
                    if "positionId" in result:
                        await send_trade_opened(signal, result["positionId"])
        except Exception:
            pass
        await asyncio.sleep(900)  # 15 minutes


@app.on_event("startup")
async def startup():
    asyncio.create_task(signal_loop())


@app.get("/")
async def root():
    return {"name": "KORRINGTON-ALPHA", "version": "1.0.0", "status": "running",
            "tools": len(TOOLS), "symbol": "XAUUSD"}


@app.get("/health")
async def health():
    return {"status": "healthy", "timestamp": datetime.now(timezone.utc).isoformat()}

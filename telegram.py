import os
import httpx
from typing import Dict, Optional

BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "")
BASE_URL = f"https://api.telegram.org/bot{BOT_TOKEN}"


async def _send(text: str, parse_mode: str = "HTML") -> Dict:
    if not BOT_TOKEN or not CHAT_ID:
        return {"error": "Telegram not configured"}
    async with httpx.AsyncClient(timeout=10) as client:
        r = await client.post(f"{BASE_URL}/sendMessage", json={
            "chat_id": CHAT_ID,
            "text": text,
            "parse_mode": parse_mode
        })
        return r.json()


async def send_signal_alert(signal: Dict) -> Dict:
    direction = signal.get("signal", "")
    emoji = "🟢" if direction == "BUY" else "🔴"
    grade_emoji = {"A+": "💎", "A": "⭐", "B": "✅"}.get(signal.get("grade", ""), "⚪")

    text = f"""
{emoji} <b>KORRINGTON-ALPHA SIGNAL</b> {grade_emoji}

<b>Symbol:</b> {signal.get('symbol', 'XAUUSD')}
<b>Direction:</b> {direction}
<b>Grade:</b> {signal.get('grade')} ({signal.get('score')}/{signal.get('max_score', 34)})
<b>Session:</b> {signal.get('session', 'N/A')}
<b>Interval:</b> {signal.get('interval', '1H')}

📍 <b>Entry:</b> {signal.get('entry', 0):.2f}
🛑 <b>SL:</b> {signal.get('sl', 0):.2f}
🎯 <b>TP:</b> {signal.get('tp', 0):.2f}
⚖️ <b>R:R:</b> 1:{signal.get('rr', 0)}
📦 <b>Lots:</b> {signal.get('lot_size', 0)}
📊 <b>ATR:</b> {signal.get('atr', 0):.2f}

<b>Key Signals:</b>
{chr(10).join('• ' + n for n in signal.get('notes', [])[:6])}

⏰ {signal.get('timestamp', '')[:19].replace('T', ' ')} UTC
<i>KORRINGTON Technology Ltd</i>
""".strip()
    return await _send(text)


async def send_trade_opened(signal: Dict, ticket: str) -> Dict:
    emoji = "🟢" if signal.get("signal") == "BUY" else "🔴"
    text = f"""
{emoji} <b>TRADE OPENED</b>

<b>Ticket:</b> #{ticket}
<b>Symbol:</b> {signal.get('symbol')}
<b>Direction:</b> {signal.get('signal')}
<b>Entry:</b> {signal.get('entry', 0):.2f}
<b>SL:</b> {signal.get('sl', 0):.2f} | <b>TP:</b> {signal.get('tp', 0):.2f}
<b>Lots:</b> {signal.get('lot_size')}
<i>KORRINGTON-ALPHA Engine</i>
""".strip()
    return await _send(text)


async def send_trade_closed(ticket: str, pnl: float) -> Dict:
    emoji = "💰" if pnl > 0 else "💸"
    result = "WIN" if pnl > 0 else "LOSS"
    text = f"""
{emoji} <b>TRADE CLOSED — {result}</b>

<b>Ticket:</b> #{ticket}
<b>P&L:</b> {'+'if pnl>0 else ''}{pnl:.2f}

<i>KORRINGTON-ALPHA Engine</i>
""".strip()
    return await _send(text)


async def send_daily_summary(stats: Dict) -> Dict:
    pnl = stats.get("total_pnl", 0)
    emoji = "📈" if pnl > 0 else "📉"
    text = f"""
{emoji} <b>DAILY SUMMARY</b>

<b>Total P&L:</b> {'+'if pnl>0 else ''}{pnl:.2f}
<b>Trades:</b> {stats.get('trade_count', 0)}
<b>Wins:</b> {stats.get('wins', 0)} | <b>Losses:</b> {stats.get('losses', 0)}
<b>Win Rate:</b> {stats.get('win_rate', 0):.1f}%
<b>Best Trade:</b> +{stats.get('best_trade', 0):.2f}
<b>Worst Trade:</b> {stats.get('worst_trade', 0):.2f}

<i>KORRINGTON Technology Ltd — ALPHA Engine</i>
""".strip()
    return await _send(text)


async def send_guardian_alert(reason: str) -> Dict:
    text = f"""
🛡️ <b>GUARDIAN ALERT — TRADE BLOCKED</b>

<b>Reason:</b> {reason}

<i>Blue Guardian prop firm rules enforced by KORRINGTON-ALPHA</i>
""".strip()
    return await _send(text)

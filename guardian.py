from typing import List, Dict, Tuple
from datetime import datetime, timezone, timedelta
import os


MAX_DAILY_TRADES = int(os.environ.get("MAX_DAILY_TRADES", "5"))
DD_LIMIT = float(os.environ.get("DD_LIMIT", "0.05"))
CONSISTENCY_LIMIT = float(os.environ.get("CONSISTENCY_LIMIT", "0.40"))
NEWS_BLACKOUT_MINS = 30


def check_daily_drawdown(current_equity: float, starting_balance: float,
                          dd_limit: float = DD_LIMIT) -> Dict:
    drawdown = (starting_balance - current_equity) / starting_balance
    buffer = dd_limit - drawdown
    allowed = buffer > 0.01  # Halt if within 1% of limit
    return {
        "allowed": allowed,
        "drawdown_pct": round(drawdown * 100, 2),
        "limit_pct": round(dd_limit * 100, 2),
        "buffer_pct": round(buffer * 100, 2),
        "reason": None if allowed else f"Daily drawdown {drawdown*100:.2f}% within 1% of {dd_limit*100:.0f}% limit"
    }


def check_consistency_rule(today_pnl: float, best_day_pnl: float,
                             limit: float = CONSISTENCY_LIMIT) -> Dict:
    if best_day_pnl <= 0:
        return {"allowed": True, "reason": None}
    ratio = today_pnl / best_day_pnl
    allowed = ratio < limit
    return {
        "allowed": allowed,
        "today_pnl": round(today_pnl, 2),
        "best_day_pnl": round(best_day_pnl, 2),
        "ratio_pct": round(ratio * 100, 2),
        "limit_pct": round(limit * 100, 2),
        "reason": None if allowed else f"Today's P&L ({today_pnl:.2f}) is {ratio*100:.0f}% of best day ({best_day_pnl:.2f}) — consistency rule would breach {limit*100:.0f}% cap"
    }


def check_news_blackout(dt: datetime, news_events: List[Dict]) -> Dict:
    """Block trades 30min before/after high-impact news."""
    for event in news_events:
        try:
            event_time = datetime.fromisoformat(event["datetime"].replace("Z", "+00:00"))
            delta = abs((dt - event_time).total_seconds() / 60)
            if delta <= NEWS_BLACKOUT_MINS and event.get("impact", "").upper() == "HIGH":
                return {
                    "allowed": False,
                    "reason": f"News blackout: {event.get('event', 'High-impact event')} at {event_time.strftime('%H:%M UTC')} ({delta:.0f}min away)"
                }
        except Exception:
            continue
    return {"allowed": True, "reason": None}


def check_max_trades(trades_today: List[Dict], max_trades: int = MAX_DAILY_TRADES) -> Dict:
    count = len(trades_today)
    allowed = count < max_trades
    return {
        "allowed": allowed,
        "trades_today": count,
        "max_trades": max_trades,
        "reason": None if allowed else f"Daily trade cap reached ({count}/{max_trades})"
    }


def check_guardian_shield(losses: List[float], shield_threshold: int = 2) -> Dict:
    """Blue Guardian Shield: triggers after N consecutive losses."""
    consecutive = 0
    for pnl in reversed(losses):
        if pnl < 0:
            consecutive += 1
        else:
            break
    triggered = consecutive >= shield_threshold
    return {
        "allowed": not triggered,
        "consecutive_losses": consecutive,
        "threshold": shield_threshold,
        "reason": f"Guardian Shield triggered: {consecutive} consecutive losses" if triggered else None
    }


def is_trade_allowed(context: Dict) -> Dict:
    """Master check — runs all Blue Guardian rules."""
    checks = []
    reasons = []

    # Daily drawdown
    dd = check_daily_drawdown(
        context.get("current_equity", context.get("balance", 10000)),
        context.get("starting_balance", context.get("balance", 10000))
    )
    checks.append(dd["allowed"])
    if not dd["allowed"]: reasons.append(dd["reason"])

    # Consistency rule
    consistency = check_consistency_rule(
        context.get("today_pnl", 0),
        context.get("best_day_pnl", 0)
    )
    checks.append(consistency["allowed"])
    if not consistency["allowed"]: reasons.append(consistency["reason"])

    # Max trades
    max_t = check_max_trades(context.get("trades_today", []))
    checks.append(max_t["allowed"])
    if not max_t["allowed"]: reasons.append(max_t["reason"])

    # News blackout
    news = check_news_blackout(
        context.get("dt", datetime.now(timezone.utc)),
        context.get("news_events", [])
    )
    checks.append(news["allowed"])
    if not news["allowed"]: reasons.append(news["reason"])

    # Guardian Shield
    shield = check_guardian_shield(context.get("recent_losses", []))
    checks.append(shield["allowed"])
    if not shield["allowed"]: reasons.append(shield["reason"])

    allowed = all(checks)
    return {
        "allowed": allowed,
        "reasons": reasons,
        "checks": {
            "drawdown": dd,
            "consistency": consistency,
            "max_trades": max_t,
            "news_blackout": news,
            "guardian_shield": shield
        }
    }

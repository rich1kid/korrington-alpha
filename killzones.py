from datetime import datetime, timezone, timedelta
from typing import Tuple, List


def _to_utc(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _to_est(dt: datetime) -> datetime:
    est = timezone(timedelta(hours=-5))
    return _to_utc(dt).astimezone(est)


def _to_gmt(dt: datetime) -> datetime:
    return _to_utc(dt)


def is_in_killzone(dt: datetime) -> Tuple[bool, str]:
    gmt = _to_gmt(dt)
    h = gmt.hour
    m = gmt.minute
    total_min = h * 60 + m
    # London Open: 07:00 - 10:00 GMT
    if 7 * 60 <= total_min <= 10 * 60:
        return True, "London Open"
    # New York Open: 12:00 - 15:00 GMT
    if 12 * 60 <= total_min <= 15 * 60:
        return True, "New York Open"
    # London Close: 15:00 - 17:00 GMT
    if 15 * 60 <= total_min <= 17 * 60:
        return True, "London Close"
    # Asian: 00:00 - 04:00 GMT
    if 0 <= total_min <= 4 * 60:
        return True, "Asian Session"
    return False, ""


def is_silver_bullet(dt: datetime) -> Tuple[bool, str]:
    est = _to_est(dt)
    h, m = est.hour, est.minute
    total_min = h * 60 + m
    if 3 * 60 <= total_min <= 4 * 60:
        return True, "Silver Bullet 03:00-04:00 EST"
    if 10 * 60 <= total_min <= 11 * 60:
        return True, "Silver Bullet 10:00-11:00 EST"
    if 14 * 60 <= total_min <= 15 * 60:
        return True, "Silver Bullet 14:00-15:00 EST"
    return False, ""


def is_ict_macro(dt: datetime) -> Tuple[bool, str]:
    est = _to_est(dt)
    total_min = est.hour * 60 + est.minute
    if 9 * 60 + 50 <= total_min <= 10 * 60 + 10:
        return True, "ICT Macro 09:50-10:10 EST"
    if 10 * 60 + 50 <= total_min <= 11 * 60 + 10:
        return True, "ICT Macro 10:50-11:10 EST"
    if 13 * 60 + 50 <= total_min <= 14 * 60 + 10:
        return True, "ICT Macro 13:50-14:10 EST"
    if 15 * 60 + 15 <= total_min <= 15 * 60 + 45:
        return True, "ICT Macro 15:15-15:45 EST"
    return False, ""


def get_current_session(dt: datetime) -> str:
    in_kz, name = is_in_killzone(dt)
    if in_kz:
        return name
    return "Off-session"


def score_killzones(dt: datetime = None) -> Tuple[int, List[str]]:
    if dt is None:
        dt = datetime.now(timezone.utc)
    score = 0
    signals = []
    in_kz, kz_name = is_in_killzone(dt)
    if in_kz:
        score += 1
        signals.append(f"Killzone: {kz_name}")
    in_sb, sb_name = is_silver_bullet(dt)
    if in_sb:
        score += 2
        signals.append(f"{sb_name} active")
    in_macro, macro_name = is_ict_macro(dt)
    if in_macro and not in_sb:
        score += 2
        signals.append(f"{macro_name} active")
    return min(score, 3), signals

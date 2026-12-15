from __future__ import annotations

from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo


def _local(cfg: dict, now: datetime | None) -> datetime:
    tz = ZoneInfo(cfg["market"]["timezone"])
    return (now or datetime.now(tz)).astimezone(tz)


def _crosses_midnight(m: dict) -> bool:
    return time.fromisoformat(m["close"]) <= time.fromisoformat(m["open"])


def is_market_open(cfg: dict, now: datetime | None = None) -> bool:
    """Si close <= open la ventana cruza la medianoche (ej. 09:00 a 01:00); en ese caso
    `days` refiere al día en que empieza la sesión."""
    m = cfg["market"]
    local = _local(cfg, now)
    t = local.time()
    opens, closes = time.fromisoformat(m["open"]), time.fromisoformat(m["close"])
    if not _crosses_midnight(m):
        return local.weekday() in m["days"] and opens <= t < closes
    if t >= opens:
        return local.weekday() in m["days"]
    return t < closes and (local.weekday() - 1) % 7 in m["days"]


def local_today(cfg: dict, now: datetime | None = None) -> str:
    """Fecha de la sesión: si la ventana cruza la medianoche, la madrugada anterior a la apertura
    cuenta como el día anterior. Así las métricas no se parten a las 00:00 y el resumen de la 1:00
    (que EventBridge dispara unos segundos después) todavía ve el día que termina."""
    m = cfg["market"]
    local = _local(cfg, now)
    if _crosses_midnight(m) and local.time() < time.fromisoformat(m["open"]):
        local -= timedelta(days=1)
    return local.date().isoformat()

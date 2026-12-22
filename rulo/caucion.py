from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone

from rulo.sources import get_json

URL = "https://api.marketdata.mae.com.ar/api/mercado/resumen/CAU"
WINDOW = timedelta(minutes=30)


@dataclass(frozen=True)
class Caucion:
    """Caución en pesos al plazo más corto, según lo operado en A3 en el día."""

    days: int  # días corridos hasta el vencimiento
    tna: float  # promedio ponderado por monto de los últimos 30 minutos operados
    tna_day: float  # ídem, de toda la rueda
    low: float
    high: float
    amount: float  # ARS operados en los últimos 30 minutos
    last: datetime  # hora de la última operación

    def net_pct(self, fee_tna: float) -> float:
        return (self.tna - fee_tna) * self.days / 365


def days_to_settle(day: date, closed: set[str]) -> int:
    """Días corridos hasta la próxima fecha con liquidación."""
    nxt = day + timedelta(days=1)
    while nxt.weekday() >= 5 or nxt.isoformat() in closed:
        nxt += timedelta(days=1)
    return (nxt - day).days


def _vwap(trades: list[tuple[datetime, float, float]]) -> float:
    return sum(rate * amount for _, rate, amount in trades) / sum(amount for *_, amount in trades)


def parse(data: list[dict], tz, closed: set[str]) -> Caucion | None:
    items = [x for x in data if x["tipoEmision"] == "CAU" and x["moneda"] == "$"]
    if not items:
        return None
    main = max(items, key=lambda x: x["monto"])
    chart = main["datosGrafico"]
    # A3 manda la hora de pared argentina codificada como si fuera UTC
    trades = [
        (datetime.fromtimestamp(p["time"], timezone.utc).replace(tzinfo=tz), p["value"], v["value"])
        for p, v in zip(chart["precios"], chart["volumenes"])
        if v["value"] > 0
    ]
    if not trades:
        return None
    last = max(t for t, *_ in trades)
    recent = [t for t in trades if last - t[0] <= WINDOW]
    rates = [r for _, r, _ in trades]
    # el plazo "1D" es un día hábil: antes de un feriado rinde más días corridos
    term = int("".join(c for c in main["plazo"] if c.isdigit()) or 1)
    return Caucion(
        days=max(term, days_to_settle(last.date(), closed)),
        tna=_vwap(recent),
        tna_day=_vwap(trades),
        low=min(rates),
        high=max(rates),
        amount=sum(a for *_, a in recent),
        last=last,
    )


def fetch(cfg: dict, tz) -> Caucion | None:
    return parse(get_json(URL), tz, set(cfg["caucion"].get("no_settlement", [])))


def is_live(c: Caucion | None, now: datetime) -> bool:
    """La API sigue devolviendo la última rueda con el mercado cerrado: solo vale lo operado recién."""
    return c is not None and timedelta(0) <= now - c.last + timedelta(minutes=5) <= WINDOW


def should_alert(c: Caucion, state: dict, cfg: dict) -> bool:
    """Un aviso por día al pasar el umbral, y otro cada vez que sube `realert_tna` puntos más."""
    k = cfg["caucion"]
    if c.tna < k["alert_tna"] or c.amount < k["min_amount_ars"]:
        return False
    if state["caucion_tna"] is not None and c.tna < state["caucion_tna"] + k["realert_tna"]:
        return False
    state["caucion_tna"] = c.tna
    return True

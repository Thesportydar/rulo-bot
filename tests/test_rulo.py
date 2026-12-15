import unittest
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from rulo.alerts import collapse, decide, format_message, format_summary
from rulo.evaluator import evaluate
from rulo.market import is_market_open, local_today
from rulo.models import Quote, Venue
from rulo.state import EMPTY_STATE, roll_day

NOW = datetime(2026, 10, 26, 15, 0, tzinfo=timezone.utc)
TH = {"open_pct": 1.0, "strong_pct": 1.5, "improve_pct": 0.3, "close_pct": 0.8, "top_routes": 5}


def venue(name, pair, source="test"):
    return Venue(name=name, platform=name.lower(), source=source, slug=name.lower(), pair=pair)


def quote(name, pair, bid=None, ask=None, ts=NOW):
    return Quote(source="test", slug=name.lower(), pair=pair, bid=bid, ask=ask, ts=ts)


CFG = {
    "buy": [venue("Cocos", "USD/ARS"), venue("Fiwind", "USD/ARS")],
    "convert": [venue("Fiwind", "USDT/USD"), venue("Belo", "USDT/USD")],
    "sell": [venue("Belo", "USDT/ARS"), venue("Lemon", "USDT/ARS")],
    "freshness": {"max_age_minutes": 30},
    "market": {"timezone": "America/Argentina/Buenos_Aires", "days": [0, 1, 2, 3, 4], "open": "11:00", "close": "17:00"},
}

QUOTES = [
    quote("Cocos", "USD/ARS", ask=1550),
    quote("Fiwind", "USD/ARS", ask=1560),
    quote("Fiwind", "USDT/USD", ask=1.04),
    quote("Belo", "USDT/USD", ask=1.065),
    quote("Belo", "USDT/ARS", bid=1637),
    quote("Lemon", "USDT/ARS", bid=1600),
]


class EvaluateTest(unittest.TestCase):
    def test_best_route_matches_manual_math(self):
        routes, problems = evaluate(CFG, QUOTES, now=NOW)
        self.assertEqual(problems, [])
        self.assertEqual(len(routes), 8)
        best = routes[0]
        self.assertEqual(best.id, "Cocos>Fiwind>Belo")
        self.assertAlmostEqual(best.pct, (1637 / (1550 * 1.04) - 1) * 100)

    def test_same_broker_detected(self):
        routes, _ = evaluate(CFG, QUOTES, now=NOW)
        r = next(r for r in routes if r.id == "Fiwind>Fiwind>Belo")
        self.assertTrue(r.same_broker)

    def test_stale_missing_and_broken_quotes_are_dropped(self):
        quotes = [q for q in QUOTES if q.slug != "lemon"]
        quotes = [q if q.slug != "belo" or q.pair != "USDT/USD" else quote("Belo", "USDT/USD", ask=1.04, ts=NOW - timedelta(hours=2)) for q in quotes]
        quotes = [q if q.pair != "USDT/USD" or q.slug != "fiwind" else quote("Fiwind", "USDT/USD", ask=1600) for q in quotes]
        routes, problems = evaluate(CFG, quotes, now=NOW)
        self.assertEqual(routes, [])
        self.assertEqual(len(problems), 3)


class OutlierTest(unittest.TestCase):
    def test_broken_rate_is_dropped(self):
        # caso real: Let'sBit cotizó ~0,94 USD por USDT durante una corrida y abrió un rulo de +12%
        cfg = {**CFG, "convert": CFG["convert"] + [venue("Nexo", "USDT/USD"), venue("LetsBit", "USDT/USD")]}
        quotes = QUOTES + [quote("Nexo", "USDT/USD", ask=1.066), quote("LetsBit", "USDT/USD", ask=0.94)]
        routes, problems = evaluate(cfg, quotes, now=NOW)
        self.assertNotIn("LetsBit", {r.convert.name for r in routes})
        self.assertTrue(any("LetsBit" in p and "descartado" in p for p in problems))
        self.assertEqual(routes[0].convert.name, "Fiwind")  # 1,04 está a ~2,5% de la mediana: se mantiene


class DecideTest(unittest.TestCase):
    def test_lifecycle(self):
        state = dict(EMPTY_STATE)
        self.assertIsNone(decide(0.5, state, TH))
        self.assertEqual(decide(1.1, state, TH), "open")
        self.assertIsNone(decide(1.2, state, TH))
        self.assertEqual(decide(1.45, state, TH), "improve")
        self.assertIsNone(decide(0.9, state, TH))  # histéresis: sigue abierto
        self.assertEqual(decide(0.7, state, TH), "close")
        self.assertFalse(state["open"])

    def test_open_needs_confirmation(self):
        th = {**TH, "confirm_runs": 2}
        state = dict(EMPTY_STATE)
        self.assertIsNone(decide(12.0, state, th))  # pico de una corrida
        self.assertIsNone(decide(-1.0, state, th))
        self.assertIsNone(decide(1.2, state, th))
        self.assertEqual(decide(1.3, state, th), "open")


class FormatTest(unittest.TestCase):
    def test_collapse_and_message(self):
        quotes = QUOTES + [quote("Lemon", "USDT/ARS", bid=1637)]
        routes, _ = evaluate(CFG, [q for q in quotes if not (q.slug == "lemon" and q.bid == 1600)], now=NOW)
        groups = collapse(routes)
        self.assertEqual(groups[0][1], ["Belo", "Lemon"])
        msg = format_message("open", routes, TH)
        self.assertIn("🔥", msg)
        self.assertIn("vender en Belo / Lemon", msg)


class DailySummaryTest(unittest.TestCase):
    def test_roll_day_resets_open_route_and_metrics(self):
        state = {**EMPTY_STATE, "day": "2026-10-23", "open": True, "last_pct": 1.2, "runs": 180, "alerts": 2}
        roll_day(state, "2026-10-26")
        self.assertEqual(state, {**EMPTY_STATE, "day": "2026-10-26"})
        state["runs"] = 5
        roll_day(state, "2026-10-26")
        self.assertEqual(state["runs"], 5)

    def test_summary(self):
        state = {**EMPTY_STATE, "runs": 180, "fail_runs": 2, "alerts": 1,
                 "best": {"pct": 1.2, "route": "<b>1,20%</b> · ruta", "at": "14:20"}}
        msg = format_summary(state, "2026-10-26")
        self.assertIn("Resumen 26/10", msg)
        self.assertIn("(14:20): <b>1,20%</b> · ruta", msg)
        self.assertIn("Corridas: 180 (2 sin datos) · Avisos: 1", msg)

    def test_summary_without_runs_warns(self):
        self.assertIn("⚠️", format_summary(dict(EMPTY_STATE), "2026-10-26"))


class MarketTest(unittest.TestCase):
    tz = ZoneInfo("America/Argentina/Buenos_Aires")

    def test_hours(self):
        self.assertTrue(is_market_open(CFG, datetime(2026, 10, 26, 11, 0, tzinfo=self.tz)))  # lunes
        self.assertFalse(is_market_open(CFG, datetime(2026, 10, 26, 17, 0, tzinfo=self.tz)))
        self.assertFalse(is_market_open(CFG, datetime(2026, 10, 24, 12, 0, tzinfo=self.tz)))  # sábado

    def test_ventana_que_cruza_medianoche(self):
        cfg = {"market": {"timezone": "America/Argentina/Buenos_Aires", "days": [0, 1, 2, 3, 4, 5, 6], "open": "09:00", "close": "01:00"}}
        self.assertTrue(is_market_open(cfg, datetime(2026, 10, 24, 23, 30, tzinfo=self.tz)))
        self.assertTrue(is_market_open(cfg, datetime(2026, 10, 25, 0, 50, tzinfo=self.tz)))
        self.assertFalse(is_market_open(cfg, datetime(2026, 10, 25, 1, 0, tzinfo=self.tz)))
        self.assertFalse(is_market_open(cfg, datetime(2026, 10, 25, 8, 50, tzinfo=self.tz)))
        # la madrugada y el resumen de la 1:00 cuentan para el día en que arrancó la sesión
        self.assertEqual(local_today(cfg, datetime(2026, 10, 25, 1, 0, 42, tzinfo=self.tz)), "2026-10-24")  # resumen, unos segundos tarde
        self.assertEqual(local_today(cfg, datetime(2026, 10, 25, 8, 59, tzinfo=self.tz)), "2026-10-24")
        self.assertEqual(local_today(cfg, datetime(2026, 10, 25, 9, 0, tzinfo=self.tz)), "2026-10-25")


if __name__ == "__main__":
    unittest.main()

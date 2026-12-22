"""Baja las series públicas usadas en el informe a datos/crudos/ (solo stdlib, sin API keys)."""
import csv, datetime as d, json, pathlib, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor

OUT = pathlib.Path(__file__).parent / "datos" / "crudos"
A3 = "https://api.marketdata.mae.com.ar/api/mercado/titulo/historicocauciones?oTitulo="
HOY = d.date.today()


def get(url):
    for intento in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            return json.load(urllib.request.urlopen(req, timeout=40))
        except Exception as e:
            error = e
    raise RuntimeError(f"{url}: {error}")


def guardar(nombre, cols, filas):
    with open(OUT / f"{nombre}.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(cols); w.writerows(sorted(filas))
    print(nombre, len(filas))


def cauciones():
    tramos, x = [], d.date(2022, 12, 1)
    while x <= HOY:
        fin = min(x + d.timedelta(45), HOY)
        tramos.append(A3 + urllib.parse.quote(json.dumps({"fechaDesde": str(x), "fechaHasta": str(fin)})))
        x = fin + d.timedelta(1)
    filas = {}
    with ThreadPoolExecutor(5) as ex:
        for res in ex.map(get, tramos):
            for dia in res:
                for t in dia["details"]:
                    if t["moneda"] == "$":
                        filas[dia["fecha"], int(t["plazo"])] = (t["tasaPP"], t["minimo"], t["maximo"], t["ultimaTasa"], t["montoConcertado"])
    guardar("caucion_a3", "fecha plazo vwap min max ultima monto_ars".split(), [k + v for k, v in filas.items()])


def bono(t):
    guardar(t, "fecha open high low close volumen".split(),
            [(x["date"], x["o"], x["h"], x["l"], x["c"], x["v"]) for x in get(f"https://data912.com/historical/bonds/{t}")])


def dolar(casa):
    guardar(f"dolar_{casa}", "fecha compra venta".split(),
            [(x["fecha"], x["compra"], x["venta"]) for x in get(f"https://api.argentinadatos.com/v1/cotizaciones/dolares/{casa}") if x["fecha"] >= "2021-11-01"])


def bcra(idv, nombre):
    r = get(f"https://api.bcra.gob.ar/estadisticas/v4.0/Monetarias/{idv}?desde=2021-11-01&hasta={HOY}&limit=3000")
    guardar(nombre, ["fecha", "valor"], [(x["fecha"], x["valor"]) for x in r["results"][0]["detalle"]])


def binance():
    filas, desde = {}, int(d.datetime(2023, 4, 28, tzinfo=d.timezone.utc).timestamp() * 1000)
    while True:
        k = get(f"https://api.binance.com/api/v3/klines?symbol=USDTARS&interval=1d&limit=1000&startTime={desde}&timeZone=-3")
        for x in k:
            filas[str(d.datetime.fromtimestamp(x[0] / 1000, d.timezone(d.timedelta(hours=-3))).date())] = tuple(map(float, x[1:6]))
        if len(k) < 1000: break
        desde = k[-1][0] + 1
    guardar("usdtars_binance", "fecha open high low close volumen_usdt".split(), [(k,) + v for k, v in filas.items()])


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    tareas = [cauciones, binance] + [lambda t=t: bono(t) for t in ("AL30", "AL30D", "GD30", "GD30D")] \
        + [lambda c=c: dolar(c) for c in ("oficial", "cripto", "bolsa")] \
        + [lambda a=a: bcra(*a) for a in ((150, "pase_terceros_1d"), (151, "pase_terceros_monto"), (7, "badlar"))]
    with ThreadPoolExecutor(6) as ex:
        for f in [ex.submit(t) for t in tareas]: f.result()

"""Foto en vivo para decidir el cierre de año. Imprime el chequeo y agrega las cotizaciones a datos/fotos.csv,
que es justamente la serie histórica que falta (conversión USD/USDT por plataforma). Solo stdlib.

    python3 foto.py [--dias 5]     # días corridos de la caución (30/12/2026 -> 4/1/2027 = 5)
"""
import argparse, csv, datetime as d, json, pathlib, statistics as st, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor

FEE_CAUCION_TNA = 1.5  # arancel del broker en puntos de TNA; poné el tuyo
SALIDA = pathlib.Path(__file__).parent / "datos" / "fotos.csv"
CONV = ("fiwind", "belo", "nexo", "ripio", "letsbit", "decrypto", "tiendacrypto", "satoshitango", "lemoncash")
OFICIAL = ("balanz", "banco-del-sol", "brubank-ultra", "uala", "cocos-bank", "reba", "icbc", "banco-hipotecario")
MEP = ("cocos", "fiwind-mep", "uala-mep", "plus-inversiones")


def get(url):
    return json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=20))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--dias", type=int, default=5); dias = ap.parse_args().dias
    ahora = d.datetime.now(d.timezone(d.timedelta(hours=-3))); hoy = ahora.date()
    q = urllib.parse.quote(json.dumps({"fechaDesde": str(hoy - d.timedelta(7)), "fechaHasta": str(hoy)}))
    urls = ["https://api.comparadolar.ar/usd", "https://criptoya.com/api/usdt/usd/1000", "https://criptoya.com/api/usdt/ars/1000",
            "https://api.marketdata.mae.com.ar/api/mercado/titulo/historicocauciones?oTitulo=" + q]
    with ThreadPoolExecutor(4) as ex: usd, conv, venta, cau = ex.map(get, urls)
    usd = {x["slug"]: x for x in usd}

    def sanos(dic):  # descarta datos rotos: más de 5% lejos de la mediana (mismo criterio que el bot)
        if not dic: raise SystemExit("sin cotizaciones válidas en una de las fuentes")
        m = st.median(dic.values()); return {k: v for k, v in dic.items() if abs(v / m - 1) < 0.05}
    mep_bid = sanos({k: usd[k]["bid"] for k in MEP if usd.get(k, {}).get("bid")})
    mep_ask = sanos({k: usd[k]["ask"] for k in MEP if usd.get(k, {}).get("ask")})
    of_ask = sanos({k: usd[k]["ask"] for k in OFICIAL if usd.get(k, {}).get("ask")})
    c_ask = sanos({k: conv[k]["totalAsk"] for k in CONV if conv.get(k, {}).get("totalAsk")})
    u_bid = sanos({k: venta[k]["totalBid"] for k in CONV if venta.get(k, {}).get("totalBid")})
    dia = max(cau, key=lambda x: x["fecha"]); c = max((t for t in dia["details"] if t["moneda"] == "$"), key=lambda t: t["montoConcertado"])
    interes = (c["tasaPP"] - FEE_CAUCION_TNA) / 100 * dias / 365
    mb, ma, oa, ca, ub = max(mep_bid, key=mep_bid.get), min(mep_ask, key=mep_ask.get), min(of_ask, key=of_ask.get), min(c_ask, key=c_ask.get), max(u_bid, key=u_bid.get)
    pct = lambda x: f"{x * 100:+.2f}%".replace(".", ",")
    pesos = mep_bid[mb] * (1 + interes)
    print(f"{ahora:%Y-%m-%d %H:%M}  caución {int(c['plazo'])}d del {dia['fecha']}: VWAP {c['tasaPP']:.1f}  rango {c['minimo']:.1f}-{c['maximo']:.1f}  última {c['ultimaTasa']:.1f} TNA")
    print(f"interés neto a {dias} días con ese VWAP: {pct(interes)}")
    print(f"A) MEP {mb} {mep_bid[mb]:.2f} -> caución -> MEP {ma} {mep_ask[ma]:.2f}:     {pct(pesos / mep_ask[ma] - 1)}  (si el MEP no se mueve)")
    print(f"B) MEP {mb} {mep_bid[mb]:.2f} -> caución -> oficial {oa} {of_ask[oa]:.2f}: {pct(pesos / of_ask[oa] - 1)}  (equilibrio: oficial a {pesos:.2f})")
    print(f"C) rulo oficial {oa} {of_ask[oa]:.2f} -> USDT {ca} {c_ask[ca]:.4f} -> venta {ub} {u_bid[ub]:.2f}: {pct(u_bid[ub] / (of_ask[oa] * c_ask[ca]) - 1)}")
    print("Ojo: B exige no haber comprado oficial en los 90 días previos; después de comprarlo no podés comprar bonos con dólares por 90 días.")
    nuevo = not SALIDA.exists()
    with open(SALIDA, "a", newline="") as f:
        w = csv.writer(f)
        if nuevo: w.writerow("momento tipo plataforma valor".split())
        for tipo, dic in (("mep_bid", mep_bid), ("mep_ask", mep_ask), ("oficial_ask", of_ask), ("usdt_usd_ask", c_ask), ("usdt_ars_bid", u_bid),
                          ("caucion", {"vwap": c["tasaPP"], "min": c["minimo"], "max": c["maximo"], "ultima": c["ultimaTasa"]})):
            for k, v in dic.items(): w.writerow([ahora.isoformat(timespec="minutes"), tipo, k, v])


if __name__ == "__main__":
    main()

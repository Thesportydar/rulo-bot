"""Dataset diario, estacionalidad y backtest de fin de año. Lee datos/crudos/, escribe datos/*.csv. Solo stdlib."""
import csv, datetime as d, pathlib, random, statistics as st

BASE = pathlib.Path(__file__).parent / "datos"
F = d.date.fromisoformat
ANIOS = range(2021, 2026)
# Costos (supuestos, ver informe): punta MEP como mitad del spread ida y vuelta; caución neta de arancel en puntos de TNA.
SPREAD_MEP = {"bajo": 0.002, "medio": 0.0084, "alto": 0.0139}
FEE_CAUCION_TNA = 1.5


def leer(n):
    return list(csv.DictReader(open(BASE / "crudos" / f"{n}.csv")))


def escribir(n, filas):
    with open(BASE / f"{n}.csv", "w", newline="") as f:
        w = csv.DictWriter(f, list(filas[0])); w.writeheader(); w.writerows(filas)


def serie(n, col):
    return {x["fecha"]: float(x[col]) for x in leer(n) if x[col] not in ("", "None")}


# --- series base
bonos = {t: serie(t, "close") for t in ("AL30", "AL30D", "GD30", "GD30D")}
mep = {}
for f in bonos["AL30"]:
    r = [bonos[b][f] / bonos[b + "D"][f] for b in ("AL30", "GD30") if f in bonos[b] and f in bonos[b + "D"]]
    if r: mep[f] = sum(r) / len(r)
oficial, cripto = serie("dolar_oficial", "venta"), serie("dolar_cripto", "compra")
usdt = serie("usdtars_binance", "close")
usdt = {k: v for k, v in usdt.items() if k <= max(mep)}  # sin el día en curso, que está incompleto
pase = {k: v for k, v in serie("pase_terceros_1d", "valor").items() if v > 0}

cau = {}  # fecha -> plazo con más monto entre los cortos (el "1 día hábil" efectivo)
for x in leer("caucion_a3"):
    x = {"fecha": x["fecha"], "plazo": int(x["plazo"]), **{k: float(x[k]) for k in ("vwap", "min", "max", "ultima", "monto_ars")}}
    if x["plazo"] <= 6 and x["monto_ars"] > cau.get(x["fecha"], {"monto_ars": 0})["monto_ars"]: cau[x["fecha"]] = x
ruedas = sorted(mep)
ruedas_c = sorted(cau)


def tasa(f):
    """(TNA %, fuente). Antes de dic-2022 no hay caución pública: se usa el pase entre terceros del BCRA como proxy."""
    if f in cau: return cau[f]["vwap"], "caucion_a3"
    if f in pase: return pase[f], "proxy_pase_bcra"
    return None, None


# --- 1. dataset diario 20/12 a 10/1
filas = []
for y in ANIOS:
    dia = d.date(y, 12, 20)
    base = next(mep[f] for f in ruedas if f >= str(dia))
    while dia <= d.date(y + 1, 1, 10):
        f = str(dia); c = cau.get(f, {}); t, src = tasa(f)
        filas.append({"cierre": f"{y}-{y+1}", "fecha": f, "rueda": int(f in mep), "tasa_tna": t, "fuente_tasa": src,
                      "cau_plazo": c.get("plazo"), "cau_min": c.get("min"), "cau_max": c.get("max"), "cau_ultima": c.get("ultima"),
                      "cau_monto_ars": c.get("monto_ars"), "mep_ref": round(mep[f], 2) if f in mep else None,
                      "mep_vs_20dic_pct": round((mep[f] / base - 1) * 100, 2) if f in mep else None,
                      "oficial_venta": oficial.get(f), "usdt_ars_binance": usdt.get(f), "usdt_ars_agregado": cripto.get(f)})
        dia += d.timedelta(1)
escribir("diario_fin_de_anio", filas)

# --- 2. cada fin de mes contra las 20 ruedas previas (control). Desde 2024: antes el volumen de A3 es marginal.
fm = []
for i, f in enumerate(ruedas_c[:-1]):
    if f[:7] == ruedas_c[i + 1][:7] or i < 22: continue
    prev = [cau[x]["vwap"] for x in ruedas_c[i - 21:i - 1]]
    med = st.median(prev)
    fm.append({"mes": f[:7], "fecha": f, "plazo": cau[f]["plazo"], "vwap": cau[f]["vwap"], "mediana_20r_previas": round(med, 2),
               "exceso_pp": round(cau[f]["vwap"] - med, 2), "exceso_rel_pct": round((cau[f]["vwap"] / med - 1) * 100, 1),
               "max": cau[f]["max"], "min": cau[f]["min"], "monto_ars": cau[f]["monto_ars"], "representativo": int(f >= "2024-01")})
escribir("fines_de_mes", fm)
print("== fines de mes (exceso relativo de VWAP vs mediana 20 ruedas)")
rep = [x for x in fm if x["fecha"] >= "2023-12"]
orden = sorted(rep, key=lambda x: -x["exceso_rel_pct"])
for i, x in enumerate(orden, 1):
    if i <= 8 or x["mes"].endswith("-12"): print(i, "/", len(orden), x["mes"], x["vwap"], x["mediana_20r_previas"], x["exceso_rel_pct"], "plazo", x["plazo"])
no_dic = [x["exceso_rel_pct"] for x in rep if not x["mes"].endswith("-12")]
random.seed(1)
bs = sorted(st.median(random.choices(no_dic, k=len(no_dic))) for _ in range(5000))
print("no-diciembre n", len(no_dic), "mediana", st.median(no_dic), "IC95 bootstrap", bs[125], bs[4875], "cuartiles", st.quantiles(no_dic))
largos = [(f, cau[f]["plazo"], round((cau[f]["vwap"] / st.median([cau[x]["vwap"] for x in ruedas_c[i-21:i-1]]) - 1) * 100, 1))
          for i, f in enumerate(ruedas_c) if f >= "2024-01" and i > 21 and cau[f]["plazo"] >= 4 and f[5:7] not in ("12", "01")]
print("feriados largos (plazo>=4) fuera de dic/ene: n", len(largos), "mediana", st.median(x[2] for x in largos), "max", max(largos, key=lambda x: x[2]))

print("\n== ultimas/primeras ruedas: VWAP / exceso vs mediana 20 ruedas previas al 20/12")
for y in ANIOS:
    ant = [tasa(f)[0] for f in ruedas if f < f"{y}-12-20" and tasa(f)[0]][-20:]
    ult = [f for f in ruedas if f"{y}-12-20" <= f <= f"{y}-12-31" and tasa(f)[0]][-4:]
    pri = [f for f in ruedas if f >= f"{y+1}-01-01" and tasa(f)[0]][:4]
    print(y, "base", round(st.median(ant), 1) if ant else None, [(f[5:], round(tasa(f)[0], 1), tasa(f)[1][:4]) for f in ult + pri])

# --- 3. backtest
bt = []
for y in ANIOS:
    dic = [f for f in ruedas if f"{y}-12-26" <= f <= f"{y}-12-31"]
    ene = [f for f in ruedas if f >= f"{y+1}-01-01"][:3]
    for v in dic:
        for c in dic:
            if c < v: continue
            for s in ene:
                pesos, tramos, x = 1.0, [], c
                while x and x < s:
                    t, src = tasa(x)
                    sig = next(r for r in ruedas if r > x)          # vence la rueda siguiente
                    if t is None: x = sig; continue
                    dias = (F(sig) - F(x)).days
                    pesos *= 1 + max(t - FEE_CAUCION_TNA, 0) / 100 * dias / 365
                    tramos.append(f"{x[5:]}:{dias}d@{t:.1f}"); x = sig
                bruto = mep[v] / mep[s] * pesos - 1
                fila = {"cierre": f"{y}-{y+1}", "venta_mep": v, "caucion": c, "recompra": s, "fuente_tasa": src, "tramos": " ".join(tramos),
                        "mep_venta": round(mep[v], 2), "mep_recompra": round(mep[s], 2), "interes_neto_pct": round((pesos - 1) * 100, 3),
                        "efecto_mep_pct": round((mep[v] / mep[s] - 1) * 100, 3), "ret_usd_sin_spread_pct": round(bruto * 100, 3)}
                for k, sp in SPREAD_MEP.items(): fila[f"ret_usd_neto_{k}_pct"] = round(((1 + bruto) * (1 - sp) - 1) * 100, 3)
                fila["suba_mep_equilibrio_medio_pct"] = round((pesos * (1 - SPREAD_MEP["medio"]) - 1) * 100, 3)
                # recompra por oficial: solo personas humanas sin cepo (desde abr-2025)
                fila["ret_usd_salida_oficial_pct"] = round((mep[v] * (1 - SPREAD_MEP["medio"] / 2) * pesos / oficial[s] - 1) * 100, 3) if s > "2025-04-14" else None
                for m in (1000, 10000, 50000): fila[f"usd_final_{m}"] = round(m * (1 + fila["ret_usd_neto_medio_pct"] / 100), 2)
                bt.append(fila)
escribir("backtest", bt)
print("\n== backtest: neto con spread medio, por cierre")
for y in ANIOS:
    b = [x for x in bt if x["cierre"].startswith(str(y))]; r = [x["ret_usd_neto_medio_pct"] for x in b]
    m = max(b, key=lambda x: x["ret_usd_neto_medio_pct"])
    print(y, "n", len(b), "min/med/max", min(r), round(st.median(r), 2), max(r), "ganan", sum(z > 0 for z in r), "| interés med", round(st.median(x["interes_neto_pct"] for x in b), 2), "| mejor", m["venta_mep"], m["caucion"], m["recompra"])
print("\n== caso base: vender y caucionar la última rueda, recomprar en la 1ra de enero")
for y in ANIOS:
    b = [x for x in bt if x["cierre"].startswith(str(y))]; u = max(x["venta_mep"] for x in b); s = min(x["recompra"] for x in b)
    x = next(x for x in b if x["venta_mep"] == u and x["caucion"] == u and x["recompra"] == s)
    print({k: v for k, v in x.items() if k not in ("cierre",) and not k.startswith("usd_final")})
print("\n== distribución del MEP en ventanas equivalentes (última rueda del mes -> primera del siguiente), 2024+")
mv = []
for i, f in enumerate(ruedas[:-1]):
    if f[:7] != ruedas[i + 1][:7] and f >= "2024-01": mv.append((mep[ruedas[i + 1]] / mep[f] - 1) * 100)
print("n", len(mv), "mediana", round(st.median(mv), 2), "cuartiles", [round(q, 2) for q in st.quantiles(mv)], "peor", round(max(mv), 2))

# --- 4. USDT/ARS contra MEP y oficial
pr = []
for f in sorted(usdt):
    ref = next((r for r in reversed(ruedas) if r <= f), None)
    pr.append({"fecha": f, "usdt_ars": usdt[f], "mep_ultimo": round(mep[ref], 2), "oficial_venta": oficial.get(f), "hay_rueda": int(f in mep),
               "prima_vs_mep_pct": round((usdt[f] / mep[ref] - 1) * 100, 2),
               "prima_vs_oficial_pct": round((usdt[f] / oficial[f] - 1) * 100, 2) if f in oficial and f > "2025-04-14" else None})
escribir("prima_usdt", pr)
print("\n== prima USDT")
for y in (2023, 2024, 2025):
    for nom, a, b in (("base 20/11-19/12", f"{y}-11-20", f"{y}-12-19"), ("20-27/12", f"{y}-12-20", f"{y}-12-27"), ("28-31/12", f"{y}-12-28", f"{y}-12-31"), ("1-3/1", f"{y+1}-01-01", f"{y+1}-01-03"), ("4-10/1", f"{y+1}-01-04", f"{y+1}-01-10")):
        z = [x for x in pr if a <= x["fecha"] <= b]
        o = [x["prima_vs_oficial_pct"] for x in z if x["prima_vs_oficial_pct"] is not None]
        print(y, nom, "vs MEP", round(st.median(x["prima_vs_mep_pct"] for x in z), 2), "vs oficial", round(st.median(o), 2) if o else None, "vol USDT med", round(st.median(float(v["volumen_usdt"]) for v in leer("usdtars_binance") if a <= v["fecha"] <= b) / 1e6, 2), "M")
print("ultimas:", [(x["fecha"], x["prima_vs_mep_pct"], x["prima_vs_oficial_pct"]) for x in pr[-6:]])
u = [x for x in pr if x["fecha"] >= "2026-11-20"]; print("20/11 a hoy, prima mediana vs oficial", st.median(x["prima_vs_oficial_pct"] for x in u), "vs MEP", st.median(x["prima_vs_mep_pct"] for x in u))
print("\n== vender USDT en la última rueda de dic, caucionar y recomprar USDT en la 1ra de ene (sin costos)")
for y in (2023, 2024, 2025):
    v = max(f for f in ruedas if f <= f"{y}-12-31"); s = min(f for f in ruedas if f >= f"{y+1}-01-01"); t = tasa(v)[0]; n = (F(s) - F(v)).days
    print(y, v, s, "precio", round((usdt[v] / usdt[s] - 1) * 100, 2), "interés", round((t - 1.5) * n / 365, 2))

print("\n== ¿la prima de fin de año (28-31/12) se sale de lo normal? cambio vs mediana de los 30 días previos, contra todas las ventanas de 4 días")
P = {x["fecha"]: x["prima_vs_mep_pct"] for x in pr}
fs = sorted(P)
def cambio(i): return st.median(P[f] for f in fs[i:i + 4]) - st.median(P[f] for f in fs[i - 38:i - 8])
for y in (2023, 2024, 2025):
    i0 = fs.index(f"{y}-12-28"); obs = cambio(i0)
    ctrl = [cambio(i) for i in range(40, len(fs) - 4) if abs(i - i0) > 10 and abs(i - i0) <= 365]
    print(y, "cambio pp", round(obs, 2), "percentil entre ventanas de ±1 año", round(sum(c < obs for c in ctrl) / len(ctrl) * 100), "n", len(ctrl), "(solapadas)")

print("\n== feriado: USDT con el MEP cerrado, contra último MEP y MEP siguiente")
for y in (2023, 2024, 2025):
    v = max(f for f in ruedas if f <= f"{y}-12-31"); s = min(f for f in ruedas if f >= f"{y+1}-01-01")
    z = [f for f in fs if v < f < s]
    print(y, "USDT antes", usdt[v], "cierres en feriado", [usdt[f] for f in z], "USDT reapertura", usdt[s], "| MEP", round(mep[v], 1), "->", round(mep[s], 1))

dif = [abs(bonos["AL30"][f] / bonos["AL30D"][f] / (bonos["GD30"][f] / bonos["GD30D"][f]) - 1) * 100 for f in ruedas if all(f in b for b in bonos.values())]
print("\n== error de medición del MEP: |AL30 vs GD30| mediana", round(st.median(dif), 2), "p90", round(st.quantiles(dif, n=10)[-1], 2))
for y in ANIOS:
    z = [abs(bonos["AL30"][f] / bonos["AL30D"][f] / (bonos["GD30"][f] / bonos["GD30D"][f]) - 1) * 100 for f in ruedas if f"{y}-12-26" <= f <= f"{y+1}-01-06"]
    print(y, round(st.median(z), 2), round(max(z), 2))
print("\n== 2026: interés neto de 5 días (30/12 -> 4/1) por TNA")
for t in (19, 22.6, 30, 40, 50, 72, 100): print(t, round((t - FEE_CAUCION_TNA) * 5 / 365, 2))
print("\n== operaciones A-E del pedido (neto medio, recompra 1ra rueda de enero)")
for n, v, c in (("A", 28, 29), ("B", 28, 30), ("C", 29, 29), ("D", 29, 30), ("E", 30, 30)):
    print(n, [(x["cierre"], x["ret_usd_neto_medio_pct"]) for x in bt if x["venta_mep"].endswith(f"-{v}") and x["caucion"].endswith(f"-{c}") and x["recompra"] == min(z["recompra"] for z in bt if z["cierre"] == x["cierre"])])

print("\n== salida por oficial: variación del oficial (venta) entre ruedas separadas 5 días corridos, desde 15/4/2025")
of = [(f, oficial[f]) for f in ruedas if f >= "2025-04-15" and f in oficial]
var = [(oficial[str(F(f) + d.timedelta(5))] / p - 1) * 100 for f, p in of if str(F(f) + d.timedelta(5)) in oficial]
q = st.quantiles(var, n=20)
print("n", len(var), "mediana", round(st.median(var), 2), "p75", round(q[14], 2), "p90", round(q[17], 2), "p95", round(q[18], 2), "max", round(max(var), 2))
rec = [(oficial[str(F(f) + d.timedelta(5))] / p - 1) * 100 for f, p in of if f >= "2026-07-01" and str(F(f) + d.timedelta(5)) in oficial]
for u in (0.3, 1.0, 1.3): print("prob. histórica de que el oficial suba más de", u, "%:", round(sum(v > u for v in var) / len(var) * 100), "% | desde jul-2026:", round(sum(v > u for v in rec) / len(rec) * 100), "%")

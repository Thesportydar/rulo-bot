"""Gráficos del informe (requiere matplotlib; solo para regenerar los PNG, el bot no lo usa)."""
import csv, pathlib, datetime as d
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

B = pathlib.Path(__file__).parent; OUT = B / "graficos"
AZUL, NAR, AQUA, TINTA, GRIS, REJ = "#257de0", "#f47230", "#00b894", "#191919", "#666666", "#e7e7e7"
plt.rcParams.update({"font.family": "sans-serif", "font.size": 10, "text.color": TINTA, "axes.edgecolor": "#c2c2c2", "axes.labelcolor": GRIS,
                     "xtick.color": GRIS, "ytick.color": GRIS, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "axes.axisbelow": True, "grid.color": REJ, "grid.linewidth": .8, "lines.linewidth": 2, "savefig.dpi": 130})
leer = lambda n: list(csv.DictReader(open(B / "datos" / f"{n}.csv")))
fl = lambda x: float(x) if x not in ("", None) else None
dia = leer("diario_fin_de_anio"); CIERRES = sorted({x["cierre"] for x in dia})


def cerrar(fig, n, titulo, nota):
    fig.suptitle(titulo, x=.01, ha="left", fontsize=13, fontweight="bold"); fig.text(.01, .005, nota, fontsize=8, color=GRIS)
    fig.tight_layout(rect=(0, .035, 1, .97)); fig.savefig(OUT / n); plt.close(fig)


def xrel(f):  # días desde el 1/1
    x = d.date.fromisoformat(f); return (x - d.date(x.year + (x.month == 12), 1, 1)).days
TX = [-12, -7, -2, 3, 8]; TL = ["20/12", "25/12", "30/12", "4/1", "9/1"]

# 1
fig, ax = plt.subplots(1, 4, figsize=(12, 3.8))
for a, c in zip(ax, CIERRES[1:]):
    z = [x for x in dia if x["cierre"] == c and x["cau_plazo"]]; X = [xrel(x["fecha"]) for x in z]
    a.fill_between(X, [fl(x["cau_min"]) for x in z], [fl(x["cau_max"]) for x in z], color="#cce3fd", lw=0, label="mínimo a máximo del día")
    a.plot(X, [fl(x["vwap"] if "vwap" in x else x["tasa_tna"]) for x in z], color=AZUL, marker="o", ms=4, label="promedio ponderado (VWAP)")
    a.axvline(-.5, color="#c2c2c2", lw=1); a.set_xticks(TX, TL); a.set_title(c, loc="left", fontsize=10); a.set_ylim(0, 110)
ax[0].set_ylabel("TNA %"); ax[0].legend(frameon=False, fontsize=8, loc="lower left")
cerrar(fig, "1_caucion_fin_de_anio.png", "Caución al plazo más corto: el salto aparece en 2024 y 2025, no en 2022 ni 2023", "Fuente: A3 Mercados. En 2022-23 el volumen de A3 era marginal. Sin dato público para 2021-22.")

# 2
z = [x for x in leer("fines_de_mes") if x["fecha"] >= "2023-12"]
fig, ax = plt.subplots(figsize=(12, 4)); dic = [x["mes"].endswith("-12") for x in z]
ax.bar(range(len(z)), [fl(x["exceso_rel_pct"]) for x in z], color=[NAR if q else AZUL for q in dic], width=.7)
for i, x in enumerate(z):
    if dic[i]: ax.text(i, max(fl(x["exceso_rel_pct"]), 0) + 4, f"{fl(x['exceso_rel_pct']):+.0f}%", ha="center")
ax.set_xticks(range(0, len(z), 3), [z[i]["mes"] for i in range(0, len(z), 3)]); ax.set_ylabel("% sobre mediana de 20 ruedas"); ax.grid(axis="x", visible=False)
ax.legend([plt.Rectangle((0, 0), 1, 1, color=NAR), plt.Rectangle((0, 0), 1, 1, color=AZUL)], ["diciembre", "otros meses"], frameon=False)
cerrar(fig, "2_fines_de_mes.png", "Última rueda del mes: diciembre de 2025 fue excepcional; 2024, alto pero no único", "Fuente: A3 Mercados. VWAP de la última rueda contra la mediana de las 20 ruedas previas.")

# 3
c = [x for x in leer("crudos/caucion_a3") if x["fecha"] >= "2025-01" and int(x["plazo"]) <= 6 and float(x["monto_ars"]) > 1e12]
fig, ax = plt.subplots(figsize=(8, 4.8)); fa = [x["fecha"][5:7] == "12" and x["fecha"][8:] >= "26" or x["fecha"][5:] <= "01-08" for x in c]
for cond, col, l in ((False, AZUL, "resto de las ruedas"), (True, NAR, "26/12 al 8/1")):
    ax.scatter([float(x["monto_ars"]) / 1e12 for x, q in zip(c, fa) if q == cond], [float(x["vwap"]) for x, q in zip(c, fa) if q == cond], s=34, color=col, edgecolor="white", lw=.8, label=l)
ax.set_xlabel("monto operado, billones de ARS"); ax.set_ylabel("VWAP, TNA %"); ax.legend(frameon=False)
cerrar(fig, "3_caucion_vs_volumen.png", "Tasa contra volumen: las tasas altas no coinciden con días de poco volumen", "Fuente: A3 Mercados, ruedas desde enero de 2025.")

# 4
fig, ax = plt.subplots(1, 5, figsize=(13, 3.6), sharey=True)
for a, c in zip(ax, CIERRES):
    z = [x for x in dia if x["cierre"] == c and x["mep_ref"]]
    a.plot([xrel(x["fecha"]) for x in z], [fl(x["mep_vs_20dic_pct"]) for x in z], color=AZUL, marker="o", ms=4); a.axhline(0, color="#c2c2c2", lw=1); a.axvline(-.5, color="#c2c2c2", lw=1)
    a.set_xticks(TX[::2], TL[::2]); a.set_title(c, loc="left", fontsize=10)
ax[0].set_ylabel("% desde la primera rueda >= 20/12")
cerrar(fig, "4_mep_fin_de_anio.png", "MEP: el movimiento del dólar es mucho más grande que el interés de unos días", "Fuente: data912, promedio de AL30/AL30D y GD30/GD30D al cierre.")

# 5
p = leer("prima_usdt"); fig, ax = plt.subplots(1, 3, figsize=(12, 3.8), sharey=True)
for a, y in zip(ax, (2023, 2024, 2025)):
    z = [x for x in p if f"{y}-12-10" <= x["fecha"] <= f"{y+1}-01-12"]
    a.plot([xrel(x["fecha"]) for x in z], [fl(x["prima_vs_mep_pct"]) for x in z], color=AZUL); a.axhline(0, color="#c2c2c2", lw=1); a.axvspan(-4, -1, color="#efefef", lw=0)
    a.set_xticks([-22] + TX, ["10/12"] + TL); a.set_title(f"{y}-{y+1}", loc="left", fontsize=10)
ax[0].set_ylabel("prima del USDT sobre el último MEP, %")
cerrar(fig, "5_usdt_vs_mep.png", "USDT contra MEP: no hay caída por ventas de fin de año", "Fuente: Binance USDTARS (cierre diario) y data912. Banda gris: 28 al 31/12.")

# 6
f = leer("fotos"); m = f[0]["momento"]; q = sorted(((x["plataforma"], float(x["valor"])) for x in f if x["momento"] == m and x["tipo"] == "usdt_usd_ask"), key=lambda x: -x[1])
fig, ax = plt.subplots(figsize=(8, 4)); ax.barh([x[0] for x in q], [(x[1] - 1) * 100 for x in q], color=AZUL, height=.6); ax.grid(axis="y", visible=False)
for i, x in enumerate(q): ax.text((x[1] - 1) * 100 + .1, i, f"{(x[1]-1)*100:.1f}%", va="center")
ax.set_xlabel("costo de pasar USD a USDT, % sobre 1:1")
cerrar(fig, "6_conversion_usd_usdt.png", f"Convertir USD a USDT: única foto disponible ({m[:10]})", "Fuente: CriptoYa, totalAsk para 1.000 USDT. No hay serie histórica pública: foto.py empieza a construirla.")

# 7
b = leer("backtest"); fig, ax = plt.subplots(1, 5, figsize=(13, 4), sharey=True)
for a, c in zip(ax, CIERRES):
    z = [x for x in b if x["cierre"] == c and x["venta_mep"] == x["caucion"]]; ent = sorted({x["venta_mep"] for x in z}); sal = sorted({x["recompra"] for x in z})
    for j, (s, col) in enumerate(zip(sal, (AZUL, NAR, AQUA))):
        a.plot([ent.index(x["venta_mep"]) for x in z if x["recompra"] == s], [fl(x["ret_usd_neto_medio_pct"]) for x in z if x["recompra"] == s], color=col, marker="o", ms=6, label=f"{j+1}ª rueda de enero")
    a.axhline(0, color="#666666", lw=1); a.set_xticks(range(len(ent)), [f"{e[8:]}/12" for e in ent]); a.set_title(c, loc="left", fontsize=10); a.margins(x=.12)
ax[0].set_ylabel("retorno neto en USD, %"); ax[0].legend(frameon=False, fontsize=8, title="recompra", title_fontsize=8); fig.supxlabel("fecha de venta de USD y colocación", fontsize=9, color=GRIS, y=.04)
cerrar(fig, "7_retornos_estrategia.png", "MEP → caución → MEP: el signo depende del dólar, no de la tasa", "Costo ida y vuelta de MEP 0,84% y arancel de caución 1,5 puntos de TNA. 2021-22 usa el pase entre terceros del BCRA como proxy.")

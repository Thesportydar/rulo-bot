# Fin de año: ¿conviene pasarse a pesos y caucionar?

Investigación al 22/12/2026. Cubre los cierres 2021-22 a 2025-26, con datos públicos y reproducibles.

## Resumen

1. **Vender MEP, caucionar y recomprar MEP no le ganó de forma confiable a quedarse en dólares.** De 141 combinaciones simuladas, 39 dieron positivo con costos medios. Vendiendo y colocando en la última rueda y recomprando en la primera de enero, perdió en 4 de 5 años (de −1,9% a +0,4%).
2. **El salto de tasas de fin de año no es una regla.** Se ve en 2024 (28% → 35% TNA) y en 2025 (21% → 72%). No se ve en 2022 ni en 2023, y el proxy de 2021 tampoco lo muestra. Son dos casos de cinco.
3. **El calendario de este año ayuda.** El 31/12 no hay rueda, así que la caución del miércoles 30/12 vence el lunes 4/1: 5 días corridos. Aun así el interés neto es chico: 0,29% a la tasa actual (22,6%) y 0,97% si se repitiera el 72% de 2025.
4. **Recomprar por oficial cambia la cuenta**, porque hoy el oficial está por debajo del MEP. Con las cotizaciones del 22/12, MEP → caución → oficial daría entre +1,0% (oficial a 1.650) y +1,6% (a 1.640). La mayor parte es la brecha entre los dos dólares, no la caución, y se pierde si el oficial sube.
5. **Restricción decisiva:** si compraste oficial en los últimos 90 días, te comprometiste a no comprar bonos con dólares. Vender dólares por MEP es exactamente eso, así que **quien viene haciendo el rulo con oficial no puede usar la entrada por MEP**.

**Qué haría:** no vendería dólares para caucionar. Si el 30/12 ya tenés pesos del rulo, caucionarlos hasta el 4/1 suma entre 0,3% y 1%, a cambio de quedar expuesto a que suba el dólar esos días.

## Respuestas a las preguntas del pedido

| Pregunta | Respuesta | Confianza |
|---|---|---|
| ¿Hay suba recurrente de la caución? | No demostrada: 2 de 5 cierres | Media |
| ¿Qué día aparece? | El promedio subió más en la **última rueda (30/12)**, no el 28 o 29. Siguió alto el 2/1 | Media, 2 casos |
| ¿Es falta genuina de liquidez? | En 2025 sí hay señales: subió el promedio sobre $3,8 billones operados, y también el pase entre terceros (33% → 76%) | Media |
| ¿Influyen los impuestos? | El incentivo existe; no hay datos para medir su efecto | Baja |
| ¿Se distorsiona el USDT/ARS? | No baja. La prima sobre el MEP subió en 2024 y 2025 y bajó en 2023. Solo 2025 se sale de lo normal | Baja |
| ¿Se encarece pasar USD a USDT? | **Sin respuesta**: no encontré serie histórica pública | — |
| ¿Mejores fechas? | Cambian cada año, según el dólar. No hay una fecha ganadora | Alta |
| ¿Le gana a quedarse en USD? | No de forma consistente | Media |
| ¿Justifica la complejidad? | Por MEP ida y vuelta, no. Para pesos ociosos, sí | Media |

## 1. Cauciones

![Caución](graficos/1_caucion_fin_de_anio.png)

TNA promedio ponderada por monto (VWAP), al plazo más corto:

| Cierre | Base* | Anteúltima rueda | Última rueda | 1.ª de enero | 2.ª de enero |
|---|---|---|---|---|---|
| 2021-22 (proxy) | 31,1 | 30,5 | 31,1 | 30,1 | 30,0 |
| 2022-23 | 64,3 | 64,1 | 64,4 | 63,7 | 63,9 |
| 2023-24 | 105,3 | 87,6 | 87,5 | 87,1 | 87,2 |
| 2024-25 | 30,3 | 30,0 | **34,6** | **34,6** | 31,9 |
| 2025-26 | 20,5 | 31,9 | **72,3** | **52,3** | 31,6 |

*Mediana de las 20 ruedas previas al 20/12. La base de 2023 es anterior a la baja de tasas de ese mes: es política monetaria, no estacionalidad.

**El "140%" del 29/12/2025 no era una tasa a la que se pudiera colocar todo.** Fue un pico al cierre con poco volumen, según [Perfil](https://www.perfil.com/noticias/economia/las-tasas-en-pesos-se-dispararon-al-140-que-paso-y-que-significa.phtml). El promedio del día fue 31,9% en A3 y 31,5% según esa nota. Al día siguiente el promedio sí fue alto (72%), pero con un rango de 16% a 106%: el horario de colocación pesó más que la fecha.

**Contra otros fines de mes:** entre 36, diciembre de 2025 fue el 1.º (+248% sobre su mediana), 2024 el 3.º (+21%, similar a julio de 2025 y de 2026) y 2023 el 26.º. En los demás meses la mediana es +2,4% (IC 95% bootstrap: −0,4 a +3,7). **El récord ni siquiera fue en fin de año:** el promedio llegó a 103% el 15/10/2025 y a 71% el 14/8/2025. La segunda mitad de 2025 fue tensa en general, y eso debilita la explicación estacional.

![Fines de mes](graficos/2_fines_de_mes.png)
![Tasa y volumen](graficos/3_caucion_vs_volumen.png)

## 2. Posibles causas

- **Bancos y encajes.** Es la explicación mejor respaldada para 2025. [El Día](https://www.eldia.com/nota/2025-12-31-2-50-18-las-tasas-del-letargo-a-picos-de-hasta-un-140-politica-y-economia), citando a PPI, menciona un encaje diario de 75% contra un 25% histórico, reservas de liquidez agotadas y demanda de pesos de fin de año. Apunta a un problema de régimen de 2025 más que a una ley estacional.
- **Bienes Personales.** Hay incentivo: al 31/12 las cajas de ahorro, plazos fijos, títulos públicos y acciones argentinas no suman a la base, mientras que **cauciones, saldo en el broker, CEDEARs, cripto y efectivo sí** ([Diario de Cuyo](https://www.diariodecuyo.com.ar/argentina/bienes-personales-2026-que-hacer-los-dolares-antes-fin-ano-pagar-menos-impuestos-n6590697), [Welfi](https://blog.welfi.com.ar/impuestos-inversiones-2026-bienes-personales-ganancias/)). No pude medir si eso mueve tasas o precios.
- **Cierre de balances, aguinaldo e impuestos.** Lo citan analistas en la prensa. No encontré datos que separen cada efecto.
- **Calendario.** Una colocación larga por sí sola no explica el salto: en 25 ruedas con plazo de 4 días o más, fuera de diciembre y enero, la mediana fue apenas +2,6%.

**Impacto para vos:** si superás el mínimo de 2026 (unos $512 millones), tener la plata en caución el 31/12 en vez de en una caja de ahorro puede costar entre 0,5% y 0,75% del excedente. Eso se come el interés de los 5 días. Además, los intereses de caución pagarían Ganancias según la lectura mayoritaria que cita Welfi. Consultalo con un contador.

## 3. Backtest MEP → caución → MEP

![Retornos](graficos/7_retornos_estrategia.png)

Caso simple: vender y caucionar en la última rueda, recomprar en la primera de enero.

| Cierre | Interés neto | Efecto del dólar | Neto, costo bajo (0,2%) | Neto, costo medio (0,84%) | Neto, costo alto (1,39%) |
|---|---|---|---|---|---|
| 2021-22 (proxy) | +0,32% | −0,20% | −0,08% | −0,72% | −1,27% |
| 2022-23 | +0,52% | −0,03% | +0,28% | −0,36% | −0,91% |
| 2023-24 | +0,94% | +0,35% | +1,09% | +0,44% | −0,12% |
| 2024-25 | +0,27% | +0,30% | +0,37% | −0,27% | −0,83% |
| 2025-26 | +0,58% | −1,63% | −1,25% | −1,89% | −2,43% |

- **El año de tasas más altas fue el peor de este caso**: el MEP subió 1,7% y tapó el interés.
- **La pérdida máxima es mucho mayor que la ganancia máxima**: −11,2% en 2023-24 (el MEP saltó en enero) contra +1,8%.
- **Los costos definen el signo.** El medio y el alto son los spreads actuales de Fiwind y Cocos; el bajo es un supuesto para quien opera los bonos a mano.
- **El monto casi no cambia el porcentaje.** USD 50.000 son unos $83 millones, contra más de $2 billones diarios en caución. No modelé comisiones mínimas.

Las estrategias A a E del pedido, con costo medio y recompra en la primera rueda de enero:

| | 2021-22 | 2022-23 | 2023-24 | 2024-25 | 2025-26 |
|---|---|---|---|---|---|
| A: vende 28, coloca 29 | −2,75% | +1,58% | −4,05% | n/d | n/d |
| B: vende 28, coloca 30 | −2,83% | +1,40% | n/d | n/d | n/d |
| C: vende 29, coloca 29 | −1,79% | +1,09% | +0,44% | n/d | −1,53% |
| D: vende 29, coloca 30 | −1,86% | +0,92% | n/d | n/d | −1,61% |
| E: vende 30, coloca 30 | −0,72% | −0,36% | n/d | −0,27% | −1,89% |

n/d: alguna de esas fechas no tuvo rueda. Todas las combinaciones, los montos y los precios de equilibrio están en `datos/backtest.csv`.

![MEP](graficos/4_mep_fin_de_anio.png)

## 4. Salir por dólar oficial

Solo se puede probar en 2025-26, porque antes había cepo. Las 9 combinaciones que venden y colocan el mismo día dieron entre −0,84% y +0,42%, y 3 fueron positivas.

Foto del 22/12/2026 a la 1:26, con el mercado cerrado (hay que revalidarla con precios operables):

| Paso | Valor |
|---|---|
| Venta MEP (Fiwind) | 1.661,83 |
| Interés neto a 5 días, 22,6% TNA | +0,29% |
| Compra oficial | 1.640 (Balanz) a 1.650 (Brubank, Ualá, Cocos) |
| Resultado si nada se mueve | +1,6% a +1,0% |
| Oficial de equilibrio | 1.666,63 |

El riesgo es que el oficial suba esos días. En ventanas de 5 días desde abril de 2025 subió más de 1% el 25% de las veces; desde julio de 2026, el 8%.

**La regla de los 90 días.** El [texto ordenado del BCRA](https://www.bcra.gob.ar/archivos/Pdfs/Texord/t-excbio.pdf) (punto 3.8.5, al 26/11/2026) exige que quien compra oficial se comprometa a no concertar "compras de títulos valores con liquidación en moneda extranjera" por 90 días corridos. En la práctica:

- Vender por MEP primero y comprar oficial después: el punto 3.8.5 mira hacia adelante, así que no lo impide. Es mi lectura; confirmalo con tu banco.
- Haber comprado oficial hace menos de 90 días y vender por MEP: no.
- Repetirlo: como mucho una vez cada 90 días.

## 5. USDT

![Prima USDT](graficos/5_usdt_vs_mep.png)

| Prima mediana sobre MEP | 20/11 al 19/12 | 28 al 31/12 | 1 al 3/1 |
|---|---|---|---|
| 2023-24 | 0,2% | −0,2% | −0,9% |
| 2024-25 | 3,7% | 4,5% | 3,7% |
| 2025-26 | 2,4% | 4,1% | 2,7% |

- **Hipótesis A (venta de USDT para hacerse de pesos): no se observa.** En 2024 y 2025 la prima subió. Contra todas las ventanas de 4 días de ±1 año, el cambio de 2025 está en el percentil 98 y el de 2024 en el 72.
- **Hipótesis B (la conversión se encarece): no se puede probar.** Importa para el rulo, porque una prima más alta no sirve si la conversión sube lo mismo. Hoy la más barata es Fiwind, 5,8% sobre 1:1.
- **Hipótesis C (salto con el mercado cerrado): no se observa.** En los tres feriados el USDT cerró a menos de 1,6% del valor previo, y la mayor diferencia fue una baja (2023-24). En 2025-26 quedó quieto mientras el MEP reabrió 1,7% arriba.
- **Vender USDT, caucionar y recomprar USDT**, sin costos: +1,6% en 2023-24, +1,9% en 2024-25 y +0,2% en 2025-26. Evita la conversión USD/USDT. Son tres casos y falta descontar el spread de cada exchange.

![Conversión](graficos/6_conversion_usd_usdt.png)

### Escenarios combinados

| Escenario | Conclusión |
|---|---|
| 1. MEP → caución → MEP | No supera a quedarse en USD de forma confiable |
| 2. USD → USDT → ARS → USDT → USD | Paga la conversión dos veces. Hoy en Fiwind (compra 1,058, venta 1,050) son 0,8% antes del resto |
| 3. MEP → caución, y volver por la ruta más barata | Hoy la vuelta más barata es el oficial. Volver por USDT es caro: cotiza 5% sobre el MEP |
| 4. USDT antes del feriado | Sin prima de feriado visible en 3 años; no hay ventaja medible |

## 6. Calendario 2026-27

Según el [calendario oficial de BYMA](https://www.byma.com.ar/mercado/calendario-bursatil) y [Infobae](https://www.infobae.com/economia/2026/12/21/los-bancos-atenderan-al-publico-con-normalidad-el-24-de-diciembre-como-operaran-durante-las-fiestas/):

| Fecha | Mercado | Qué implica |
|---|---|---|
| Jue 24/12 | Negocia hasta las 15, **sin liquidación** | Lo operado a 24 h liquida el lunes 28 |
| Vie 25/12 | Cerrado | |
| Lun 28 y mar 29/12 | Normal | El 29 es el último día para vender MEP a **24 h** y tener pesos el 30 |
| **Mié 30/12** | Última rueda | Último día para vender MEP en **contado inmediato** y caucionar. Vence el 4/1 |
| Jue 31/12 y vie 1/1 | Sin negociación ni liquidación | No se puede salir de la caución |
| **Lun 4/1** | Reapertura | Vence la caución; primera recompra posible. Preguntale al broker a qué hora acredita |

El 28, 29, 30/12 y 4/1 no figuran como excepción en el calendario; los tomo como ruedas normales. El vencimiento a 5 días es una deducción del calendario: confirmalo en la pantalla del broker antes de colocar.

## 7. Qué mirar

`python3 foto.py` calcula las tres rutas en vivo y guarda las cotizaciones por plataforma en `datos/fotos.csv`. Corrido varias veces por día hasta el 10/1, junta la serie de USD/USDT que hoy falta.

| Indicador | Señal |
|---|---|
| Caución: promedio y última tasa | Con menos de 40% TNA, 5 días dejan menos de 0,55% |
| Caución: hora | Con rangos como el de 2025, repartir la colocación durante el día reduce el riesgo de entrar en el mínimo |
| Volumen de caución | Una tasa alta con poco monto es un pico, no una oportunidad |
| MEP vendedor contra oficial comprador | La ruta B depende de esta brecha |
| Conversión USD/USDT y USDT/ARS | Mirarlas juntas: importa el resultado del rulo, no cada una |
| Profundidad del libro | No la cubre `foto.py`; revisala en el exchange antes de operar |

## 8. Riesgos

- **Dólar:** es el riesgo principal. Con costo medio, el equilibrio queda en una *baja* del MEP de 0,55% al 22,6% de TNA; recién con unos 63% de TNA el interés cubre el costo.
- **Iliquidez:** del 30/12 al 4/1 no podés salir aunque el dólar se mueva.
- **Contraparte:** la caución tiene garantía y el mercado como contraparte central. Los exchanges no tienen esa protección.
- **USDT:** riesgo de pérdida de paridad y de demoras o límites de retiro.
- **Normativo:** el BCRA puede cambiar las reglas, como hizo en septiembre de 2025.

## 9. Método, supuestos y datos faltantes

**Fuentes:** caución de A3 Mercados (VWAP, mínimo, máximo, monto por plazo), bonos de data912, oficial de argentinadatos, USDT/ARS de Binance, pases y BADLAR del BCRA.

**Supuestos míos:** arancel de caución de 1,5 puntos de TNA; costos de MEP según spreads del 22/12/2026 aplicados a todos los años; colocación al promedio del día y renovación en cada rueda; operación en contado inmediato.

**Límites que afectan las conclusiones:**

- **Son pocos casos.** Con 5 cierres no hay significancia estadística posible; las 141 combinaciones están muy correlacionadas entre sí.
- **El MEP es una referencia, no un precio ejecutable.** AL30 y GD30 difieren 0,34% en la mediana, y hasta 3,8% a fines de 2022. Los resultados de menos de 0,5% (y todo 2022-23) no se distinguen de cero.
- **Hasta abril de 2025 había parking y otras restricciones** para comprar MEP. El backtest no las modela, así que esos años son teóricos.
- **La serie "bolsa" de argentinadatos quedó congelada del 19 al 31/12/2025.** Por eso no la usé para el MEP.
- **El oficial es un valor de referencia**, no el mejor precio entre bancos.

| Falta | Cómo conseguirlo |
|---|---|
| Caución 2021-22, y 2022-23 con volumen representativo | Serie histórica de BYMA (BYMADATA, pago) |
| Caución operación por operación | BYMADATA o A3, a pedido |
| Conversión USD/USDT histórica por exchange | Pedirla a CriptoYa; hacia adelante, `foto.py` o los logs del bot |
| Libro de órdenes y P2P históricos | Proveedor pago; no hallé fuente pública |
| USDT/ARS antes de abril de 2023 | Pedirla a los exchanges |
| Flujos por Bienes Personales | Depósitos diarios del BCRA y tenencias de Caja de Valores; no lo analicé |

**No hice:** resolución horaria, análisis de volumen de acciones y bonos, CCL, ni comparación entre exchanges a lo largo del tiempo.

## Archivos

- `datos/diario_fin_de_anio.csv`: 20/12 al 10/1 de cada cierre. `datos/backtest.csv`, `datos/fines_de_mes.csv`, `datos/prima_usdt.csv`, `datos/crudos/`.
- Para regenerar: `python3 descargar.py && python3 analisis.py`; los gráficos, con `python3 graficos.py` (requiere matplotlib).

No es asesoramiento financiero. Los resultados pasados no garantizan los futuros.

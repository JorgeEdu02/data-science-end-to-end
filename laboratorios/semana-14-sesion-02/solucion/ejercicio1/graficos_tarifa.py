"""Ejercicio 1: los resultados de noviembre, para dos audiencias.

tarifas_noviembre.csv tiene los 1156 viajes de noviembre del monitoreo de
la Semana 13: la tarifa que estimo la version 1 del modelo, la que se
cobro, y si el viaje tenia tarifa fija. Este script calcula el resumen por
semana y dibuja dos graficos con los mismos datos: uno para el equipo de
datos (grafico_tecnico.png) y otro para la gerencia (grafico_ejecutivo.png).

    python graficos_tarifa.py
"""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

MAE_PRUEBA = 1.17

viajes = pd.read_csv("tarifas_noviembre.csv")
viajes["semana"] = pd.to_datetime(viajes["fecha_hora_inicio"]).dt.to_period("W").dt.start_time.dt.strftime("%d/%m")
viajes["error"] = (viajes["tarifa_cobrada"] - viajes["tarifa_estimada"]).abs()
viajes["diferencia"] = viajes["tarifa_cobrada"] - viajes["tarifa_estimada"]

viajes["pagan_20_mas"] = viajes["tarifa_cobrada"] > 1.2 * viajes["tarifa_estimada"]
resumen = viajes.groupby("semana", sort=False).agg(viajes=("error", "size"), mae=("error", "mean"), pagan_20_mas=("pagan_20_mas", "mean"), diferencia=("diferencia", "mean")).round(3)
print(resumen.to_string())

# El grafico tecnico: el MAE por semana, separado por tipo de tarifa, con
# el MAE de prueba como referencia.
por_tipo = viajes.groupby(["semana", "es_tarifa_fija"], sort=False)["error"].mean().unstack()
por_tipo = por_tipo.reindex(index=resumen.index, columns=[0, 1])
por_tipo.columns = ["Taximetro", "Tarifa fija"]
figura, eje = plt.subplots(figsize=(7, 4))
por_tipo.plot(kind="bar", ax=eje)
eje.axhline(MAE_PRUEBA, linestyle="--", color="gray", label="MAE de prueba")
eje.set(title="Error de tarifa por semana y tipo", xlabel="Semana", ylabel="MAE (USD)")
eje.legend()
figura.tight_layout()
figura.savefig("grafico_tecnico.png", dpi=150)

# El grafico ejecutivo: una sola serie, con el mensaje en el titulo.
figura, eje = plt.subplots(figsize=(7, 4))
valores = resumen["pagan_20_mas"] * 100
barras = eje.bar(valores.index, valores, color=["steelblue"] * max(0, len(valores)-2) + ["darkorange"] * min(2, len(valores)))
eje.bar_label(barras, fmt="%.1f%%")
eje.set(title="Mas pasajeros pagaron sobre lo estimado al final de noviembre", xlabel="Semana", ylabel="Pasajeros (%)")
eje.set_ylim(0, max(valores.max() * 1.2, 1))
figura.tight_layout()
figura.savefig("grafico_ejecutivo.png", dpi=150)
print("Graficos guardados: grafico_tecnico.png y grafico_ejecutivo.png")

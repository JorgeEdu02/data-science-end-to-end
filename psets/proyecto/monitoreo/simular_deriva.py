"""Genera la referencia y simula deriva de datos y conceptual.

Desde psets/proyecto: python -m monitoreo.simular_deriva
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import train_test_split

from modelado.pipeline_proyecto import FEATURES, crear_modelo
from monitoreo.deriva import calcular_psis, referencia_desde

RAIZ = Path(__file__).resolve().parents[3]
DATOS = RAIZ / "laboratorios/semana-13-sesion-01/starter/ejercicio1/viajes_features.csv"
DIRECTORIO = Path(__file__).resolve().parent


def ejecutar():
    datos = pd.read_csv(DATOS)
    entrenar, prueba = train_test_split(datos, test_size=0.2, random_state=42)
    modelo = crear_modelo(64)
    modelo.fit(entrenar[FEATURES], entrenar["tarifa"])
    referencia = referencia_desde(entrenar, ventana=300, umbral=0.22)
    rng = np.random.default_rng(42)

    def muestrear(pesos=None):
        probabilidades = pesos / pesos.sum() if pesos is not None else None
        indices = rng.choice(len(prueba), size=300, replace=True, p=probabilidades)
        return prueba.iloc[indices].copy()

    normales = []
    for _ in range(200):
        valores = calcular_psis(referencia, muestrear())
        normales.append(max(valores.values()))
    maximo = float(max(normales))
    p99 = float(np.quantile(normales, 0.99))
    referencia["umbral"] = round(max(0.22, p99 + 0.02), 3)

    normal = muestrear()
    pesos = np.where(prueba["zona_origen"].eq("JFK Airport"), 8.0, 1.0)
    feriado = muestrear(pesos)
    conceptual = normal.copy()
    conceptual["tarifa"] = np.where(
        conceptual["es_tarifa_fija"].eq(1),
        conceptual["tarifa"],
        conceptual["tarifa"] * 1.2,
    )

    escenarios = {}
    for nombre, muestra in [
        ("normal", normal), ("feriado_aeropuerto_x8", feriado),
        ("aumento_tarifa_20pct", conceptual),
    ]:
        psis = calcular_psis(referencia, muestra)
        mae = mean_absolute_error(muestra["tarifa"], modelo.predict(muestra[FEATURES]))
        escenarios[nombre] = {
            "psi_distancia": round(psis["distancia_km"], 4),
            "psi_zona": round(psis["zona_origen"], 4),
            "mae_usd": round(float(mae), 3),
        }
    informe = {
        "fuente": str(DATOS.relative_to(RAIZ)),
        "tamano_ventana": 300,
        "ventanas_normales": 200,
        "psi_normal_maximo": round(maximo, 4),
        "psi_normal_p99": round(p99, 4),
        "umbral": referencia["umbral"],
        "escenarios": escenarios,
        "nota": "Simulacion de laboratorio, no monitoreo real en produccion.",
    }
    (DIRECTORIO / "referencia_deriva.json").write_text(
        json.dumps(referencia, indent=2), encoding="utf-8",
    )
    (DIRECTORIO / "resultado_deriva.json").write_text(
        json.dumps(informe, indent=2), encoding="utf-8",
    )
    print(json.dumps(informe, indent=2))
    return informe


if __name__ == "__main__":
    ejecutar()

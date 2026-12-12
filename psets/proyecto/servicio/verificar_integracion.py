"""Verifica registro, promocion, exportacion y API con MLflow real.

Desde psets/proyecto: python -m servicio.verificar_integracion
Requiere MLflow disponible y usa solo datos de demostracion.
"""
import json
from pathlib import Path

import joblib
import mlflow
import numpy as np
import pandas as pd
from fastapi.testclient import TestClient
from mlflow import MlflowClient
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import train_test_split

from modelado.pipeline_proyecto import FEATURES
from servicio.config import ALIAS, NOMBRE_MODELO, TRACKING_URI
from servicio.crear_decision import DESTINO, escribir
from servicio.exportar_modelo import exportar
from servicio.promover import promover
from servicio.registrar_modelo import DATOS, registrar


def verificar():
    mlflow.set_tracking_uri(TRACKING_URI)
    cliente = MlflowClient(tracking_uri=TRACKING_URI)
    candidatos = []

    for neuronas in (64, 8):
        version, mae = registrar(neuronas)
        registrada = cliente.get_model_version(NOMBRE_MODELO, version)
        corrida = cliente.get_run(registrada.run_id)
        assert np.isclose(mae, corrida.data.metrics["mae"])
        assert str(corrida.data.params["neuronas"]) == str(neuronas)
        candidatos.append({
            "version": str(version),
            "run_id": registrada.run_id,
            "neuronas": neuronas,
            "mae": round(float(mae), 6),
        })

    ganadora = min(candidatos, key=lambda item: item["mae"])
    assert promover(ganadora["version"]) is True
    alias = cliente.get_model_version_by_alias(NOMBRE_MODELO, ALIAS)
    assert str(alias.version) == ganadora["version"]
    assert alias.run_id == ganadora["run_id"]

    assert exportar() == ganadora["version"]
    assert escribir() == ganadora["run_id"]
    assert ganadora["run_id"] in DESTINO.read_text(encoding="utf-8")

    directorio = Path(__file__).resolve().parent
    archivo_version = (directorio / "modelo_version.txt").read_text(encoding="utf-8").strip()
    assert archivo_version == ganadora["version"]
    modelo = joblib.load(directorio / "modelo.joblib")

    viajes = pd.read_csv(DATOS)
    entrada = viajes.iloc[0]
    ejemplo = {
        "fecha_hora_inicio": str(entrada["fecha_hora_inicio"]).replace(" ", "T"),
        "zona_origen": entrada["zona_origen"],
        "zona_destino": entrada["zona_destino"],
        "distancia_km": float(entrada["distancia_km"]),
        "pasajeros": int(entrada["pasajeros"]) if pd.notna(entrada["pasajeros"]) else None,
        "metodo_pago": entrada["metodo_pago"] if pd.notna(entrada["metodo_pago"]) else None,
    }

    from servicio import api

    assert api.version_modelo == ganadora["version"]
    assert api.modelo is not None
    with TestClient(api.app) as test:
        salud = test.get("/salud")
        assert salud.status_code == 200
        assert salud.json()["version_modelo"] == ganadora["version"]

        prediccion = test.post("/predecir", json=ejemplo)
        assert prediccion.status_code == 200, prediccion.text
        resultado = prediccion.json()
        assert resultado["version_modelo"] == ganadora["version"]
        assert isinstance(resultado["tarifa_estimada"], (float, int))
        assert len(resultado["id_prediccion"]) == 32

    _, _, y_entrenamiento, y_prueba = train_test_split(
        viajes[FEATURES], viajes["tarifa"], test_size=0.2, random_state=42
    )
    mae_base = float(mean_absolute_error(
        y_prueba, np.full(len(y_prueba), y_entrenamiento.median())
    ))

    informe = {
        "origen": "ensayo reproducible de laboratorio con MLflow",
        "tracking_uri": TRACKING_URI,
        "modelo": NOMBRE_MODELO,
        "alias": ALIAS,
        "candidatos": candidatos,
        "ganadora": ganadora,
        "mae_linea_base_mediana": round(mae_base, 6),
        "tarifa_ejemplo": resultado["tarifa_estimada"],
        "version_api": resultado["version_modelo"],
        "version_exportada": archivo_version,
        "archivo_decision": str(DESTINO),
    }
    (directorio / "resultado_integracion.json").write_text(
        json.dumps(informe, indent=2) + "\n", encoding="utf-8"
    )
    print("INTEGRACION OK")
    print(json.dumps(informe, indent=2))
    return informe


if __name__ == "__main__":
    verificar()

"""Pruebas controladas de PSI y ventana."""
import pandas as pd

from monitoreo.deriva import MonitorDeDeriva, calcular_psis, referencia_desde


def test_psi_estable_cercano_a_cero():
    datos = pd.DataFrame({
        "distancia_km": [1.0, 2.0, 3.0, 4.0] * 75,
        "zona_origen": ["A", "B", "A", "B"] * 75,
    })
    referencia = referencia_desde(datos, ventana=300)
    psis = calcular_psis(referencia, datos)
    assert abs(psis["distancia_km"]) < 1e-8
    assert abs(psis["zona_origen"]) < 1e-8


def test_ventana_alejada_dispara_alerta():
    datos = pd.DataFrame({
        "distancia_km": [1.0, 2.0, 3.0, 4.0] * 75,
        "zona_origen": ["A", "B", "A", "B"] * 75,
    })
    monitor = MonitorDeDeriva(referencia_desde(datos, ventana=20))
    for _ in range(20):
        monitor.registrar({"distancia_km": 30.0, "zona_origen": "C"})
    estado = monitor.estado()
    assert estado["alerta"] is True
    assert estado["psi"]["distancia_km"] > estado["umbral"]
    assert estado["psi"]["zona_origen"] > estado["umbral"]


def test_monitor_no_alerta_con_muestra_insuficiente():
    datos = pd.DataFrame({
        "distancia_km": [1.0, 2.0, 3.0, 4.0] * 5,
        "zona_origen": ["A", "B", "A", "B"] * 5,
    })
    monitor = MonitorDeDeriva(referencia_desde(datos, ventana=20))
    monitor.registrar({"distancia_km": 10, "zona_origen": "C"})
    assert monitor.estado()["estado"] == "acumulando"

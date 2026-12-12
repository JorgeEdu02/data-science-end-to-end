"""Pruebas de features y transformaciones sin datasets externos."""
import pandas as pd
import pytest
from sklearn.dummy import DummyRegressor
from sklearn.pipeline import Pipeline

from modelado.pipeline_proyecto import FEATURES, agregar_features, preparar


def caso(fecha, origen="Midtown", destino="JFK Airport", distancia=26.4):
    return {
        "fecha_hora_inicio": fecha,
        "zona_origen": origen,
        "zona_destino": destino,
        "distancia_km": distancia,
        "pasajeros": 2,
        "metodo_pago": "tarjeta",
    }


def test_features_hora_pico():
    datos = agregar_features(pd.DataFrame([caso("2026-11-02 08:30")]))
    assert datos.iloc[0]["es_hora_pico"] == 1
    assert datos.iloc[0]["es_fin_de_semana"] == 0


def test_features_tarifa_fija_ambos_sentidos():
    datos = agregar_features(pd.DataFrame([
        caso("2026-11-02 08:30"),
        caso("2026-11-02 12:30", "JFK Airport", "Midtown"),
        caso("2026-11-02 12:30", "Queens", "Brooklyn"),
    ]))
    assert datos["es_tarifa_fija"].tolist() == [1, 1, 0]


def test_features_fin_de_semana():
    datos = agregar_features(pd.DataFrame([caso("2026-11-07 08:30")]))
    assert datos.iloc[0]["es_fin_de_semana"] == 1
    assert datos.iloc[0]["es_hora_pico"] == 0


def test_preparacion_faltantes_y_categorias_nuevas():
    base = agregar_features(pd.DataFrame([
        caso("2026-11-02 08:30"),
        caso("2026-11-03 09:30", "Queens", "Brooklyn", 7.0),
    ]))
    nuevo = agregar_features(pd.DataFrame([caso("2026-11-04 10:30", "Zona Nueva", "Brooklyn", None)]))
    transformador = preparar()
    transformador.fit(base[FEATURES])
    valores = transformador.transform(nuevo[FEATURES])
    assert valores.shape[0] == 1
    assert valores.shape[1] >= len(FEATURES)
    assert pd.notna(valores).all()

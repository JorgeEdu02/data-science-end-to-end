"""PSI de distancia y zona para ventanas recientes de predicciones."""
import json
from collections import deque
from pathlib import Path

import numpy as np
import pandas as pd


def referencia_desde(datos, ventana=300, umbral=0.22):
    distancias = pd.to_numeric(datos["distancia_km"], errors="coerce").dropna().to_numpy()
    if len(distancias) < 2:
        raise ValueError("Se requieren distancias para construir la referencia")
    bordes = np.unique(np.quantile(distancias, np.linspace(0, 1, 9)[1:-1]))
    hist, _ = np.histogram(distancias, bins=np.r_[-np.inf, bordes, np.inf])
    zonas = datos["zona_origen"].fillna("__AUSENTE__").astype(str)
    etiquetas = sorted(zonas.unique().tolist())
    etiquetas.append("__OTRAS__")
    proporciones = [float((zonas == z).mean()) for z in etiquetas[:-1]] + [0.0]
    return {
        "ventana": ventana,
        "umbral": umbral,
        "numericas": {"distancia_km": {
            "bordes": bordes.tolist(),
            "proporciones": (hist / hist.sum()).tolist(),
        }},
        "categoricas": {"zona_origen": {
            "etiquetas": etiquetas,
            "proporciones": proporciones,
        }},
    }


def psi_distribucion(referencia, actual):
    esperado = np.clip(np.asarray(referencia, dtype=float), 1e-6, None)
    observado = np.clip(np.asarray(actual, dtype=float), 1e-6, None)
    if esperado.shape != observado.shape:
        raise ValueError("Longitudes incompatibles")
    return float(np.sum((observado - esperado) * np.log(observado / esperado)))


def calcular_psis(referencia, datos):
    if datos.empty:
        return {"distancia_km": None, "zona_origen": None}
    config_dist = referencia["numericas"]["distancia_km"]
    dist = pd.to_numeric(datos["distancia_km"], errors="coerce").dropna().to_numpy()
    if len(dist):
        bordes = np.asarray(config_dist["bordes"], dtype=float)
        conteos, _ = np.histogram(dist, bins=np.r_[-np.inf, bordes, np.inf])
        psi_dist = psi_distribucion(config_dist["proporciones"], conteos / conteos.sum())
    else:
        psi_dist = None
    config_zona = referencia["categoricas"]["zona_origen"]
    zonas = datos["zona_origen"].fillna("__AUSENTE__").astype(str)
    etiquetas = config_zona["etiquetas"]
    conocidas = set(etiquetas[:-1])
    actuales = zonas.where(zonas.isin(conocidas), "__OTRAS__")
    proporciones = [float((actuales == z).mean()) for z in etiquetas]
    psi_zona = psi_distribucion(config_zona["proporciones"], proporciones)
    return {"distancia_km": psi_dist, "zona_origen": psi_zona}


class MonitorDeDeriva:
    def __init__(self, referencia=None):
        self.referencia = referencia
        self.ventana = int(referencia["ventana"]) if referencia else 300
        self.recientes = deque(maxlen=self.ventana)

    @classmethod
    def desde_archivo(cls, ruta):
        ruta = Path(ruta)
        if not ruta.exists():
            return cls()
        return cls(json.loads(ruta.read_text(encoding="utf-8")))

    def registrar(self, viaje):
        self.recientes.append({
            "distancia_km": viaje.get("distancia_km"),
            "zona_origen": viaje.get("zona_origen"),
        })

    def estado(self):
        cantidad = len(self.recientes)
        if self.referencia is None:
            return {"estado": "sin_referencia", "muestras": cantidad, "alerta": False}
        if cantidad < self.ventana:
            return {
                "estado": "acumulando", "muestras": cantidad,
                "ventana": self.ventana, "umbral": self.referencia["umbral"], "alerta": False,
            }
        psis = calcular_psis(self.referencia, pd.DataFrame(self.recientes))
        alerta = any(x is not None and x > self.referencia["umbral"] for x in psis.values())
        return {
            "estado": "alerta" if alerta else "estable",
            "muestras": cantidad, "ventana": self.ventana,
            "umbral": self.referencia["umbral"],
            "psi": {k: round(v, 4) if v is not None else None for k, v in psis.items()},
            "alerta": alerta,
        }

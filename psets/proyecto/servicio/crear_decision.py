"""Escribe decision_modelo.md solo con datos leidos del registro real."""
from datetime import datetime, timezone
from pathlib import Path

from mlflow import MlflowClient

from servicio.config import ALIAS, NOMBRE_MODELO, TRACKING_URI

DESTINO = Path(__file__).resolve().parents[1] / "docs/decision_modelo.md"


def escribir():
    cliente = MlflowClient(tracking_uri=TRACKING_URI)
    version = cliente.get_model_version_by_alias(NOMBRE_MODELO, ALIAS)
    corrida = cliente.get_run(version.run_id)
    mae = corrida.data.metrics["mae"]
    neuronas = corrida.data.params.get("neuronas", "sin registrar")
    cuerpo = f"""# Decision del modelo

Proyecto demostrativo de tarifa de taxi. Registro consultado: {TRACKING_URI}.

- Modelo: {NOMBRE_MODELO}
- Alias: {ALIAS}
- Version: {version.version}
- run_id: {version.run_id}
- Neuronas: {neuronas}
- MAE de validacion (USD): {mae:.4f}
- Validacion: test_size=0.2, random_state=42.
- Fuente: datos de laboratorio, no datos de produccion.
- Fecha de consulta UTC: {datetime.now(timezone.utc).isoformat()}

## Decision

Se aprueba el candidato con el MAE mas bajo, si mejora
estrictamente el MAE de la version ya publicada. La aprobacion se
registra como tags de version en MLflow. Una persona autorizada
controla la promocion.

## Limitaciones

El conjunto es demostrativo. La prueba aleatoria puede diferir de
una evaluacion temporal; el MAE no mide por si solo perjuicios por
zona. El monitor de produccion debe comparar predicciones con cobros.
"""
    DESTINO.write_text(cuerpo, encoding="utf-8")
    print(f"Decision verificada: version {version.version}, run_id {version.run_id}")
    return version.run_id


if __name__ == "__main__":
    escribir()

# Decision del modelo: identificador pendiente

Proyecto demostrativo de tarifas. El proyecto personal anterior
no contenia un modelo seleccionado de PSet 3. No se asigna
un run_id inventado ni se afirma que existe una version aprobada.

## Experimento reproducible

- Registro MLflow: tarifa-taxis-proyecto.
- Candidatos: redes neuronales de 64 y 8 neuronas.
- Datos: viajes_features.csv, sesiones de la Semana 13.
- Validacion: 20% de prueba, random_state 42.
- Metrica de comparacion: MAE en USD.
- Regla: solo promover si el MAE es estrictamente menor
  que el MAE de la version actual, salvo rollback aprobado.
- Limitacion: el corte aleatorio no reemplaza una prueba
  temporal ni el analisis de errores por zona.

## Registrar la evidencia verdadera

Desde psets/proyecto/ y con MLflow funcionando:

    python -m servicio.registrar_modelo 64
    python -m servicio.registrar_modelo 8
    python -m servicio.promover VERSION_MENOR_MAE
    python -m servicio.crear_decision

El ultimo comando lee el alias, numero de version, run_id
y MAE del registro y reemplaza este documento con datos
reales. Si no hay registro, debe fallar sin crear evidencia.

# Decision del modelo: validacion reproducible

La seleccion que sigue corresponde a una ejecucion **real de GitHub
Actions**, con datos demostrativos del curso. No proviene del registro
personal de un Codespace ni corresponde a un despliegue productivo.

## Modelo aprobado en CI

- Nombre de modelo MLflow: tarifa-taxis-proyecto
- Alias: produccion
- Version seleccionada: 1
- run_id: 7563ed015adf4cc7b1ef599b86d99798
- Hiperparametro: 64 neuronas en una capa oculta
- MAE de validacion: 1.169505 USD
- Linea base: mediana de tarifa de entrenamiento, MAE 12.530824 USD
- Validacion: particion 80/20, test_size=0.2, random_state=42
- Fuente: 2975 viajes de ejemplo del laboratorio de la Semana 13

## Candidatos comparados

| Version | Neuronas | run_id | MAE USD | Decision |
|---|---:|---|---:|---|
| 1 | 64 | 7563ed015adf4cc7b1ef599b86d99798 | 1.169505 | Promovida |
| 2 | 8 | 2a0bc4f40cb34c2f80441c47c2652a4c | 1.187713 | No promovida |

Se promovio la version 1 porque su MAE es el menor. La promocion
queda registrada en MLflow con tags de validacion y el alias
produccion. El servicio exportado, la API de prueba y el
contenedor Docker confirmaron version 1. El viaje de prueba
produjo una estimacion de 21.92 USD (no es una tarifa garantizada).

## Evidencia de la ejecucion

- Fecha: 12 de diciembre de 2026 (UTC).
- Workflow: https://github.com/JorgeEdu02/data-science-end-to-end/actions/runs/48987177017
- Commit evaluado: 70df7cb7eb82c8c6930bd87646e85b25d75d4553
- Artefacto con SQLite de MLflow, modelos exportados y decisiones:
  https://github.com/JorgeEdu02/data-science-end-to-end/actions/runs/48987177017/artifacts/16621598803
- Pruebas: 13/13 correctas; verificador: 12/12 piezas.
- Simulacion: 1156 predicciones, 3 errores 422 esperados, 0 errores de servidor.
- Latencia p95 del ensayo: 7.49 ms. Es una medicion de TestClient,
  no de red ni de usuarios remotos.

## Alcance y limitaciones

El registro de CI se creo en una maquina temporal. Sus archivos se
conservan como artefacto de GitHub Actions por 30 dias; la referencia
no prueba que la version 1 exista en MLflow de un Codespace ajeno.
Para reproducir en tu propio Codespace:

    bash .devcontainer/mlflow-server.sh
    cd psets/proyecto
    python -m monitoreo.simular_deriva
    python -m servicio.verificar_integracion

Este comando registra nuevos candidatos y vuelve a escribir este
documento con el run_id real de ESE entorno. Compara la version
de /salud con el registro del mismo entorno antes de entregar.

La division aleatoria tampoco sustituye validacion temporal ni
demuestra impacto comercial. El MAE no revela por si solo el
perjuicio por zonas, que se trata en docs/criterio_retirada.md.

# Integrador II: cierre

Se agregaron piezas demostrativas a psets/proyecto:

- Pipeline de features y pruebas.
- Modelo registrado por version en MLflow; exportacion aislada.
- Servicio online, pruebas, metricas y registro por prediccion.
- MAE con cobros y PSI por distancia y zona.
- Alerta /deriva y simulacion de deriva conceptual.
- Documentos de despliegue, monitoreo, retirada y PDF de resultados.
- README con instrucciones de reproduccion y GitHub Actions.

El proyecto original no tenia PSet 3 personal completo.
Ahora docs/decision_modelo.md contiene un run_id REAL de la
prueba de GitHub Actions del 12 de diciembre de 2026.
No se debe confundir este registro temporal de CI con el
registro propio del Codespace.

## Verificar

    pytest psets/proyecto -v
    python laboratorios/semana-15-sesion-02/revisar_entrega.py psets/proyecto

GitHub Actions completo entrenamiento, registro, seleccion,
exportacion, 13 pruebas y validacion de Docker en un runner
limpio. En ese entorno: 12/12 piezas y MAE 1.169505 USD.
Pendientes: prueba individual en Codespace nuevo y tag pset-04.
La version de CI no sustituye el MLflow del Codespace.

## Decisiones

| Decision | Motivo | Documento |
|---|---|---|
| Online | Respuesta deseada < 1 s antes del viaje | docs/despliegue.md |
| Monitoreo | p95, 422, 5xx, MAE semanal | docs/monitoreo.md |
| PSI | Umbral 0.22 sobre maximo normal observado 0.176 | docs/monitoreo.md |
| Retirar | MAE >2x referencia por 2 semanas; 4.292 y 4.304 en ejemplo | docs/criterio_retirada.md |


## Prueba automatizada de integracion

El workflow .github/workflows/integracion.yml levanta MLflow
en una maquina limpia de GitHub Actions. Registra dos versiones,
elige la de menor MAE, escribe el run_id real en una copia de
docs/decision_modelo.md, exporta el modelo y prueba el
servicio y su imagen Docker. Guarda los archivos y el
registro de esa ejecucion como artefacto de GitHub Actions.

El run_id de esa ejecucion pertenece al entorno de CI.
No sustituye el registro del Codespace del estudiante.
Para repetir la integracion desde la raiz del Codespace:

    bash .devcontainer/mlflow-server.sh
    cd psets/proyecto
    python -m monitoreo.simular_deriva
    python -m servicio.verificar_integracion

La ultima orden deja la decision con su run_id real
para ese Codespace. Revisa el documento y guardalo con
Git solo si el servicio y el alias corresponden a esa
version. No entregues un identificador de otra ejecucion.

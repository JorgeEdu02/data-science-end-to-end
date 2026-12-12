# Semana 15, Sesión 2: solución y evidencia del Integrador II

**Caso:** estimación de tarifas de taxi con datos de laboratorio. Los resultados son una demostración reproducible, no una operación con pasajeros reales ni el PSet 3 personal original.

La hoja de respuestas completa está en el [README principal de la sesión](../README.md). Este archivo reúne la evidencia técnica y la forma de repetir la solución.

## Entregables y comprobaciones

| Comprobación | Resultado observado | Evidencia |
|---|---|---|
| Verificador | 12/12 piezas | revisar_entrega.py y captura del Codespace |
| Pruebas | 13/13 correctas en el Codespace; correctas también en CI | pytest; [workflow de pruebas](https://github.com/JorgeEdu02/data-science-end-to-end/actions/runs/48993571954) |
| Registro MLflow | Dos versiones; alias produccion en versión 1 | [decision_modelo.md](../../../psets/proyecto/docs/decision_modelo.md) |
| MAE modelo seleccionado | 1.169505 USD (64 neuronas); alternativa de 8: 1.187713 USD | [resultado_integracion.json](../../../psets/proyecto/servicio/resultado_integracion.json) |
| Línea base | 12.530824 USD (mediana del entrenamiento) | resultado_integracion.json |
| Docker | Imagen construida, contenedor iniciado y /salud con versión 1 | Capturas de ejecución del Codespace |
| API | /predecir, /salud, /metricas y /deriva respondieron | Capturas del Codespace |
| Integración automatizada | Entrenamiento, exportación, pytest y Docker correctos | [workflow de integración](https://github.com/JorgeEdu02/data-science-end-to-end/actions/runs/48993572041) |
| Tag | pset-04 publicado en e8ba072 | [tag pset-04](https://github.com/JorgeEdu02/data-science-end-to-end/tree/pset-04) |

## Modelo del Codespace

- Nombre: **tarifa-taxis-proyecto**.
- Alias MLflow: **produccion**.
- Versión aprobada: **1**.
- run_id del Codespace: **cacb54219736490296c60e639c00e21a**.
- Arquitectura elegida: red con **64 neuronas**.
- MAE de validación: **1.169505 USD**.
- MAE de la alternativa con 8 neuronas: **1.187713 USD**.
- MAE de la línea base: **12.530824 USD**.

El script de integración comprobó el run_id, el alias, la versión exportada y las respuestas de la API. La exportación produjo modelo.joblib y modelo_version.txt; el contenedor confirmó modelo_cargado=true y version_modelo="1".

En una prueba manual del servicio se obtuvo **tarifa_estimada = 70.07 USD** para una petición de ejemplo de Midtown a JFK Airport con distancia 26.4 km. **Este valor no es la misma predicción** que la tarifa_ejemplo=21.92 USD guardada por el script de integración, ya que las entradas son distintas. Ambos ejemplos corresponden a la versión 1.

## Monitoreo y simulación

| Variable | Resultado |
|---|---|
| Ventana PSI | 300 viajes |
| Ventanas normales usadas para evaluar | 200 |
| PSI máximo normal | 0.1007 |
| PSI p99 normal | 0.0894 |
| Umbral de alerta propuesto | 0.22 |
| PSI en escenario de aeropuerto: distancia / zona | 0.3639 / 0.6646 |
| PSI en escenario de tarifa +20 %: distancia / zona | 0.0577 / 0.0699 |
| MAE con tarifa +20 % | 4.07 USD |

[Datos completos de la simulación](../../../psets/proyecto/monitoreo/resultado_deriva.json).

La ruta /deriva devolvió **acumulando**, con 1 de 300 muestras, después de una predicción manual. Esto es correcto: no debe declarar deriva antes de completar la ventana.

## Decisiones con fundamento

| Decisión | Regla y motivo | Documento |
|---|---|---|
| Despliegue | Online, porque el pasajero necesita respuesta antes del viaje; objetivo < 1 segundo | [Despliegue](../../../psets/proyecto/docs/despliegue.md) |
| Métricas | Latencia p50/p95, 422, 5xx, MAE semanal y PSI; referencia p95 > 100 ms | [Monitoreo](../../../psets/proyecto/docs/monitoreo.md) |
| Deriva | PSI > 0.22 en 300 solicitudes; valor superior al máximo normal observado 0.1007 | [Monitoreo](../../../psets/proyecto/docs/monitoreo.md) |
| Retirada | MAE > 2 veces la referencia durante 2 semanas maduras; simulación 4.292 y 4.304 USD | [Criterio de retirada](../../../psets/proyecto/docs/criterio_retirada.md) |

Si se retira el modelo, la aplicación deja de prometer una tarifa estimada y comunica que el valor está por confirmar mediante el proceso normal de cobro.

## Reproducir desde el Codespace

Desde la raíz del repositorio, verificar MLflow y entrar al proyecto:

    curl -fsS http://127.0.0.1:5050/health
    cd psets/proyecto
    python -m monitoreo.simular_deriva
    python -m servicio.verificar_integracion

Si MLflow no está iniciado, desde la raíz usar:

    bash .devcontainer/mlflow-server.sh

Verificar las pruebas desde la raíz:

    cd /workspaces/data-science-end-to-end
    python laboratorios/semana-15-sesion-02/revisar_entrega.py psets/proyecto
    pytest psets/proyecto -q

Crear la imagen desde la raíz, después de exportar el modelo:

    docker build -f psets/proyecto/servicio/Dockerfile -t tarifa-proyecto .
    docker run -d --rm --name tarifa-proyecto -p 8000:8000 tarifa-proyecto
    curl -fsS http://127.0.0.1:8000/salud
    curl -fsS http://127.0.0.1:8000/metricas
    curl -fsS http://127.0.0.1:8000/deriva

Para una petición de ejemplo, consultar [Cómo correr el servicio](../../../psets/proyecto/README.md#cómo-correr-el-servicio).

## Límites de la evidencia

- La ejecución manual fue en el Codespace existente del estudiante. **No se realizó una prueba observada con un compañero en un Codespace nuevo.**
- GitHub Actions sí probó la imagen en un runner limpio, pero no sustituye el requisito literal de prueba en pareja.
- Los run_id del runner de CI y del Codespace son distintos. La evidencia publicada en el proyecto corresponde al **Codespace**.
- Los checks verdes citados corresponden al commit e8ba072. Después de modificar estos README deben verificarse los checks del commit nuevo.
- El tag pset-04 se publicó sobre e8ba072. Si esta documentación debe formar parte de la entrega etiquetada, se debe actualizar el tag después de comprobar el nuevo commit.

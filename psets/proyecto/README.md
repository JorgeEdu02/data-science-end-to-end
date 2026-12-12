# Estimacion de tarifas: proyecto demostrativo

Esta implementacion estima la tarifa de un taxi antes de salir,
para ayudar al pasajero a evaluar el costo. Usa CSV de ejemplo
de clase; NO es un modelo validado ni en produccion. El
proyecto personal de PSet 1-3 no habia sido completado,
asi que el ejemplo no sustituye esos entregables.

**Metrica del modelo:** MAE en USD.
**Metrica del negocio:** proporcion de viajes cuyo cobro
supera en mas del 20% la estimacion.

## Datos

| Fuente del repositorio | Contenido |
|---|---|
| laboratorios/semana-13-sesion-01/starter/ejercicio1/viajes_features.csv | 2975 viajes para entrenar |
| laboratorios/semana-13-sesion-02/starter/ejercicio1/viajes_noviembre.csv | 1156 viajes con cobros |
| laboratorios/semana-14-sesion-02/starter/ejercicio1/tarifas_noviembre.csv | Estimacion y cobro para comunicar |

Los CSV ya vienen en este repositorio. No representan
viajes reales ni deben interpretarse como datos productivos.

## Como correr el pipeline de datos

Para el ejemplo se leen los CSV del laboratorio y se procesan
en modelado/pipeline_proyecto.py. No hay un pipeline PSet 2
personal implementado: no se declaran Kestra, Spark ni dbt
como ejecutados para este caso.

## Como entrenar y evaluar el modelo

Si MLflow no responde, desde la raiz:

    bash .devcontainer/mlflow-server.sh

Luego, desde psets/proyecto/:

    python -m servicio.registrar_modelo 64
    python -m servicio.registrar_modelo 8

Los comandos muestran un run_id real y una version nueva
por ejecucion. Compara los MAE en la UI de MLflow (puerto
5050). Promueve el candidato que de verdad tenga el
menor MAE:

    python -m servicio.promover VERSION_MENOR_MAE
    python -m servicio.crear_decision

El segundo comando registra la decision en
docs/decision_modelo.md usando solo datos de MLflow.

## Modelo final

La ejecución reproducida en el **Codespace del estudiante** seleccionó
la versión 1 de tarifa-taxis-proyecto (64 neuronas, MAE 1.169505 USD).
La alternativa con 8 neuronas obtuvo MAE 1.187713 USD y la línea
base de mediana tuvo MAE 12.530824 USD.

**run_id del Codespace:** cacb54219736490296c60e639c00e21a.
El archivo [docs/decision_modelo.md](docs/decision_modelo.md) contiene
la decisión registrada y el archivo
[servicio/resultado_integracion.json](servicio/resultado_integracion.json)
contiene la comparación y las versiones verificadas.

El contenedor Docker y la API devolvieron la versión 1. Los run_id de
GitHub Actions no son los mismos que los del Codespace: cada entorno
tiene su propio registro MLflow. Volver a ejecutar el entrenamiento
puede crear versiones y run_id nuevos.

## Cómo correr el servicio

Primero, desde psets/proyecto/:

    python -m monitoreo.simular_deriva
    python -m servicio.exportar_modelo

Desde la raiz del repositorio:

    docker build -f psets/proyecto/servicio/Dockerfile -t tarifa-proyecto .
    docker run --rm -p 8000:8000 -v "$(pwd)/psets/proyecto/monitoreo:/app/monitoreo" tarifa-proyecto

Desde otra terminal:

    curl http://localhost:8000/salud
    curl http://localhost:8000/metricas
    curl http://localhost:8000/deriva
    curl -X POST http://localhost:8000/predecir -H "Content-Type: application/json" -d '{"fecha_hora_inicio":"2026-11-05T08:30:00","zona_origen":"Midtown","zona_destino":"JFK Airport","distancia_km":26.4,"pasajeros":2,"metodo_pago":"tarjeta"}'

/predecir devuelve id_prediccion, tarifa_estimada y
version_modelo. El valor exacto depende de la version que
se haya elegido; no se inventa una tarifa en este README.
/deriva acumula 300 predicciones validas para determinar
la alerta. El modelo va embebido en Docker: no requiere
MLflow durante las peticiones.

Para calcular desempeno tras exportar y correr local:

    python -m monitoreo.simular_noviembre
    python -m monitoreo.desempeno --verdad monitoreo/cobros.csv

## Pruebas y entrega

Desde la raiz:

    pytest psets/proyecto -v
    python laboratorios/semana-15-sesion-02/revisar_entrega.py psets/proyecto

GitHub Actions ejecuta las pruebas por push.
El verificador comprueba presencia, no funcionamiento.
El Codespace existente ya verifico el run_id real, el modelo servido,
Docker y los endpoints. GitHub Actions completo las pruebas en un
runner limpio; el tag pset-04 estaba publicado sobre e8ba072.
Sigue pendiente la prueba literal con un companero en un Codespace nuevo.
Si se actualiza la documentacion despues del tag, verificar los
nuevos checks y volver a etiquetar el commit de entrega.

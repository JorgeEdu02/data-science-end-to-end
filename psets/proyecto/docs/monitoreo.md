# Monitoreo de tarifas

La API registra latencia, codigo HTTP e identificador, momento,
entrada, salida y version de cada prediccion. El ID permite
conciliar la tarifa estimada con el cobro final.

| Metrica | Tipo | Origen | Disponible | Alerta |
|---|---|---|---|---|
| Peticiones | Sistema | Middleware | Inmediato | Caida relativa |
| Error 422 | Sistema/entrada | Middleware | Inmediato | >2% |
| Error 5xx | Sistema | Middleware | Inmediato | >1% en 15 min |
| Latencia p50 | Sistema | Middleware | Inmediato | Tendencia |
| Latencia p95 | Sistema | Middleware | Inmediato | >100 ms |
| MAE semanal por version | Modelo | JSONL + cobros por ID | Tras conciliar | >2x MAE prueba |
| Tarifa media predicha | Indirecta | JSONL | Inmediato | Cambio >25% |
| PSI distancia y zona | Datos | Ultimos 300 viajes | Tras 300 | >0.22 |

Los umbrales HTTP son de laboratorio y no estan validados
bajo carga real. El middleware reinicia contadores si reinicia
el proceso. Persistir JSONL en un volumen.

## Deriva

La deriva de datos cambia la distribucion de los viajes; la
deriva conceptual cambia la relacion viaje-tarifa sin que
necesariamente cambien las entradas.

La referencia inicial de monitoreo viene de 2975 viajes
de clase. Sobre 200 ventanas normales simuladas de 300
viajes, el mayor PSI observado fue 0.176. Se propone 0.22
para reducir falsos positivos. En un muestreo alternativo,
multiplicar por 8 el peso de salidas de JFK dio PSI
0.419 (distancia) y 0.778 (zona). Son ejemplos de
simulacion, no de produccion.

| Escenario | PSI distancia | PSI zona | Desempeno |
|---|---:|---:|---|
| Normal de ejemplo | 0.018 | 0.012 | Calcular al tener cobros |
| Salidas aeropuerto x8 | 0.419 | 0.778 | PSI no prueba error |
| Aumento de tarifa 20%, entradas iguales | Similar al normal | Similar al normal | MAE podria subir |

Ejecutar python -m monitoreo.simular_deriva para volver a
calcular con el split de entrenamiento y obtener el MAE real
de cada escenario. El script escribe resultado_deriva.json,
regenera referencia_deriva.json y propone un umbral con
p99 de las ventanas normales mas margen 0.02.

La ruta /deriva entrega estado "acumulando" antes de 300
viajes y despues "estable" o "alerta"; si falta referencia
entrega "sin_referencia". Solo mira zona de origen y distancia.
No detecta aumentos de tarifa sin cambios en las entradas.
Una alerta PSI activa investigacion, nunca retirada directa.

## Reproducir

Desde psets/proyecto/ despues de exportar el modelo:

    python -m monitoreo.simular_deriva
    python -m monitoreo.simular_noviembre
    python -m monitoreo.desempeno --verdad monitoreo/cobros.csv
    pytest modelado/test_pipeline_proyecto.py servicio/test_api.py monitoreo -v

Los cobros son datos de clase, no cobros de clientes.

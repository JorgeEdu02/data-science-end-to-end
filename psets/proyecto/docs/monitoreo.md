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

La referencia calibrada en el Codespace usa datos del conjunto
de entrenamiento del laboratorio. Sobre 200 ventanas normales
simuladas de 300 viajes, el mayor PSI observado fue **0.1007**
y el p99 fue **0.0894**. Se propone 0.22 como umbral
conservador para investigar cambios. Multiplicar por 8 el peso
de salidas del aeropuerto produjo PSI de **0.3639** en distancia
y **0.6646** en zona. Son simulaciones, no datos de produccion.

| Escenario | PSI distancia | PSI zona | MAE (USD) |
|---|---:|---:|---:|
| Normal de ejemplo | 0.0577 | 0.0699 | 1.174 |
| Salidas del aeropuerto x8 | 0.3639 | 0.6646 | 0.947 |
| Aumento de tarifa 20%, entradas iguales | 0.0577 | 0.0699 | 4.070 |

Fuente de estos valores: monitoreo/resultado_deriva.json,
registrado en el Codespace el 12 de diciembre de 2026.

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

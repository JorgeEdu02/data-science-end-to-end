# Criterio de ajuste y retirada

Caso demostrativo: estimacion de tarifas de taxi. Estas reglas
requieren aprobacion antes de usar con pasajeros reales.

## Alternativa

Si se retira el modelo, la app deja de prometer una tarifa estimada.
Muestra "tarifa por confirmar" y usa el taximetro o las tarifas fijas
oficiales. La app pierde la estimacion anticipada, pero evita
dar un precio que el modelo ya no estima de manera fiable.

## Reglas

| Senal | Condicion | Respuesta | Riesgo |
|---|---|---|---|
| MAE semanal por version | >2x MAE de referencia, 1 semana madura | Ajustar e investigar | Cobro superior a lo anunciado |
| MAE semanal por version | >2x MAE de referencia, 2 semanas maduras consecutivas | Retirar y activar alternativa | Perjuicio economico persistente |
| Errores 5xx | >1% en 15 minutos | Retirar temporalmente | Falla operativa |
| PSI de distancia o zona | >0.22 en 300 viajes | Revisar, no retirar solo por PSI | Cambio en los viajes |
| Grupo por zona | >=50 casos en 4 semanas y >25% paga mas de 20% sobre estimacion | Ajustar y auditar por zona | Perjuicio desigual |

Una semana solo es evaluable cuando sus viajes tienen cobros
conciliados. Si faltan etiquetas no se puede afirmar que el
desempeno es bueno.

## Evidencia de noviembre del laboratorio

| Semana | Viajes | MAE USD | Pagaron mas de 20% sobre estimado |
|---|---:|---:|---:|
| 2026-11-02 | 291 | 1.179 | 2.7% |
| 2026-11-09 | 318 | 1.340 | 6.0% |
| 2026-11-16 | 308 | 4.292 | 47.1% |
| 2026-11-23 | 239 | 4.304 | 46.4% |

Frente a la referencia ilustrativa 1.17 USD, la semana del 16
activa AJUSTAR. La del 23 completa dos periodos: RETIRAR.
Es una simulacion sobre datos de clase; no se apago ningun servicio.

Queens: 90 viajes y 32.2% sobre el limite de pago del 120%.
Brooklyn: 129 viajes y 30.2%. Estos grupos requieren revision
de rutas y cobros; el resultado no demuestra causalidad.

## Responsabilidades

- Revisar: el equipo de datos informa a operaciones.
- Ajustar: ciencia de datos investiga, analiza errores por zona
  y presenta una nueva version; operaciones aprueba la prueba.
- Retirar: operaciones autoriza la suspension, informa a
  soporte y a quienes usan la estimacion, y activa la alternativa.
- Reingresar: un modelo nuevo debe pasar pruebas automatizadas,
  mostrar MAE <= 2x referencia durante 2 periodos completos,
  y no causar perjuicios anormales por zona. Registrar alias,
  version, motivo y aprobacion en MLflow.

## Lo que estas reglas no ven

Un fallo grave pero poco frecuente puede diluirse en el MAE
general y no alcanzar el minimo de casos por zona. Los 5xx
y la latencia tampoco revelan errores de precio. Hace falta
un canal de reclamaciones y revision humana.

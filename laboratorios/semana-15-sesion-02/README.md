# Semana 15, Sesión 2: Laboratorio Integrador II, cierre de un proyecto de principio a fin

> **Objetivo:** cerrar el PSet 4 mediante el modelo, el despliegue, el monitoreo y la comunicación del proyecto.

**Caso utilizado:** estimación de tarifas de taxi con datos de demostración del curso. Esta implementación no sustituye el proyecto personal previo de PSet 1 a PSet 3.

**Fecha de verificación:** 12 de diciembre de 2026. Se comprobó el servicio en el Codespace existente del estudiante y, por separado, en un runner limpio de GitHub Actions.

## Antes de empezar

Comando utilizado desde la raíz del repositorio:

    python laboratorios/semana-15-sesion-02/revisar_entrega.py psets/proyecto

**Salida registrada en el Codespace durante la revisión:**

    OK     Patron de despliegue
    OK     Pruebas del pipeline
    OK     Servicio de prediccion
    OK     Modelo registrado y versionado
    OK     Metricas del servicio
    OK     Simulacion de deriva
    OK     Alerta de deriva en el servicio
    OK     Resultados, tecnico y ejecutivo
    OK     Criterio de retirada
    OK     README: Como correr el servicio
    OK     run_id del modelo elegido
    OK     GitHub Actions

    12 de 12 piezas en su lugar.

También se ejecutó:

    pytest psets/proyecto -q

Resultado observado: **13 passed in 4.83s**. El verificador solo inspecciona archivos: las pruebas, MLflow, Docker y las peticiones HTTP se validaron aparte. No existe una captura anterior que permita reconstruir exactamente la primera ejecución histórica del script.

## Parte 1: lo que falta

En la ejecución documentada no hubo resultados FALTA ni REVISA. La tabla separa las tareas que faltaban durante el cierre de las que todavía requieren validación. Los tiempos son **estimaciones retrospectivas**, no tiempos medidos.

| Pieza | Qué faltaba o qué queda pendiente | Tiempo estimado |
|---|---|---|
| Registro del modelo | **Resuelto.** Ejecutar el experimento en el Codespace, seleccionar la versión y registrar su run_id real. | 15–30 min |
| Servicio y Docker | **Resuelto.** Construir la imagen, levantar el contenedor y probar las cuatro rutas HTTP. | 15–30 min |
| Evidencia de entrega | **Resuelto.** Guardar la decisión, la simulación y la integración; verificar Actions y publicar el tag. | 10–20 min |
| Prueba en pareja | **Pendiente.** Un compañero debe abrir su propio Codespace nuevo sobre el fork y seguir solo el README del proyecto, sin ayuda. | 20–30 min |
| README del laboratorio | **Resuelto en esta revisión.** Completar respuestas y dejar constancia de los límites de la evidencia. | 10–20 min |

## Parte 2: la prueba de la máquina limpia

**¿En qué paso del README se detuvo tu compañero? ¿Qué asumía el README?**

No se ha realizado ni documentado una prueba **con un compañero**. Por tanto, no corresponde inventar un paso en el que se haya detenido. Sí se probaron dos entornos:

- GitHub Actions ejecutó la integración completa en un runner limpio. El workflow arrancó MLflow, entrenó, registró y exportó el modelo, ejecutó las pruebas, construyó Docker y realizó peticiones a la API.
- En el Codespace existente del estudiante se repitió la integración, se construyó la imagen y se probaron las rutas HTTP.

Un Codespace nuevo debe poder ejecutar los comandos indicados en [README del proyecto](../../psets/proyecto/README.md). Una dependencia importante es que **modelo.joblib** y **modelo_version.txt** se generan con la exportación del modelo; no se deben dar por disponibles antes de ejecutar MLflow y exportar. Tampoco se debe asumir que MLflow ya está iniciado.

**¿La versión del servicio corresponde al run_id registrado? ¿Cómo se comprobó?**

**Sí, para el proyecto demostrativo ejecutado en el Codespace.** El script de integración registró dos candidatos en MLflow y comprobó el alias de producción, la versión exportada y la versión que responde la API. La evidencia guardada en [decision_modelo.md](../../psets/proyecto/docs/decision_modelo.md) y [resultado_integracion.json](../../psets/proyecto/servicio/resultado_integracion.json) indica:

| Elemento | Resultado |
|---|---|
| Modelo | tarifa-taxis-proyecto |
| Alias | produccion |
| Versión elegida | 1 |
| run_id del Codespace | cacb54219736490296c60e639c00e21a |
| Candidato de 64 neuronas | MAE 1.169505 USD |
| Candidato de 8 neuronas | MAE 1.187713 USD |
| Línea base de mediana | MAE 12.530824 USD |
| Respuesta de /salud en Docker | modelo_cargado=true, version_modelo="1" |

La ruta /salud no devuelve el run_id: la correspondencia se verifica de forma indirecta con el alias de MLflow, la exportación y el archivo de versión. Este es un experimento demostrativo; no se verificó que proceda de un PSet 3 personal anterior.

**¿El último commit tiene el check verde? Enlaces:**

El último commit de código y evidencia comprobado antes de completar este README fue **e8ba072** ("Registrar evidencia"). Sus workflows terminaron correctamente:

- [Pruebas del commit e8ba072](https://github.com/JorgeEdu02/data-science-end-to-end/actions/runs/48993571954).
- [Integración con MLflow y Docker del commit e8ba072](https://github.com/JorgeEdu02/data-science-end-to-end/actions/runs/48993572041).

Después de modificar este README se deben volver a revisar los checks de la nueva revisión en [GitHub Actions](https://github.com/JorgeEdu02/data-science-end-to-end/actions). Los checks del commit anterior no prueban automáticamente el siguiente.

## Parte 3: cada decisión con su razón

| Decisión | La razón, con su número | Dónde está escrita |
|---|---|---|
| Batch u online | **Online:** el pasajero requiere la estimación antes del viaje. Objetivo de respuesta: **menos de 1 segundo** (requisito propuesto, no una medida bajo carga). Batch se usa solo para análisis posterior. | [docs/despliegue.md](../../psets/proyecto/docs/despliegue.md) |
| Métricas del servicio | Se miden peticiones, errores 422/5xx, p50/p95, MAE semanal y PSI. Umbrales propuestos: **p95 > 100 ms**, **5xx > 1 % durante 15 min**, **MAE semanal > 2 veces 1.169505 USD**. En una petición de prueba local se observó **p95 = 22.65 ms**, dato insuficiente para evaluar carga. | [docs/monitoreo.md](../../psets/proyecto/docs/monitoreo.md) |
| Umbral de deriva | **PSI > 0.22** en cualquiera de dos variables tras **300** predicciones. En el ensayo del Codespace, el máximo de **200 ventanas normales fue 0.1007** y el p99 **0.0894**; un muestreo con más salidas del aeropuerto produjo PSI **0.3639** en distancia y **0.6646** en zona. | [resultado_deriva.json](../../psets/proyecto/monitoreo/resultado_deriva.json) y [docs/monitoreo.md](../../psets/proyecto/docs/monitoreo.md) |
| Criterio de retirada | **Ajustar** tras una semana madura con MAE > 2 veces la referencia; **retirar** tras dos semanas maduras consecutivas. En la simulación las semanas del 16 y 23 de noviembre tuvieron MAE **4.292 y 4.304 USD**. Riesgo: anunciar precios muy inferiores al cobro real. | [docs/criterio_retirada.md](../../psets/proyecto/docs/criterio_retirada.md) |

La deriva conceptual puede pasar inadvertida para el PSI: en la simulación de subida de tarifa del 20 %, el PSI se mantuvo en **0.0577/0.0699** y el MAE pasó a **4.07 USD**. Por eso el PSI no sustituye el monitoreo de cobros.

## Checklist final

- [x] revisar_entrega.py verifica las 12 piezas.
- [ ] Un compañero corrió el servicio desde un Codespace nuevo siguiendo únicamente el README. **No hay evidencia de esta prueba en pareja.**
- [x] Para el **proyecto demostrativo**, la versión 1 servida por Docker corresponde al alias y al run_id de MLflow del Codespace. **No se atribuye a un PSet 3 personal anterior.**
- [x] El commit e8ba072 recibió checks correctos en los dos workflows citados. **Verificar nuevamente el commit de esta actualización.**
- [x] Las cuatro decisiones de la Parte 3 tienen su justificación documentada.
- [x] Se creó y publicó el tag pset-04 sobre e8ba072. **Si se exige incluir este README corregido en el tag, moverlo después de validar el nuevo commit.**

## Antes de la próxima sesión

**Sin lectura nueva.** En la Semana 16, Sesión 1 se presenta el proyecto como audiencia ejecutiva, en cinco minutos.

**La única oración que quiero que la audiencia recuerde:**

Una tarifa estimada solo es útil si podemos medir su error y retirar el modelo cuando sus predicciones dejan de ser confiables para los pasajeros.

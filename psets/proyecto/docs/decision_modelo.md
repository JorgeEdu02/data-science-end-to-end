# Decision del modelo

Proyecto demostrativo de tarifa de taxi. Registro consultado: http://127.0.0.1:5050.

- Modelo: tarifa-taxis-proyecto
- Alias: produccion
- Version: 1
- run_id: cacb54219736490296c60e639c00e21a
- Neuronas: 64
- MAE de validacion (USD): 1.1695
- Validacion: test_size=0.2, random_state=42.
- Fuente: datos de laboratorio, no datos de produccion.
- Fecha de consulta UTC: 2026-12-12T15:39:14.828546+00:00

## Decision

Se aprueba el candidato con el MAE mas bajo, si mejora
estrictamente el MAE de la version ya publicada. La aprobacion se
registra como tags de version en MLflow. Una persona autorizada
controla la promocion.

## Limitaciones

El conjunto es demostrativo. La prueba aleatoria puede diferir de
una evaluacion temporal; el MAE no mide por si solo perjuicios por
zona. El monitor de produccion debe comparar predicciones con cobros.

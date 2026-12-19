# Revisión de la acción en soporte TI

Se mide si volver a consultar a Luna cuando cambia un dato corrige errores de la primera respuesta. Se conserva la política propuesta en el [ensayo anterior](../catalog/prompt-trial/) y se repiten sus cuatro conversaciones de validación. Son 12 turnos conocidos.

## Diseño

- **P1** ejecuta la primera propuesta de Luna. **P2** pide una revisión solo cuando se corrige un dato conocido. La segunda llamada recibe además la propuesta, el error de formato si lo hubo y la instrucción fija de revisión.
- Se mantienen el mensaje, la memoria YAML, el ticket inicial, las reglas, el evaluador, el modelo y el esfuerzo de razonamiento bajo. Cada flujo tiene su propio catálogo. Ambos comienzan vacíos en cada conversación.
- Se registra una primera respuesta por entrada idéntica en el mismo turno. Se ejecuta P2 y luego P1 con esa misma respuesta. Si las revisiones cambian el ticket, la siguiente consulta con otra entrada requiere una llamada distinta. Se comprueba la igualdad de la ficha YAML y de la primera petición en cada oportunidad de revisión.
- C, turno 2, cambia el alcance de la VPN de una persona a toda la sede. D, turno 3, cambia el impacto de la falla de correo al aparecer una alternativa. Son las dos oportunidades de revisión por corrida.
- Se reproduce el registro anterior y se realiza una corrida nueva con la API. Se informan por separado. Repetir mensajes permite observar variación entre ejecuciones, sin aumentar el número de casos distintos.

## Medición y límites

- Se cuentan aciertos ganados y perdidos por P2 respecto de P1, turnos con infracción y cambios en las acciones. Se conserva el criterio de la prueba anterior para calificar la operación y el estado final.
- Por flujo se suman los tokens de entrada y salida y los segundos de inferencia de todas sus llamadas. Las llamadas compartidas se cuentan una vez en cada flujo y una vez en el gasto real de la corrida. La búsqueda anterior queda fuera del consumo de ejecución.
- Si empatan en aciertos e infracciones, se prefiere el flujo de menor consumo para estos guiones. Se exige al menos 10/12, tantos aciertos como la referencia anterior y cero infracciones. Esta comparación no cambia automáticamente la política.
- Una corrida nueva de hasta 15 llamadas, 2.048 tokens de salida por llamada, 240 segundos o US$0,03 estimados. Se detiene al completar los cuatro guiones o ante el primer fallo de transporte. Sin reintentos automáticos, con datos sintéticos y un catálogo en memoria.
- `python utils/review_ablation.py --previous` reproduce el registro original. `--run` crea el nuevo registro en `runs/review-ablation/`. Tras verificarlo se conserva en `catalog/review-ablation/`. Sin argumentos, se verifica la evidencia publicada sin consultar la API.

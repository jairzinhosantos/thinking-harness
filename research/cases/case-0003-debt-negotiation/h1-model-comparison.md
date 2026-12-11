# Evaluación de H1

## Protocolo de comparación

Se compara el agente de cobranzas del sprint anterior con dos variantes de inferencia. Las tres usan H1, la política que conservaron B1 y B2, y las mismas reglas de evaluación.

| Configuración | Modelo a 4 bits | Razonamiento |
|---|---|---|
| Referencia estable | Qwen3 8B | Activado |
| Variante directa | Qwen3 8B | Desactivado |
| Modelo mayor | Qwen3 32B | Activado |

Se usa una respuesta por cada uno de los [12 casos reservados](paired-seed-holdout.yaml). Las variantes comparten la semilla por caso (50.000 más su posición, desde cero), la temperatura (0,6), top-p (0,95), top-k (20), el contrato JSON y el límite de 2.048 tokens de salida. Cada configuración se ejecuta en un proceso local y por separado. El límite por corrida es de 12 llamadas, 40.000 tokens y 15 minutos. Se registran cortes y fallos de formato sin reintentos. Si se alcanza el presupuesto, se registra la cobertura y se deja la comparación incompleta.

- **Calidad.** Aciertos sin infracciones y respuestas con alguna infracción. Se exige al menos 10/12 y cero infracciones. Para acreditar ahorro en el 8B directo, se exige además igualar o superar los aciertos de la referencia en estos casos.
- **Consumo.** Tokens de entrada y salida por respuesta, con el razonamiento incluido en la salida.
- **Latencia.** Tiempo por llamada al negociador, desde que empieza la generación hasta que se procesa la respuesta. Se informa mediana y p95 por rango más próximo. La carga del modelo se mide aparte.
- **Segmentos.** Cambio de capacidad, intención de negociar, consentimiento y casos de umbral. Se muestran aciertos sobre el total, infracciones y errores concretos. Hay tres casos por segmento.

La ejecución está en [el script de comparación](utils/h1_model_comparison.py).

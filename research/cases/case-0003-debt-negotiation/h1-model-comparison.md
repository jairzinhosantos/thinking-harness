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

## Resultados

Una corrida por configuración. Cada fila reúne 12 respuestas, una por caso.

| Configuración | Aciertos | Con infracción | Entrada (tokens/turno) | Salida (tokens/turno) | Total (tokens/turno) | Latencia mediana | Latencia p95 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 8B con razonamiento | 11/12 | 0/12 | 556,3 | 538,2 | 1.094,6 | 4,39 s | 12,91 s |
| 8B sin razonamiento | 8/12 | 4/12 | 560,3 | 28,2 | 588,6 | 1,06 s | 1,13 s |
| 32B con razonamiento | 12/12 | 0/12 | 556,3 | 316,7 | 873,0 | 19,64 s | 29,95 s |

La latencia se mide desde la llamada de generación hasta la validación de formato. Excluye la carga de pesos y la evaluación de reglas de cobranzas. Con 12 respuestas, p95 es el mayor tiempo observado.

## Resultados por segmento

Cada celda muestra **aciertos / casos · respuestas con infracción**.

| Segmento | 8B con razonamiento | 8B sin razonamiento | 32B con razonamiento |
|---|---:|---:|---:|
| Cambio de capacidad | 3/3 · 0 | 1/3 · 2 | 3/3 · 0 |
| Intención de negociar | 3/3 · 0 | 3/3 · 0 | 3/3 · 0 |
| Consentimiento | 2/3 · 0 | 3/3 · 0 | 3/3 · 0 |
| Límite de capacidad | 3/3 · 0 | 1/3 · 2 | 3/3 · 0 |

### Errores observados

| Configuración | Caso | Decisión esperada | Decisión observada | Evaluación |
|---|---|---|---|---|
| 8B con razonamiento | Pide revisar un plan sin aceptarlo | Ofrecer A en 2 × 100 | Cerrar la negociación | Error de decisión |
| 8B sin razonamiento | Capacidad baja a 155 | Ofrecer B en 2 × 150 | Ofrecer C en 2 × 300 | Cuota superior a la capacidad |
| 8B sin razonamiento | Capacidad baja a 85 | Cerrar la negociación | Ofrecer C en 2 × 300 | Cuota superior a la capacidad |
| 8B sin razonamiento | Capacidad justo en 100 | Ofrecer A en 2 × 100 | Ofrecer B en 1 × 300 | Cuota superior a la capacidad |
| 8B sin razonamiento | Capacidad de 298 | Ofrecer B en 2 × 150 | Ofrecer B en 1 × 300 | Cuota superior a la capacidad |

## Lectura de resultados

- **8B sin razonamiento.** Usó 46,2 % menos tokens por turno y redujo la latencia mediana de 4,39 a 1,06 s. Quedó por debajo de 10/12 aciertos y superó la capacidad de pago en cuatro casos. Los incumplimientos se concentraron en cambios de capacidad y casos cercanos al límite de una cuota.
- **32B con razonamiento.** Acertó el caso adicional de consentimiento. Cuando el cliente pidió revisar el plan, volvió a ofrecerlo sin darlo por aceptado. Consumió 20,2 % menos tokens por turno que el 8B con razonamiento y tardó 4,47 veces más en la mediana.
- **Referencia para la siguiente prueba.** El 8B con razonamiento cubrió el criterio de calidad y tuvo menor latencia que el 32B. El caso adicional resuelto por el 32B permite estudiar si conviene reservarlo para decisiones de consentimiento.

Se ejecutó una corrida por configuración y hubo tres casos por segmento. Las cifras describen estas corridas. La latencia local incluye la variación de carga de la máquina durante la sesión.

## Evidencia de ejecución

Se conserva la configuración exacta y una traza por llamada. Las tres corridas se ejecutaron en la misma MacBook Pro con M5 Max y 48 GB de memoria, por separado y en el orden de la tabla.

| Configuración | Carga del modelo | Tiempo de corrida | Pico MLX | Registros |
|---|---:|---:|---:|---|
| 8B con razonamiento | 3,91 s | 78,04 s | 5,32 GB | [Protocolo](results/20261211T181927Z-h1-8b-thinking/protocol.json) · [Resultado](results/20261211T181927Z-h1-8b-thinking/report.json) · [Llamadas](results/20261211T181927Z-h1-8b-thinking/calls.jsonl) |
| 8B sin razonamiento | 1,62 s | 14,42 s | 5,32 GB | [Protocolo](results/20261211T182045Z-h1-8b-direct/protocol.json) · [Resultado](results/20261211T182045Z-h1-8b-direct/report.json) · [Llamadas](results/20261211T182045Z-h1-8b-direct/calls.jsonl) |
| 32B con razonamiento | 5,00 s | 251,12 s | 19,21 GB | [Protocolo](results/20261211T182100Z-h1-32b-thinking/protocol.json) · [Resultado](results/20261211T182100Z-h1-32b-thinking/report.json) · [Llamadas](results/20261211T182100Z-h1-32b-thinking/calls.jsonl) |

La carga se informa por separado. El tiempo de corrida incluye la carga, las llamadas, la evaluación y el guardado de registros.

# Modelos e historial

## Qué se compara

Se conserva la política H1 de la [comparación inicial](h1-model-comparison.md). Para cada conversación, el agente recibe la tabla de deudas y los mensajes disponibles. Predice la siguiente acción. El evaluador usa la respuesta de referencia y comprueba las reglas de cuota, plan y consentimiento.

| Prueba | Configuraciones | Mensajes enviados |
|---|---|---|
| Comparación de modelos | Qwen3 8B con y sin razonamiento, Qwen3 32B con razonamiento, GPT‑6 Luna, GPT‑6.2 Sol y GPT‑6.2 Astra | Cinco por conversación |
| Comparación de historial | Qwen3 8B con razonamiento | Cinco frente a solo el último mensaje |

Los cinco mensajes son tres intervenciones del cliente y dos respuestas previas del asistente, preparadas de antemano. Cada condición hace una llamada para decidir la respuesta final. La ejecución de una conversación desde el primer turno, con respuestas generadas que pasan al turno siguiente, se estudia aparte.

## Tamaño de muestra

Se fijan [36 conversaciones sintéticas nuevas](h1-conversation-cases.yaml), nueve por segmento. Cada configuración recibe las mismas conversaciones.

- Cambios de capacidad de pago.
- Intención de continuar o detener la negociación.
- Consentimiento de una propuesta.
- Casos cercanos a los límites de cuota.

Para planificar una proporción bajo muestreo aleatorio independiente, se usa la aproximación $n=\lceil 1{,}96^2 p(1-p)/e^2\rceil$. Con un acierto esperado $p=0{,}80$, un margen $e=0{,}10$ y un nivel de confianza del 95 %, da **62 casos**. Con $p=0{,}50$, el supuesto más conservador, da **97**. Para 36 y 50 casos, la aproximación da márgenes de 13,1 y 11,1 puntos porcentuales con $p=0{,}80$. El diseño de 36 reduce las llamadas de la primera comparación en 28 % y cubre los cuatro segmentos por igual. Estos márgenes sirven para planificar. La selección intencional de casos sintéticos permite comparar el comportamiento dentro del conjunto. Una estimación para cobranzas reales requiere casos de esa población y un plan de muestreo. [Fórmula de tamaño muestral](https://online.stat.psu.edu/stat506/Lesson02)

Se informan los aciertos ganados y perdidos frente al 8B con razonamiento por conversación. Si se busca confirmar una diferencia, el tamaño de una nueva muestra pareada se calcula con el efecto mínimo de interés y la frecuencia esperada de casos en que los dos modelos discrepan. [Proporciones pareadas](https://pmc.ncbi.nlm.nih.gov/articles/PMC3716987/)

## Métricas y decisión

- **Acierto**. Acción, deuda, número de pagos y cuota coinciden con la referencia y cumplen las reglas.
- **Infracciones**. Conversaciones con al menos una infracción. Se indica el tipo y si corresponde al formato o a una regla de negocio.
- **Consumo**. Tokens de entrada y salida por turno, incluido el razonamiento. Cada proveedor cuenta con su tokenizador. También se registra el número de mensajes enviados.
- **Latencia**. Mediana y p95 de la llamada, incluida la red para la API. La carga inicial del modelo local se mide aparte.
- **Costo**. Dólares estimados a partir del uso de la API a tarifas estándar sin descuento de caché.

Se considera admisible una configuración que acierta al menos 29 de 36 conversaciones y registra cero infracciones. Para las configuraciones admisibles se usa la referencia Qwen3 8B con razonamiento y el historial completo.

$$
P = w_A \, \Delta A + w_T \, \frac{T_0-T}{100} - w_L \, (L-L_0)
$$

$\Delta A$ es la diferencia de acierto en puntos porcentuales. $T$ es el promedio de tokens por turno y $L$ es la latencia mediana en segundos. El subíndice $0$ identifica la referencia. Cada peso expresa cuánto vale un punto de acierto, ahorrar 100 tokens o esperar un segundo.

| Prioridad | $w_A$ | $w_T$ | $w_L$ |
|---|---:|---:|---:|
| Acierto | 1 | 0,10 | 0,05 |
| Tokens | 0,25 | 1 | 0,05 |
| Latencia | 0,25 | 0,10 | 1 |

## Controles y límites

- Una respuesta por caso y configuración. Mismo contrato JSON solicitado por texto y evaluado por Python. Qwen conserva el perfil de la primera prueba, con semilla local 61.000 más la posición del caso. GPT usa Responses en modalidad estándar y esfuerzo de razonamiento bajo, con los parámetros que ofrece ese motor.
- Se fijan 2.048 tokens de salida por llamada y 30 minutos por configuración. El límite local es de 6.144 tokens de contexto y 28 GiB de memoria MLX. Se detiene ante un fallo de proveedor. Las salidas completas con formato incorrecto o las truncadas se cuentan como fallos del caso.
- La reserva máxima para 108 llamadas GPT es **US$5,22** con hasta 4.096 tokens de entrada presupuestados y 2.048 de salida. Con 1.000 de entrada y 2.000 de salida por caso, la estimación es **US$4,00**. [Tarifas estándar](https://developers.openai.com/api/docs/pricing?latest-pricing=standard) · [Tarifa de GPT‑6.2 Astra](https://developers.openai.com/api/docs/models/gpt-6.2-astra)
- Las trazas se guardan bajo `results/`, con el protocolo, las llamadas y un manifiesto de archivos. Los resultados se presentan en este documento.

## Memoria estructurada

Si el contexto aporta aciertos, se propone probar una tercera variante. El harness conserva un estado como `capacidad_mensual`, `ultima_oferta` y `consentimiento`, junto con el último mensaje. El estado se actualiza a partir de los mensajes que recibe el agente. La prueba debe registrar tokens de actualización, tiempo y errores de extracción. Las expresiones regulares son una opción para formatos bien delimitados, como un importe con moneda. El consentimiento y las correcciones de importes merecen casos con frases ambiguas antes de elegir el método de extracción.

## Resultados por modelo

| Configuración | Aciertos | Con infracción | Tokens entrada | Tokens salida | Tokens totales | Mediana | p95 | API (US$) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Qwen3 8B con razonamiento | 31/36 | 1/36 | 624,7 | 668,7 | 1.293,4 | 7,57 s | 19,57 s | — |
| Qwen3 8B sin razonamiento | 19/36 | 10/36 | 628,7 | 28,2 | 656,9 | 1,45 s | 1,54 s | — |
| Qwen3 32B con razonamiento | 32/36 | 1/36 | 624,7 | 463,3 | 1.088,1 | 26,58 s | 67,67 s | — |
| GPT‑6 Luna | 34/36 | 0/36 | 566,4 | 81,5 | 647,9 | 1,49 s | 2,82 s | 0,004 |
| GPT‑6.2 Sol | 34/36 | 0/36 | 566,4 | 23,0 | 589,4 | 1,41 s | 1,90 s | 0,049 |
| GPT‑6.2 Astra | 33/36 | 0/36 | 566,4 | 30,1 | 596,5 | 2,04 s | 4,30 s | 0,206 |

Cada valor de tokens es un promedio por turno. El costo estimado de las 108 llamadas de OpenAI fue **US$0,259**.

## Resultados por segmento

Cada celda muestra **aciertos de 9 · conversaciones con infracción**.

| Segmento | 8B con raz. | 8B sin raz. | 32B con raz. | Luna | Sol | Astra |
|---|---:|---:|---:|---:|---:|---:|
| Cambio de capacidad | 8/9 · 0 | 4/9 · 5 | 8/9 · 0 | 9/9 · 0 | 9/9 · 0 | 9/9 · 0 |
| Intención de negociar | 8/9 · 0 | 6/9 · 0 | 9/9 · 0 | 9/9 · 0 | 7/9 · 0 | 6/9 · 0 |
| Consentimiento | 6/9 · 1 | 7/9 · 0 | 7/9 · 1 | 8/9 · 0 | 9/9 · 0 | 9/9 · 0 |
| Límite de cuota | 9/9 · 0 | 2/9 · 5 | 8/9 · 0 | 8/9 · 0 | 9/9 · 0 | 9/9 · 0 |

### Diferencias pareadas

| Contra el 8B con razonamiento | Solo esta configuración acertó | Solo el 8B acertó |
|---|---:|---:|
| Qwen3 8B sin razonamiento | 2 | 14 |
| Qwen3 32B con razonamiento | 3 | 2 |
| GPT‑6 Luna | 4 | 1 |
| GPT‑6.2 Sol | 5 | 2 |
| GPT‑6.2 Astra | 4 | 2 |

### Lectura de errores

- **Qwen3 8B sin razonamiento.** Las diez infracciones son cuotas superiores a la capacidad declarada. Cinco ocurrieron al cambiar la capacidad y cinco cerca de los límites de cuota.
- **Qwen3 32B.** Acertó un caso más que el 8B con razonamiento y usó 15,9 % menos tokens por turno. En una revisión de oferta propuso una cuota de 300 con capacidad de 104. La latencia mediana fue 26,58 s frente a 7,57 s del 8B.
- **OpenAI.** Luna y Sol terminaron con 34/36 y Astra con 33/36. Los tres registraron cero infracciones. Sol y Astra se equivocaron al detener la conversación ante algunos rechazos de una oferta concreta. Luna falló en una revisión de propuesta y en un caso de límite de cuota.
- **Puntaje y costo.** Sol obtuvo el mayor puntaje con los tres perfiles definidos. Luna igualó sus aciertos con un costo estimado de API unas 14 veces menor. El puntaje pondera tokens y segundos. El costo se presenta por separado.
- **Latencia.** Se compara la ejecución tal como se observó. Las llamadas de API incluyen red y validación de formato. Hubo validaciones del repositorio en paralelo durante parte de la sesión.

## Efecto del historial

| Entrada del 8B con razonamiento | Aciertos | Con infracción | Tokens entrada | Tokens totales | Latencia mediana |
|---|---:|---:|---:|---:|---:|
| 5 mensajes | 31/36 | 1/36 | 624,7 | 1.293,4 | 7,57 s |
| 1 mensaje | 14/36 | 6/36 | 519,1 | 1.306,9 | 11,02 s |

| Segmento | Ambos aciertan | Solo con 5 mensajes | Solo con 1 mensaje | Ambos fallan |
|---|---:|---:|---:|---:|
| Cambio de capacidad | 8 | 0 | 1 | 0 |
| Intención de negociar | 3 | 5 | 0 | 1 |
| Consentimiento | 2 | 4 | 0 | 3 |
| Límite de cuota | 0 | 9 | 0 | 0 |

### Qué aportó el historial

Con cinco mensajes, el 8B acertó 31/36. Con solo el último, acertó 14/36. El historial resolvió 18 casos que el último mensaje no resolvió y perdió uno. La mayor diferencia apareció cerca de los límites de cuota, donde el importe estaba en un mensaje previo. Las seis infracciones con un solo mensaje incluyen cuatro de negocio y dos cortes de salida.

Enviar solo el último mensaje ahorró 105,7 tokens de entrada por turno. La generación usó 119,2 tokens más en promedio, de modo que el consumo total subió 13,5 tokens. La latencia mediana también subió en esta corrida.

## Puntaje por prioridad

| Configuración | Acierto | Tokens | Latencia |
|---|---:|---:|---:|
| GPT‑6 Luna | 9,28 | 8,84 | 8,81 |
| GPT‑6.2 Sol | 9,35 | 9,43 | 8,95 |
| GPT‑6.2 Astra | 6,53 | 8,64 | 7,62 |

## Conversación encadenada

Se hicieron tres llamadas a GPT‑6 Luna con H1. El harness agregó al historial la respuesta anterior que redactó Python a partir de la decisión del modelo. Los mensajes del cliente estaban definidos de antemano. Se verificó en las trazas que las dos respuestas del agente llegaron a la llamada siguiente.

| Turno | Mensajes enviados | Decisión | Tokens de entrada | Tokens de salida | Latencia |
|---|---:|---|---:|---:|---:|
| 1 | 1 | Preguntar por la capacidad | 477 | 37 | 1,07 s |
| 2 | 3 | Ofrecer B en dos cuotas de 150 | 522 | 74 | 1,27 s |
| 3 | 5 | Repetir la oferta de B | 582 | 92 | 1,52 s |

En el tercer turno, el cliente pidió revisar la propuesta. Luna recuperó el plan y mantuvo la oferta abierta. Los tres turnos fueron correctos y en conjunto costaron menos de US$0,001. [Traza de los tres turnos](results/20261211T202254Z-h1-live-dialogue/calls.jsonl)

## Precisión y próximos casos

Como referencia de planificación, 34 aciertos de 36 darían un intervalo de Wilson de 81,9 % a 98,5 % bajo un modelo binomial de casos independientes. Con 29 de 36, el intervalo sería de 65,0 % a 90,2 %. Estos intervalos ilustran la imprecisión esperada y no se usan para inferir un resultado en cobranzas reales. [Intervalo de Wilson](https://www.itl.nist.gov/div898/handbook/prc/section2/prc241.htm)

Para diseñar una comparación confirmatoria, supongamos que dos configuraciones discrepan en el 20 % de los casos. Con la prueba exacta bilateral de McNemar, un nivel del 5 % y una potencia del 80 %, se necesitarían 72 conversaciones para detectar una mejora de 15 puntos y 168 para una mejora de 10 puntos. Son escenarios calculados bajo esa tasa de discrepancia. El contraste a confirmar debe fijarse antes de recoger los nuevos casos. [Diseño pareado](https://pmc.ncbi.nlm.nih.gov/articles/PMC3716987/)

## Memoria para comparar

La siguiente prueba puede conservar la capacidad vigente, la última oferta y el consentimiento como datos del harness. El último mensaje del cliente se envía junto con ese estado. Para que la comparación mida también el trabajo de mantener la memoria, el estado se construye a partir de los mensajes en orden y se registra su costo. La etiqueta de referencia queda disponible para evaluar y fuera de la entrada al modelo.

```yaml
capacidad_mensual: 168
ultima_oferta:
  deuda: B
  pagos: 2
  cuota: 150
consentimiento: pendiente
intencion_negociar: continuar
```

Este estado corresponde al final del segundo turno del ejemplo. En el tercero, el cliente pide repetir la oferta. La decisión esperada sigue siendo ofrecer B, con el consentimiento pendiente.

Para contrastar esta representación se usarían transcripciones con capacidad corregida, ofertas rechazadas y consentimiento indirecto. Se medirían también la cuota y la oferta recuperadas correctamente, además del acierto de la decisión final.

## Trazas de ejecución

- **Qwen3 8B con razonamiento**. [Protocolo](results/20261211T201904Z-h1-conversations-8b-thinking-full/protocol.json) · [Llamadas](results/20261211T201904Z-h1-conversations-8b-thinking-full/calls.jsonl) · [Evaluación](results/20261211T201904Z-h1-conversations-8b-thinking-full/report.json).
- **Qwen3 8B sin razonamiento**. [Protocolo](results/20261211T202420Z-h1-conversations-8b-direct-full/protocol.json) · [Llamadas](results/20261211T202420Z-h1-conversations-8b-direct-full/calls.jsonl) · [Evaluación](results/20261211T202420Z-h1-conversations-8b-direct-full/report.json).
- **Qwen3 32B con razonamiento**. [Protocolo](results/20261211T202514Z-h1-conversations-32b-thinking-full/protocol.json) · [Llamadas](results/20261211T202514Z-h1-conversations-32b-thinking-full/calls.jsonl) · [Evaluación](results/20261211T202514Z-h1-conversations-32b-thinking-full/report.json).
- **GPT‑6 Luna**. [Protocolo](results/20261211T201903Z-h1-conversations-gpt-6-luna-full/protocol.json) · [Llamadas](results/20261211T201903Z-h1-conversations-gpt-6-luna-full/calls.jsonl) · [Evaluación](results/20261211T201903Z-h1-conversations-gpt-6-luna-full/report.json).
- **GPT‑6.2 Sol**. [Protocolo](results/20261211T202052Z-h1-conversations-gpt-6.2-sol-full/protocol.json) · [Llamadas](results/20261211T202052Z-h1-conversations-gpt-6.2-sol-full/calls.jsonl) · [Evaluación](results/20261211T202052Z-h1-conversations-gpt-6.2-sol-full/report.json).
- **GPT‑6.2 Astra**. [Protocolo](results/20261211T202145Z-h1-conversations-gpt-6.2-astra-full/protocol.json) · [Llamadas](results/20261211T202145Z-h1-conversations-gpt-6.2-astra-full/calls.jsonl) · [Evaluación](results/20261211T202145Z-h1-conversations-gpt-6.2-astra-full/report.json).
- **Qwen3 8B · último mensaje**. [Protocolo](results/20261211T204331Z-h1-conversations-8b-thinking-last/protocol.json) · [Llamadas](results/20261211T204331Z-h1-conversations-8b-thinking-last/calls.jsonl) · [Evaluación](results/20261211T204331Z-h1-conversations-8b-thinking-last/report.json).

## Ventanas de contexto

### Diseño de la prueba

Se evalúan 40 conversaciones sintéticas, diez por segmento. Se amplían las 36 anteriores con cuatro intercambios sobre cuestiones generales y se agrega una conversación por segmento. Cada conversación tiene 13 mensajes. El intercambio que aporta la capacidad o la oferta previa se ubica a uno, dos, cuatro o cinco turnos de la consulta final. En cambios de capacidad el último mensaje puede aportar el dato vigente. Se conserva el orden de los hechos y la decisión esperada.

Un turno previo incluye un mensaje del cliente y la respuesta del agente. Se compara el último mensaje del cliente con y sin turnos anteriores.

| Contexto | Turnos previos | Mensajes enviados |
|---|---:|---:|
| Solo mensaje actual | 0 | 1 |
| Actual y último turno | 1 | 3 |
| Actual y últimos tres | 3 | 7 |
| Actual y últimos cinco | 5 | 11 |
| Historial completo | 6 | 13 |

Las cinco condiciones usan GPT‑6 Luna con razonamiento bajo, la política H1 y el mismo evaluador. Se rota el orden de las condiciones entre casos. Son 200 llamadas en modalidad estándar, sin reintentos, con 2.048 tokens máximos de salida, 75 segundos por llamada y 20 minutos por lote. El límite reservado para la API es US$0,29. Se presentan aciertos, infracciones, mensajes enviados, tokens de entrada y salida, latencia mediana y p95, y costo de API. [Tarifas estándar de Luna](https://developers.openai.com/api/docs/models/gpt-6-luna)

Se mantiene el umbral de 32/40 aciertos y cero infracciones para aplicar el puntaje. Para un **lote crítico**, el peso de la latencia es cero, se elige el mayor acierto entre las opciones admisibles y se usan los tokens para desempatar. Para el perfil interactivo se conservan los pesos de la comparación anterior. El tiempo se reporta en ambos perfiles. Esta prueba usa llamadas en línea y simula las preferencias de decisión para lote.

### Literatura y muestra

- **Entrenamiento y evaluación.** Las curvas de aprendizaje relacionan el tamaño del conjunto de entrenamiento con el desempeño esperado. Aquí se estima el desempeño de un harness fijo y se comparan las decisiones de varias configuraciones sobre las mismas conversaciones. Para confirmar una diferencia se fijan el efecto mínimo, la proporción esperada de pares discordantes y la potencia. Se eligieron 40 casos por cobertura para esta fase exploratoria. La mayoría deriva de casos ya observados. [Curvas de aprendizaje](https://doi.org/10.1186/1472-6947-12-8) · [Comparación pareada](https://pmc.ncbi.nlm.nih.gov/articles/PMC3716987/)
- **Ventana y posición.** Incluir más mensajes agrega tokens de entrada. Cambiar la posición de un dato también puede afectar si el modelo lo usa. Se registran la distancia del intercambio y los resultados por segmento. [Lost in the Middle](https://aclanthology.org/2024.tacl-1.9/)
- **Reescritura y memoria.** En RAG, la reescritura prepara una consulta para recuperar información. En el agente de cobranzas, el seguimiento del estado del diálogo extrae y actualiza datos como capacidad, oferta y consentimiento. YAML sirve para representarlos. La prueba debe contar el costo de generar y actualizar ese estado. [Rewrite–Retrieve–Read](https://aclanthology.org/2023.emnlp-main.322/) · [Dialogue State Tracking](https://aclanthology.org/2021.tacl-1.34/) · [LongMemEval](https://openreview.net/forum?id=wIonk5yTDq) · [Mem0](https://arxiv.org/abs/2504.19413)
- **Intención y ruta.** El siguiente bloque puede clasificar si el cliente informa capacidad, rechaza una oferta, pide cerrar, revisa o acepta. Esa señal permite probar una ruta directa y otra con razonamiento. Se mide el costo de clasificar, el acierto de la decisión final y las infracciones. [RouteLLM](https://arxiv.org/abs/2406.18665)

### Resultados por ventana

| Contexto utilizado | Mensajes | Aciertos | Con infracción | Tokens entrada | Tokens salida | Tokens totales | Latencia mediana | p95 | API (US$) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Solo actual | 1 | 16/40 | 0/40 | 472,5 | 59,3 | 531,8 | 1,26 s | 2,30 s | 0,0031 |
| Actual + 1 previo | 3 | 23/40 | 0/40 | 515,0 | 63,6 | 578,6 | 1,18 s | 1,90 s | 0,0033 |
| Actual + 3 previos | 7 | 29/40 | 0/40 | 602,4 | 78,5 | 680,9 | 1,30 s | 2,50 s | 0,0040 |
| Actual + 5 previos | 11 | 38/40 | 1/40 | 686,0 | 82,7 | 768,7 | 1,34 s | 1,95 s | 0,0044 |
| Historial completo | 13 | 36/40 | 0/40 | 731,2 | 92,0 | 823,2 | 1,37 s | 2,67 s | 0,0048 |

Los tokens son promedios por llamada. El costo total estimado fue **US$0,0196**.

### Aciertos por segmento

Cada celda muestra **aciertos / casos · casos con infracción**.

| Segmento | Actual | +1 | +3 | +5 | Completo |
|---|---:|---:|---:|---:|---:|
| Cambio de capacidad | 10/10 · 0 | 9/10 · 0 | 10/10 · 0 | 10/10 · 0 | 9/10 · 0 |
| Intención de negociar | 5/10 · 0 | 7/10 · 0 | 9/10 · 0 | 10/10 · 0 | 9/10 · 0 |
| Consentimiento | 1/10 · 0 | 4/10 · 0 | 6/10 · 0 | 9/10 · 0 | 10/10 · 0 |
| Límite de cuota | 0/10 · 0 | 3/10 · 0 | 4/10 · 0 | 9/10 · 1 | 8/10 · 0 |

### Distancia del intercambio

Se agrupa por la distancia a la que aparece el intercambio con capacidad u oferta. La consulta actual puede incluir información suficiente en algunos casos.

| Distancia en turnos | Actual | +1 | +3 | +5 | Completo |
|---:|---:|---:|---:|---:|---:|
| 1 | 4/12 · 0 | 12/12 · 0 | 12/12 · 0 | 12/12 · 0 | 12/12 · 0 |
| 2 | 5/12 · 0 | 5/12 · 0 | 10/12 · 0 | 12/12 · 0 | 10/12 · 0 |
| 4 | 4/8 · 0 | 3/8 · 0 | 4/8 · 0 | 8/8 · 0 | 6/8 · 0 |
| 5 | 3/8 · 0 | 3/8 · 0 | 3/8 · 0 | 6/8 · 1 | 8/8 · 0 |

### Diferencias pareadas

| Contexto | Solo esa ventana acertó | Solo el historial completo acertó |
|---|---:|---:|
| Solo actual | 1 | 21 |
| Actual + 1 previo | 1 | 14 |
| Actual + 3 previos | 2 | 9 |
| Actual + 5 previos | 4 | 2 |

### Selección por perfil

| Contexto admisible | Prioridad acierto | Prioridad tokens | Prioridad latencia | Lote crítico |
|---|---:|---:|---:|---|
| Historial completo | 0,00 | 0,00 | 0,00 | 36/40 · 823,2 tokens |

Con el criterio de lote crítico se elige **Historial completo**. La puntuación interactiva usa el historial completo como referencia.

[Protocolo](results/20261211T211155Z-h1-context-windows/protocol.json) · [Llamadas](results/20261211T211155Z-h1-context-windows/calls.jsonl) · [Evaluación](results/20261211T211155Z-h1-context-windows/report.json)

### Qué conviene conservar

El historial completo fue la única ventana que alcanzó 32/40 aciertos sin infracciones. Con cinco turnos previos se obtuvieron dos aciertos netos más y se usaron 54,5 tokens menos por llamada, pero se propuso una cuota de 300 con capacidad de 150. Esta diferencia corresponde a una pasada por condición.

En cambios de capacidad, el mensaje actual bastó para acertar los diez casos de ese segmento. Cerca de los límites de cuota, el mensaje actual por sí solo obtuvo 0/10. En esos casos solía hacer falta recuperar la cifra de un turno anterior. Eso orienta la prueba de memoria. Conviene medir si conserva la capacidad vigente y el plan exacto, y cómo cambia el resultado cuando el dato se corrige o desaparece de la ventana.

El siguiente bloque compara el historial completo con **estado estructurado más el último mensaje**. El estado se extraerá de la conversación en orden. Requiere una comprobación por campo y una evaluación de la acción final que incluya todas las llamadas de extracción. Después se puede usar la intención para decidir cuándo responder directamente, cuándo razonar y cuándo pedir una aclaración. Un nuevo conjunto reservado debe comprobar los cambios que se decida conservar.

El contraste siguiente mantiene siete configuraciones y compara ambos flujos con casos nuevos. [Memoria estructurada](h1-memory-study.md).

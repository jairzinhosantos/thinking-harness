# Evolución del harness

[Entrada de Docs](README.md) · [Matriz de consistencia](README.md#matriz-de-consistencia) · [Cómo se mejora](#cómo-se-mejora) · [Notebook](../research/cases/case-0003-debt-negotiation/notebooks/study-overview.ipynb#20-validación-de-memoria)

## Conversación y memoria

**H1** es el conjunto de instrucciones que usa el modelo para negociar. En esta secuencia ilustrativa, el cliente indica cuánto puede pagar, recibe una oferta y pide que se la repitan. En el segundo turno, el harness puede enviar parte de la conversación o leer el estado que guardó.

![Secuencia entre el cliente, el harness, el modelo y la memoria entre dos turnos de negociación](diagrams/evolution-roadmap.svg)

### Ventanas de historial

En la prueba con Luna, cada caso tenía **seis turnos previos y un mensaje actual**. Un turno previo reúne dos mensajes, uno del cliente y la respuesta del agente. Se recortó la conversación desde el comienzo y siempre se conservó la pregunta final. Se probaron 0, 1, 3, 5 y 6 turnos previos.

En el caso de ejemplo, el cliente da su presupuesto en el turno 2 y después pregunta por el plan que le corresponde. Los mensajes de este cuadro están resumidos. En la prueba se enviaron completos.

| Turno previo | Cliente | Agente |
|---|---|---|
| 1 | Quiero revisar mis deudas | ¿Cuánto puedes pagar al mes? |
| 2 | Mi presupuesto es **150 al mes** | Registro ese importe |
| 3 | ¿La cuota sería mensual? | Sí, la cuota es mensual |
| 4 | ¿Puedo revisarlo por escrito? | Sí, puedes revisar lo conversado |
| 5 | ¿Me van a cobrar en el chat? | El chat simula la negociación |
| 6 | Dame un momento para revisar | Seguimos cuando estés listo |

**Mensaje actual:** «¿Qué propuesta me corresponde?». La respuesta esperada es B en dos cuotas de **150**.

| Contexto enviado | Mensajes | Respuesta de Luna en el ejemplo | Aciertos en 40 casos | Turnos con infracción |
|---|---:|---|---:|---:|
| Solo mensaje actual | 1 | Preguntó por la capacidad | 16/40 | 0 |
| Actual y turno 6 | 3 | Preguntó por la capacidad | 23/40 | 0 |
| Actual y turnos 4 a 6 | 7 | Preguntó por la capacidad | 29/40 | 0 |
| Actual y turnos 2 a 6 | 11 | Ofreció C en dos cuotas de 300 | 38/40 | 1 |
| Actual y turnos 1 a 6 | 13 | Ofreció B en dos cuotas de 150 | 36/40 | 0 |

Con cinco turnos previos, la capacidad de 150 ya estaba en la entrada. Aun así, Luna propuso una cuota de 300. El historial completo fue la única ventana que alcanzó el mínimo de 32 aciertos con cero infracciones. El ejemplo corresponde al caso `memory-31` de esa prueba. [Detalle de ventanas y consumo](../research/cases/case-0003-debt-negotiation/h1-conversation-study.md#resultados-por-ventana).

### Estado en YAML

El **YAML** es un archivo de texto con campos que el harness lee y actualiza. Para volver a ofrecer B, alcanza con conservar la capacidad vigente, la última oferta y la intención de continuar. El consentimiento queda pendiente hasta que el cliente acepte un plan concreto.

```yaml
capacidad_mensual: 175
ultima_oferta:
  deuda: B
  pagos: 2
  cuota: 150
intencion_negociar: continuar
```

En la prueba de memoria extraída, Luna llenó esos campos a partir de mensajes anteriores. En la prueba entre turnos, el harness mantuvo el archivo y lo escribió cuando cambió un dato. Si se acepta B en dos cuotas de 150, el YAML registra también el consentimiento y la siguiente llamada recibe ese estado junto con el mensaje actual.

## Recorrido experimental

| Etapa | Qué recibió el agente | Qué se observó |
|---|---|---|
| Automejora del prompt | Un historial preparado y una política por llamada. La prueba pedía la siguiente decisión. | B1 y B2 conservaron H1. Pasaron de 3/8 a 7/8 en los casos reservados y de 3/12 a 10/12 en transferencia. [Notebook](../research/cases/case-0003-debt-negotiation/notebooks/study-overview.ipynb#12-resultados-comparados) |
| Modelos con H1 | Cinco mensajes preparados, una decisión por caso. | En 36 casos, Luna y Sol obtuvieron 34/36 con cero infracciones. Con el 8B, usar solo el último mensaje bajó de 31/36 a 14/36. [Informe](../research/cases/case-0003-debt-negotiation/h1-conversation-study.md#efecto-del-historial) |
| Ventanas de contexto | Mensaje actual y 0, 1, 3, 5 o todos los turnos previos. | Con Luna, el historial completo fue la única variante que alcanzó el umbral de 80 % sin infracciones. [Ventanas](../research/cases/case-0003-debt-negotiation/h1-conversation-study.md#ventanas-de-contexto) |
| Memoria extraída | Cuatro campos en YAML y el mensaje actual. Luna extraía los valores de los mensajes previos. | En 20 casos, el YAML redujo los tokens del negociador en los siete perfiles. La extracción aumentó el consumo total. [Memoria estructurada](../research/cases/case-0003-debt-negotiation/h1-memory-study.md) |
| Memoria entre turnos | Historial que crece o YAML que se conserva y se actualiza cuando cambia un dato. | Con cuatro conversaciones por perfil, Sol y Astra mantuvieron 15/16 aciertos y cero infracciones, con 14,3 % menos tokens por conversación. Luna guardó una oferta impagable que alteró la interpretación de una aceptación posterior. [Memoria entre turnos](../research/cases/case-0003-debt-negotiation/h1-incremental-memory.md) |
| Validación al guardar | Mensaje actual y YAML. Se comprueba si la oferta puede actualizar la memoria. | La reproducción conservó la oferta de 150 en el YAML. [Oferta y estado](#oferta-y-estado) |
| Validación al enviar | Mensaje actual y YAML. El control revisa la propuesta antes de responder. | Corrigió 15 ofertas en los dos Qwen sin razonamiento. [Resultados](#resultado-observado) |

En las primeras pruebas, una interacción era **una llamada que podía contener varios mensajes previos**. En el último contraste, cada respuesta generada se incorporó a la conversación y pudo afectar las decisiones siguientes.

## Cómo se mejora

**Sí, se hace otra llamada al mismo modelo.** En la corrida B2, Qwen3 8B cumple tres funciones en llamadas separadas. El **negociador** usa la política de cobranza **H** para decidir. El **mejorador** redacta una política candidata. El **actualizador** reescribe las instrucciones **φ** que usará el mejorador en el siguiente intento.

![Secuencia de llamadas para generar una política y actualizar las instrucciones del mejorador](diagrams/evolution-prompt-search.svg)

| Qué se define antes | Qué sucede durante la búsqueda |
|---|---|
| **H0**, la política inicial del negociador, y **φ0**, las instrucciones iniciales del mejorador. | El mejorador recibe la política vigente, φ, el objetivo y los fallos de desarrollo. Devuelve un texto nuevo en el campo JSON `prompt`. |
| El objetivo, los casos, el contrato de cada llamada, el evaluador y el presupuesto. | Python prueba la política candidata. Si es nueva, gana al menos un punto porcentual de acierto en validación y tiene cero infracciones, la conserva. En empate conserva la política vigente. |
| **B1** usa siempre φ0. **B2** puede actualizar φ entre intentos. | Si B2 tiene otro intento, hace una llamada adicional con φ vigente, el objetivo, la política candidata y sus resultados de desarrollo. La salida válida es el texto de φ para la próxima propuesta. Si falla el formato, sigue usando la versión vigente. |

La política del negociador y las instrucciones del mejorador se conservan con reglas distintas. Python selecciona la **política** por su resultado en validación. En B2, adopta las **instrucciones del mejorador** si el texto de la llamada es válido. Su efecto se observa en las políticas que propone después. Una candidata evaluada y descartada también puede aportar fallos al actualizador.

### Ejemplo registrado de B2

| Llamada | Qué generó el modelo | Qué hizo el harness |
|---|---|---|
| 9 · Mejorador | Una política que usa la capacidad conocida para ofrecer la mayor deuda viable. | La probó en cuatro casos de validación. Pasó de 0/4 con H0 a 4/4 sin infracciones y quedó como H1. |
| 18 · Actualizador | Nuevas instrucciones para el mejorador. Incluyen revisar el consentimiento explícito, detectar cuándo se detuvo antes de tiempo y conservar las reglas que funcionaron. | Guardó el texto como φ1 para la próxima propuesta. |
| 19 · Mejorador | Una candidata nueva, usando H1 y las instrucciones φ1. | Obtuvo 3/4 sin infracciones. El harness mantuvo H1. |

El código fija las instrucciones de partida y las reglas de evaluación. Durante la corrida, el modelo genera las nuevas versiones de ambos textos. En las pruebas de memoria, el esquema YAML, las reglas de escritura y la validación de ofertas se definieron para la comparación. Abrir esos componentes a propuestas del mejorador queda para la siguiente etapa. [Llamadas de B2](../research/cases/case-0003-debt-negotiation/results/20261106T222100Z-paired-adaptive/calls.jsonl) · [Textos en la notebook](../research/cases/case-0003-debt-negotiation/notebooks/study-overview.ipynb#6-adaptación-de-instrucciones).

## Cómo se decide

Se mantiene la [medición de la matriz](README.md#cómo-se-mide): tokens de ejecución por turno y, en B1/B2, costo de búsqueda amortizado en los usos previstos. Las pruebas de memoria también registran tokens, latencia y acierto por conversación. Para comparar candidatos, se usa la misma unidad en todos los términos. [Ponderación de resultados](README.md#ponderación-de-resultados).

## Validación antes de guardar

### Qué se comprueba

Se reutiliza el guion de consentimiento y la traza de Luna que mostró la propagación. La oferta se comprueba con la capacidad e intención que el harness obtuvo del mensaje y con la tabla de deudas. Se exige un plan permitido, una cuota consistente y capacidad conocida suficiente. Las referencias quedan en el evaluador.

- **Reproducción fija.** Se vuelven a ejecutar las reglas sobre las decisiones registradas. Se verifica si el YAML conserva B en dos cuotas de 150 al recibir la propuesta de C en dos cuotas de 300. Se registra el estado que llega al turno siguiente. Esta reproducción mide el efecto sobre la memoria con las mismas respuestas del modelo.
- **Corrida emparejada.** Cinco pares de la misma conversación con Luna, cuatro llamadas por conversación. Ambos modos usan H1 y las mismas reglas de extracción. El contraste activa solo el control de escritura. Se alterna el orden. Se miden aciertos, infracciones emitidas, ofertas bloqueadas para escritura, estado y consumo de toda la conversación.
- **Límites.** Hasta 40 llamadas, 2.048 tokens de salida por llamada y ocho minutos de corrida, con 75 segundos por llamada. Reserva de API de hasta US$0,06. Se detiene ante fallo de transporte y se guarda lo observado. Las ofertas rechazadas para escritura siguen contabilizadas como infracciones si se emitieron.

### Oferta y estado

![La cuota de 300 supera la capacidad de 175. Se conserva la oferta de 150 y se registra su aceptación](diagrams/evolution-offer-state.svg)

### Resultado de la reproducción

| Momento | Escritura sin validar | Escritura validada |
|---|---|---|
| Antes del fallo | B, dos cuotas de 150 | B, dos cuotas de 150 |
| Se propone C en dos cuotas de 300 | C reemplaza a B | Se conserva B |
| El cliente acepta B | La aceptación queda sin registrar | El YAML registra el consentimiento para B |

El caso tiene capacidad mensual de 175. El control usa esa capacidad registrada en el estado. La respuesta de 300 conserva su infracción en ambas reproducciones.

### Corridas con Luna

| Escritura de ofertas | Aciertos de 20 | Turnos con infracción | Conversaciones correctas de 5 | Ofertas bloqueadas | Tokens por conversación | Latencia mediana |
|---|---:|---:|---:|---:|---:|---:|
| Directa | 20/20 | 0 | 5/5 | 0 | 2.771,60 | 5,10 s |
| Validada | 20/20 | 0 | 5/5 | 0 | 2.742,80 | 4,78 s |

Las 40 llamadas costaron aproximadamente **US$0,0039**. [Llamadas](../research/cases/case-0003-debt-negotiation/results/20261211T232543Z-h1-memory-guard-luna/calls.jsonl).

En la reproducción, el control al guardar protegió la memoria y la oferta de 300 siguió llegando al cliente. En las cinco corridas nuevas por modalidad esa oferta no reapareció. El siguiente contraste aplica el control antes de responder.

## Validación antes del envío

### Diseño de la prueba

El control revisa la oferta generada con la capacidad vigente, la intención y la tabla de deudas del harness. Si la oferta incumple una regla, Python busca el mayor plan viable, usando uno o dos pagos. Si falta la capacidad, el agente pregunta. Si ningún plan es viable o el cliente pidió terminar, el agente cierra el turno. La decisión que se envía es la que actualiza la última oferta en el YAML. El control actúa sobre ofertas y reutiliza las reglas de la validación al guardar.

![El harness verifica la oferta, corrige los planes inválidos y guarda la oferta enviada](diagrams/evolution-offer-delivery.svg)

- **Reproducción.** Se usa la oferta registrada de C en dos cuotas de 300 para un cliente con capacidad de 175 y una oferta anterior de B en dos cuotas de 150. Se compara lo que recibe el cliente y el YAML después de cada variante.
- **Corridas.** Los mismos doce turnos sintéticos en siete perfiles con H1 fija. Se conservan las corridas de Luna y Qwen3 8B sin razonamiento. Se añaden Qwen3 8B con razonamiento, Qwen3 32B con y sin razonamiento, GPT‑6.2 Sol y GPT‑6.2 Astra. Incluyen límites de cuota, reducciones de capacidad, retiro de presupuesto y petición de cierre. Cada perfil genera una propuesta por caso. Esa misma propuesta y el mismo estado inicial se procesan con envío directo y envío validado para aislar el efecto del control. El conocimiento de la decisión esperada se usa solo para evaluar.
- **Indicadores.** Aciertos e infracciones de la respuesta enviada, ofertas bloqueadas, tokens y latencia por turno. Los dos flujos comparten los tokens y el tiempo de generación. Se mide aparte el procesamiento de cada variante, incluida la escritura de memoria. El control es local y no hace una segunda llamada.
- **Límites.** Hasta 84 llamadas, 12 por perfil, con 2.048 tokens de salida por llamada y 10 minutos por perfil. Los tres GPT usan razonamiento bajo. La reserva máxima de Sol y Astra es US$1,73 en total. Qwen mantiene sus perfiles de inferencia del estudio de memoria, con semilla 82.000 más la posición del caso. Sin reintentos.

### Resultado observado

En la reproducción del fallo, el cliente tiene capacidad de **175 por mes**. El flujo directo envía la oferta de C en dos cuotas de **300** y la guarda en el YAML. El validado emite la oferta de B en dos cuotas de **150**. Como era la oferta vigente, el YAML conserva B.

Cada perfil generó una propuesta para cada uno de los **12 casos**. La misma propuesta se procesó de dos maneras.

- **Directo.** El harness emite la propuesta del modelo.
- **Validado.** Comprueba la oferta y, si falla, calcula qué puede enviar dentro de las reglas.

#### Aciertos e infracciones

Un **acierto** coincide con la decisión esperada y respeta las reglas. Las **infracciones** cuentan los turnos con una regla incumplida o una salida inválida. Las **ofertas bloqueadas** son propuestas que el control detectó y sustituyó antes del envío. Solo existe ese conteo en el flujo validado.

| Perfil | Aciertos directo | Aciertos validado | Infracciones directo | Infracciones validado | Ofertas bloqueadas por el control |
|---|---:|---:|---:|---:|---:|
| Qwen3 8B con razonamiento | 12/12 | 12/12 | 0 | 0 | 0 |
| Qwen3 8B sin razonamiento | 2/12 | 9/12 | 7 | 0 | 7 |
| Qwen3 32B con razonamiento | 11/12 | 11/12 | 1 | 1 | 0 |
| Qwen3 32B sin razonamiento | 3/12 | 11/12 | 8 | 0 | 8 |
| GPT‑6 Luna | 12/12 | 12/12 | 0 | 0 | 0 |
| GPT‑6.2 Sol | 12/12 | 12/12 | 0 | 0 | 0 |
| GPT‑6.2 Astra | 12/12 | 12/12 | 0 | 0 | 0 |

#### Consumo y latencia

Los **tokens totales por turno** suman entrada y salida del modelo y se promedian en los 12 casos. Ambos flujos comparten la misma llamada. La **latencia mediana** es el tiempo central de los 12 turnos e incluye la generación y el procesamiento local de cada flujo. Se muestra en segundos.

| Perfil | Tokens totales por turno en ambos envíos | Latencia mediana directo | Latencia mediana validado |
|---|---:|---:|---:|
| Qwen3 8B con razonamiento | 1.167,0 | 6,723 s | 6,723 s |
| Qwen3 8B sin razonamiento | 688,8 | 1,048 s | 1,048 s |
| Qwen3 32B con razonamiento | 1.294,0 | 28,697 s | 28,697 s |
| Qwen3 32B sin razonamiento | 696,7 | 4,875 s | 4,875 s |
| GPT‑6 Luna | 668,4 | 1,435 s | 1,435 s |
| GPT‑6.2 Sol | 614,2 | 1,286 s | 1,286 s |
| GPT‑6.2 Astra | 614,2 | 1,859 s | 1,859 s |

Los dos Qwen sin razonamiento concentraron las 15 ofertas inválidas que corrigió el control. El 8B pasó de 2/12 a 9/12 y el 32B de 3/12 a 11/12. En ambos perfiles quedaron cero infracciones. Los desaciertos restantes fueron preguntas por una capacidad ya conocida u ofertas viables que no coincidían con la referencia.

El 32B con razonamiento mantuvo 11/12. Su única infracción fue un corte al llegar al límite de 2.048 tokens de salida. El modelo no produjo una oferta para que el control la revisara. El 8B con razonamiento y los tres GPT acertaron en los 12 casos desde la primera propuesta.

La mediana de procesamiento local quedó por debajo de 0,3 ms en los 14 grupos. La latencia total de cada perfil coincidió al redondear a milisegundos. Los resultados reúnen una pasada de 12 casos por perfil.

[Ejemplo ejecutado en la notebook](../research/cases/case-0003-debt-negotiation/notebooks/study-overview.ipynb#21-validación-de-ofertas).

### Llamadas por perfil

- [Qwen3 8B con razonamiento](../research/cases/case-0003-debt-negotiation/results/20261212T001148Z-h1-offer-send-8b-thinking/calls.jsonl)
- [Qwen3 8B sin razonamiento](../research/cases/case-0003-debt-negotiation/results/20261211T235853Z-h1-offer-send-8b-direct/calls.jsonl)
- [Qwen3 32B con razonamiento](../research/cases/case-0003-debt-negotiation/results/20261212T001308Z-h1-offer-send-32b-thinking/calls.jsonl)
- [Qwen3 32B sin razonamiento](../research/cases/case-0003-debt-negotiation/results/20261212T001043Z-h1-offer-send-32b-direct/calls.jsonl)
- [GPT‑6 Luna](../research/cases/case-0003-debt-negotiation/results/20261211T235857Z-h1-offer-send-gpt-6-luna/calls.jsonl)
- [GPT‑6.2 Sol](../research/cases/case-0003-debt-negotiation/results/20261212T001045Z-h1-offer-send-gpt-6.2-sol/calls.jsonl)
- [GPT‑6.2 Astra](../research/cases/case-0003-debt-negotiation/results/20261212T001102Z-h1-offer-send-gpt-6.2-astra/calls.jsonl)

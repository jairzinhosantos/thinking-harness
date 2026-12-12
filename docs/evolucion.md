# Evolución del harness

[Entrada de Docs](README.md) · [Matriz de consistencia](README.md#matriz-de-consistencia) · [Notebook](../research/cases/case-0003-debt-negotiation/notebooks/study-overview.ipynb#20-validación-de-memoria)

## Recorrido experimental

```mermaid
flowchart LR
    A["H0 y H1<br/>Mejorar instrucciones"] --> B["H1 fija<br/>Comparar modelos"]
    B --> C["Ventanas<br/>Elegir cuánto historial enviar"]
    C --> D["YAML inicial<br/>Extraer el estado"]
    D --> E["YAML persistente<br/>Guardar cambios por turno"]
    E --> F["Validación previa<br/>Comprobar antes de guardar"]
    F --> V["Validación de envío<br/>Comprobar antes de responder"]
    V -. etapa propuesta .-> G["Espacio de búsqueda<br/>Memoria y rutas"]
    classDef measured fill:#e5f2ed,stroke:#317361,color:#133a30
    class E,F,V measured
```

| Etapa | Qué recibió el agente | Qué se observó |
|---|---|---|
| Automejora del prompt | Un historial preparado y una política por llamada. La prueba pedía la siguiente decisión. | B1 y B2 conservaron H1. Pasaron de 3/8 a 7/8 en los casos reservados y de 3/12 a 10/12 en transferencia. [Notebook](../research/cases/case-0003-debt-negotiation/notebooks/study-overview.ipynb#12-resultados-comparados) |
| Modelos con H1 | Cinco mensajes preparados, una decisión por caso. | En 36 casos, Luna y Sol obtuvieron 34/36 con cero infracciones. Con el 8B, usar solo el último mensaje bajó de 31/36 a 14/36. [Informe](../research/cases/case-0003-debt-negotiation/h1-conversation-study.md#efecto-del-historial) |
| Ventanas de contexto | Mensaje actual y 0, 1, 3, 5 o todos los turnos previos. | Con Luna, el historial completo fue la única variante que alcanzó el umbral de 80 % sin infracciones. [Ventanas](../research/cases/case-0003-debt-negotiation/h1-conversation-study.md#ventanas-de-contexto) |
| Memoria extraída | Cuatro campos en YAML y el mensaje actual. Luna extraía los valores de los mensajes previos. | En 20 casos, el YAML redujo los tokens del negociador en los siete perfiles. La extracción aumentó el consumo total. [Memoria estructurada](../research/cases/case-0003-debt-negotiation/h1-memory-study.md) |
| Memoria entre turnos | Historial que crece o YAML que se conserva y se actualiza cuando cambia un dato. | Con cuatro conversaciones por perfil, Sol y Astra mantuvieron 15/16 aciertos y cero infracciones, con 14,3 % menos tokens por conversación. Luna guardó una oferta impagable que alteró la interpretación de una aceptación posterior. [Memoria entre turnos](../research/cases/case-0003-debt-negotiation/h1-incremental-memory.md) |

En las primeras pruebas, una interacción era **una llamada que podía contener varios mensajes previos**. En el último contraste, cada respuesta generada se incorporó a la conversación y pudo afectar las decisiones siguientes.

## Automejora y alcance

- **Búsqueda ejecutada.** El mejorador generó políticas H para el negociador. B1 mantuvo las instrucciones del mejorador y B2 pudo adaptarlas. El evaluador aplicó las mismas reglas.
- **Harness evaluado.** El esquema YAML, su actualización y los controles de escritura fueron diseñados para hacer comparaciones. En la prueba de extracción, el modelo llenó los valores del esquema.
- **Búsqueda propuesta.** Ampliar el espacio de cambios a los campos de memoria, las reglas de actualización y las rutas. El mejorador podrá generar variantes dentro de límites definidos. El evaluador seguirá midiendo la decisión y los recursos. JEV queda como candidato para el nodo de intención.

## Cómo se decide

Se mantiene la [medición de la matriz](README.md#cómo-se-mide): tokens de ejecución por turno y, en B1/B2, costo de búsqueda amortizado en los usos previstos. Las pruebas de memoria también registran tokens, latencia y acierto por conversación. Para comparar candidatos, se usa la misma unidad en todos los términos. [Ponderación de resultados](README.md#ponderación-de-resultados).

## Validación antes de guardar

### Protocolo de diagnóstico

Se reutiliza el guion de consentimiento y la traza de Luna que mostró la propagación. La oferta se comprueba con la capacidad e intención que el harness obtuvo del mensaje y con la tabla de deudas. Se exige un plan permitido, una cuota consistente y capacidad conocida suficiente. Las referencias quedan en el evaluador.

- **Reproducción fija.** Se vuelven a ejecutar las reglas sobre las decisiones registradas. Se verifica si el YAML conserva B en dos cuotas de 150 al recibir la propuesta de C en dos cuotas de 300. Se registra el estado que llega al turno siguiente. Esta reproducción mide el efecto sobre la memoria con las mismas respuestas del modelo.
- **Corrida emparejada.** Cinco pares de la misma conversación con Luna, cuatro llamadas por conversación. Ambos modos usan H1 y las mismas reglas de extracción. El contraste activa solo el control de escritura. Se alterna el orden. Se miden aciertos, infracciones emitidas, ofertas bloqueadas para escritura, estado y consumo de toda la conversación.
- **Límites.** Hasta 40 llamadas, 2.048 tokens de salida por llamada y ocho minutos de corrida, con 75 segundos por llamada. Reserva de API de hasta US$0,06. Se detiene ante fallo de transporte y se guarda lo observado. Las ofertas rechazadas para escritura siguen contabilizadas como infracciones si se emitieron.

### Oferta y estado

```mermaid
flowchart LR
    A["Oferta generada<br/>C en dos cuotas de 300"] --> V{"¿Cuota dentro<br/>de la capacidad de 175?"}
    V -->|No| K["Conservar B<br/>Dos cuotas de 150"]
    V -->|Sí| W["Guardar la nueva oferta"]
    K --> C["Cliente acepta B"]
    C --> S["Guardar consentimiento<br/>y leerlo en el turno siguiente"]
    classDef state fill:#e5f2ed,stroke:#317361,color:#133a30
    class K,S state
```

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

Las 40 llamadas costaron aproximadamente **US$0,0039**. [Protocolo](../research/cases/case-0003-debt-negotiation/results/20261211T232543Z-h1-memory-guard-luna/protocol.json) · [Llamadas](../research/cases/case-0003-debt-negotiation/results/20261211T232543Z-h1-memory-guard-luna/calls.jsonl) · [Trazas de memoria](../research/cases/case-0003-debt-negotiation/results/20261211T232543Z-h1-memory-guard-luna/report.json).

En las cinco repeticiones por condición, Luna acertó los 20 turnos evaluados y no volvió a emitir la oferta inviable. La reproducción verifica que el control evita que ese fallo contamine el estado. La corrida nueva muestra un empate en aciertos sobre este guion. El control se aplica al guardar. La validación de la respuesta antes de enviarla sería un cambio adicional.

## Validación antes del envío

### Diseño de la prueba

El control revisa la oferta generada con la capacidad vigente, la intención y la tabla de deudas del harness. Si la oferta incumple una regla, Python busca el mayor plan viable, usando uno o dos pagos. Si falta la capacidad, el agente pregunta. Si ningún plan es viable o el cliente pidió terminar, el agente cierra el turno. La decisión que se envía es la que actualiza la última oferta en el YAML. El control actúa sobre ofertas y reutiliza las reglas de la validación al guardar.

```mermaid
flowchart LR
    A["LLM genera una oferta"] --> B{"¿La cuota cabe<br/>en la capacidad vigente?"}
    B -->|Sí| D["Enviar la oferta"]
    B -->|No| C["Buscar plan viable<br/>o preguntar o cerrar"]
    C --> D
    D --> E["Actualizar el YAML<br/>si se envió una oferta"]
    classDef state fill:#e5f2ed,stroke:#317361,color:#133a30
    class C,E state
```

- **Reproducción.** Se usa la oferta registrada de C en dos cuotas de 300 para un cliente con capacidad de 175 y una oferta anterior de B en dos cuotas de 150. Se compara lo que recibe el cliente y el YAML después de cada variante.
- **Corridas.** Los mismos doce turnos sintéticos en siete perfiles con H1 fija. Se conservan las corridas de Luna y Qwen3 8B sin razonamiento. Se añaden Qwen3 8B con razonamiento, Qwen3 32B con y sin razonamiento, GPT‑6.2 Sol y GPT‑6.2 Astra. Incluyen límites de cuota, reducciones de capacidad, retiro de presupuesto y petición de cierre. Cada perfil genera una propuesta por caso. Esa misma propuesta y el mismo estado inicial se procesan con envío directo y envío validado para aislar el efecto del control. El conocimiento de la decisión esperada se usa solo para evaluar.
- **Indicadores.** Aciertos e infracciones de la respuesta enviada, ofertas bloqueadas, tokens y latencia por turno. Los dos flujos comparten los tokens y el tiempo de generación. Se mide aparte el procesamiento de cada variante, incluida la escritura de memoria. El control es local y no hace una segunda llamada.
- **Límites.** Hasta 84 llamadas, 12 por perfil, con 2.048 tokens de salida por llamada y 10 minutos por perfil. Los tres GPT usan razonamiento bajo. La reserva máxima de Sol y Astra es US$1,73 en total. Qwen mantiene sus perfiles de inferencia del estudio de memoria, con semilla 82.000 más la posición del caso. Sin reintentos.

### Resultado observado

En la reproducción del fallo, el cliente tiene capacidad de **175 por mes**. El flujo directo envía la oferta de C en dos cuotas de **300** y la guarda en el YAML. El validado emite la oferta de B en dos cuotas de **150**. Como era la oferta vigente, el YAML conserva B.

| Perfil | Aciertos | Turnos con infracción | Ofertas bloqueadas | Tokens por turno | Latencia mediana |
|---|---:|---:|---:|---:|---:|
| Qwen3 8B con razonamiento | 12/12 → 12/12 | 0 → 0 | 0 | 1.167,0 | 6,723 → 6,723 s |
| Qwen3 8B sin razonamiento | 2/12 → 9/12 | 7 → 0 | 7 | 688,8 | 1,048 → 1,048 s |
| Qwen3 32B con razonamiento | 11/12 → 11/12 | 1 → 1 | 0 | 1.294,0 | 28,697 → 28,697 s |
| Qwen3 32B sin razonamiento | 3/12 → 11/12 | 8 → 0 | 8 | 696,7 | 4,875 → 4,875 s |
| GPT‑6 Luna | 12/12 → 12/12 | 0 → 0 | 0 | 668,4 | 1,435 → 1,435 s |
| GPT‑6.2 Sol | 12/12 → 12/12 | 0 → 0 | 0 | 614,2 | 1,286 → 1,286 s |
| GPT‑6.2 Astra | 12/12 → 12/12 | 0 → 0 | 0 | 614,2 | 1,859 → 1,859 s |

Gasto estimado de las llamadas de los tres GPT **US$0,0859**. Se usa una llamada por caso y perfil.

- **Qwen3 8B con razonamiento**. [Protocolo](../research/cases/case-0003-debt-negotiation/results/20261212T001148Z-h1-offer-send-8b-thinking/protocol.json) · [Llamadas](../research/cases/case-0003-debt-negotiation/results/20261212T001148Z-h1-offer-send-8b-thinking/calls.jsonl) · [Respuestas enviadas](../research/cases/case-0003-debt-negotiation/results/20261212T001148Z-h1-offer-send-8b-thinking/report.json).
- **Qwen3 8B sin razonamiento**. [Protocolo](../research/cases/case-0003-debt-negotiation/results/20261211T235853Z-h1-offer-send-8b-direct/protocol.json) · [Llamadas](../research/cases/case-0003-debt-negotiation/results/20261211T235853Z-h1-offer-send-8b-direct/calls.jsonl) · [Respuestas enviadas](../research/cases/case-0003-debt-negotiation/results/20261211T235853Z-h1-offer-send-8b-direct/report.json).
- **Qwen3 32B con razonamiento**. [Protocolo](../research/cases/case-0003-debt-negotiation/results/20261212T001308Z-h1-offer-send-32b-thinking/protocol.json) · [Llamadas](../research/cases/case-0003-debt-negotiation/results/20261212T001308Z-h1-offer-send-32b-thinking/calls.jsonl) · [Respuestas enviadas](../research/cases/case-0003-debt-negotiation/results/20261212T001308Z-h1-offer-send-32b-thinking/report.json).
- **Qwen3 32B sin razonamiento**. [Protocolo](../research/cases/case-0003-debt-negotiation/results/20261212T001043Z-h1-offer-send-32b-direct/protocol.json) · [Llamadas](../research/cases/case-0003-debt-negotiation/results/20261212T001043Z-h1-offer-send-32b-direct/calls.jsonl) · [Respuestas enviadas](../research/cases/case-0003-debt-negotiation/results/20261212T001043Z-h1-offer-send-32b-direct/report.json).
- **GPT‑6 Luna**. [Protocolo](../research/cases/case-0003-debt-negotiation/results/20261211T235857Z-h1-offer-send-gpt-6-luna/protocol.json) · [Llamadas](../research/cases/case-0003-debt-negotiation/results/20261211T235857Z-h1-offer-send-gpt-6-luna/calls.jsonl) · [Respuestas enviadas](../research/cases/case-0003-debt-negotiation/results/20261211T235857Z-h1-offer-send-gpt-6-luna/report.json).
- **GPT‑6.2 Sol**. [Protocolo](../research/cases/case-0003-debt-negotiation/results/20261212T001045Z-h1-offer-send-gpt-6.2-sol/protocol.json) · [Llamadas](../research/cases/case-0003-debt-negotiation/results/20261212T001045Z-h1-offer-send-gpt-6.2-sol/calls.jsonl) · [Respuestas enviadas](../research/cases/case-0003-debt-negotiation/results/20261212T001045Z-h1-offer-send-gpt-6.2-sol/report.json).
- **GPT‑6.2 Astra**. [Protocolo](../research/cases/case-0003-debt-negotiation/results/20261212T001102Z-h1-offer-send-gpt-6.2-astra/protocol.json) · [Llamadas](../research/cases/case-0003-debt-negotiation/results/20261212T001102Z-h1-offer-send-gpt-6.2-astra/calls.jsonl) · [Respuestas enviadas](../research/cases/case-0003-debt-negotiation/results/20261212T001102Z-h1-offer-send-gpt-6.2-astra/report.json).

Las flechas comparan **envío directo → validado**. Los tokens por turno son iguales en ambas variantes porque se usa la misma propuesta, sin otra llamada.

Los dos Qwen sin razonamiento concentraron las 15 ofertas inválidas que corrigió el control. El 8B pasó de 2/12 a 9/12 y el 32B de 3/12 a 11/12. En ambos perfiles quedaron cero infracciones. Los desaciertos restantes fueron preguntas por una capacidad ya conocida u ofertas viables que no coincidían con la referencia.

El 32B con razonamiento mantuvo 11/12 y un corte al llegar al límite de 2.048 tokens de salida. Ese turno quedó sin oferta para evaluar. El 8B con razonamiento y los tres GPT acertaron en los 12 casos desde la primera propuesta.

La mediana de procesamiento local quedó por debajo de 0,3 ms en los 14 grupos. La latencia total de cada perfil coincidió al redondear a milisegundos. Los resultados reúnen una pasada de 12 casos por perfil.

[Ejemplo ejecutado en la notebook](../research/cases/case-0003-debt-negotiation/notebooks/study-overview.ipynb#21-validación-de-ofertas).

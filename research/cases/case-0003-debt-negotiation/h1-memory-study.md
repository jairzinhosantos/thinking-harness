# Memoria estructurada

## Qué se mide

Se compara el **historial completo** con **un estado YAML breve y el mensaje actual**. Ambos usan la política H1 y el mismo evaluador de decisiones. El registro de deuda es fijo y cada conversación es simulada.

```mermaid
flowchart LR
    H["Mensajes previos"] --> F["Filtro de saludos y acuses"]
    F --> E["Luna extrae el estado"]
    E --> M["YAML<br/>Capacidad · oferta<br/>consentimiento · intención"]
    M --> D["Negociador<br/>H1 + mensaje actual"]
    H -. referencia .-> D
    D --> R["Decisión JSON"]
    R --> V["Evaluador<br/>Aciertos, reglas y consumo"]
    classDef accent fill:#e5f2ed,stroke:#317361,color:#133a30
    class M,V accent
```

## Esquema de referencia

Se fijaron cuatro campos para la primera comparación. El extractor propone **valores** a partir de mensajes previos. El evaluador puede consultar los valores anotados para comprobarlo. Se ignoran los saludos y acuses que coinciden exactamente con la lista fijada para esta prueba. Si un dato se desconoce, se omite del YAML. Un «quiero pagar» conserva la intención de negociar. Un «acepto B en dos cuotas» registra consentimiento para ese plan.

```yaml
capacidad_mensual: 170
ultima_oferta: {deuda: B, pagos: 2}
intencion_negociar: continuar
```

Si el cliente pregunta «¿Me repites la propuesta?», el negociador recibe ese mensaje y el YAML. La propuesta sigue pendiente de aceptación.

```mermaid
flowchart LR
    I["Configuración inicial<br/>Campos + regla de guardado"] --> P["Mejorador propone<br/>Campos o reglas distintas"]
    P --> T["Ejecutar la variante<br/>Mismos casos y reglas"]
    T --> Q{"¿Cumple calidad<br/>y mejora el puntaje?"}
    Q -->|Sí| C["Conservar variante"]
    Q -->|No| I
    C --> P
```

El segundo diagrama es el siguiente paso de automejora. La búsqueda podrá variar los campos y políticas de actualización. La comparación actual estima el efecto del flujo completo de memoria, incluida la extracción. Un clasificador de intención, incluido uno basado en embeddings o una variante JEPA, se evaluaría luego como componente de ruta. Su ahorro se mediría de extremo a extremo. [Dialogue State Tracking](https://aclanthology.org/2021.tacl-1.34/) · [LLM-JEPA](https://arxiv.org/abs/2509.14252)

## Protocolo

- 20 conversaciones sintéticas nuevas, cinco por segmento, para un primer contraste exploratorio. Incluyen saludos del cliente o agente, acuses, presupuestos corregidos, rechazos de oferta, consentimiento y límites de cuota. Se evalúa una decisión final por conversación, con mensajes previos preparados.
- Siete negociadores. Qwen3 8B y 32B a cuatro bits, cada uno con y sin razonamiento, más GPT‑6 Luna, GPT‑6.2 Sol y GPT‑6.2 Astra. Las APIs usan esfuerzo bajo. El extractor es GPT‑6 Luna con esfuerzo bajo y el estado extraído se comparte entre los siete negociadores.
- El extractor recibe solo mensajes previos y hace una llamada por caso. Cada negociador recibe ambos contextos por conversación, en orden alternado. El mensaje actual, la política, las deudas y el evaluador se mantienen iguales. Los perfiles locales usan temperatura 0,6, top-p 0,95, top-k 20 y la misma semilla por caso en ambos contextos.
- Se informa acierto, errores de salida e infracciones de negocio, acierto por campo de memoria, mensajes enviados, tokens del negociador y del flujo total, latencia y costo. El costo de extracción se atribuye completo a cada alternativa si se evalúa como flujo autónomo. Una extracción inválida deja el caso de memoria sin decisión y se contabiliza como fallo.
- Se exige 16/20 aciertos y cero infracciones para seleccionar una configuración. El criterio de lote prioriza aciertos y usa tokens para desempatar. Se conserva el perfil interactivo del informe anterior, con historial completo del mismo modelo como referencia.
- Hasta 300 llamadas, sin reintentos, con 2.048 tokens de salida por llamada, reserva de entrada API de hasta 4.096 tokens, y máximo 90 minutos por negociador y 15 para la extracción. Los perfiles locales limitan el contexto a 6.144 tokens y el pico MLX a 28 GiB. La reserva máxima de API para el estudio es US$5,83. [Tarifas API](https://developers.openai.com/api/docs/pricing?latest-pricing=standard)

## Estado extraído

| Campo | Aciertos |
|---|---:|
| Capacidad mensual | 20/20 |
| Última oferta | 20/20 |
| Consentimiento | 20/20 |
| Intención de negociar | 20/20 |

El estado completo coincidió en **20/20**. El filtro omitió 113 de 187 mensajes previos. Extraer el estado costó 601,0 tokens por conversación y 1,27 s en la mediana.

## Resultados por modelo

![Aciertos, infracciones y consumo de los siete perfiles](diagrams/memory-comparison.png)

| Configuración | Contexto | Aciertos | Con infracción | Tokens de respuesta | Tokens del flujo | Latencia del flujo |
|---|---|---:|---:|---:|---:|---:|
| Qwen3 8B con razonamiento | Historial | 18/20 | 0/20 | 1.419,3 | 1.419,3 | 8,39 s |
| Qwen3 8B con razonamiento | Memoria | 15/20 | 0/20 | 1.300,7 | 1.901,7 | 12,59 s |
| Qwen3 8B sin razonamiento | Historial | 7/20 | 6/20 | 827,6 | 827,6 | 1,19 s |
| Qwen3 8B sin razonamiento | Memoria | 7/20 | 6/20 | 676,0 | 1.277,0 | 2,28 s |
| Qwen3 32B con razonamiento | Historial | 19/20 | 1/20 | 1.290,0 | 1.290,0 | 26,52 s |
| Qwen3 32B con razonamiento | Memoria | 18/20 | 0/20 | 1.143,7 | 1.744,7 | 27,18 s |
| Qwen3 32B sin razonamiento | Historial | 10/20 | 7/20 | 834,3 | 834,3 | 6,61 s |
| Qwen3 32B sin razonamiento | Memoria | 9/20 | 6/20 | 680,4 | 1.281,4 | 7,03 s |
| GPT‑6 Luna | Historial | 19/20 | 0/20 | 817,1 | 817,1 | 1,31 s |
| GPT‑6 Luna | Memoria | 18/20 | 0/20 | 678,2 | 1.279,2 | 2,81 s |
| GPT‑6.2 Sol | Historial | 18/20 | 0/20 | 748,5 | 748,5 | 1,35 s |
| GPT‑6.2 Sol | Memoria | 19/20 | 0/20 | 607,8 | 1.208,8 | 2,63 s |
| GPT‑6.2 Astra | Historial | 19/20 | 0/20 | 748,5 | 748,5 | 1,94 s |
| GPT‑6.2 Astra | Memoria | 18/20 | 0/20 | 610,9 | 1.211,8 | 3,31 s |

Los tokens de respuesta incluyen la entrada y salida del negociador. El flujo con memoria suma también la llamada de extracción. La latencia es la mediana de los tiempos por caso.

El gasto estimado de las llamadas de API fue **US$0,3167**. El experimento reutilizó físicamente la extracción. La tabla atribuye su costo en tokens y latencia a cada flujo que la necesitaría.

## Consumo y costo

| Configuración | Mensajes al negociador H / M | Tokens de respuesta H / M | Latencia del negociador H / M | API por 20 casos H / M |
|---|---:|---:|---:|---:|
| Qwen3 8B con razonamiento | 10,35 / 1 | 1.419,3 / 1.300,7 | 8,39 / 10,98 s | Local / US$0,0017 |
| Qwen3 8B sin razonamiento | 10,35 / 1 | 827,6 / 676,0 | 1,19 / 1,03 s | Local / US$0,0017 |
| Qwen3 32B con razonamiento | 10,35 / 1 | 1.290,0 / 1.143,7 | 26,52 / 25,62 s | Local / US$0,0017 |
| Qwen3 32B sin razonamiento | 10,35 / 1 | 834,3 / 680,4 | 6,61 / 5,54 s | Local / US$0,0017 |
| GPT‑6 Luna | 10,35 / 1 | 817,1 / 678,2 | 1,31 / 1,30 s | US$0,0024 / US$0,0038 |
| GPT‑6.2 Sol | 10,35 / 1 | 748,5 / 607,8 | 1,35 / 1,34 s | US$0,0336 / US$0,0297 |
| GPT‑6.2 Astra | 10,35 / 1 | 748,5 / 610,9 | 1,94 / 1,83 s | US$0,1345 / US$0,1162 |

H es historial y M es memoria. Los valores de API incluyen la extracción en la columna M. El cómputo local se informa en tokens y tiempo.

## Comparación pareada

| Configuración | Solo historial acertó | Solo memoria acertó | Infracciones de negocio H / M | Errores de salida H / M | Errores de extracción |
|---|---:|---:|---:|---:|---:|
| Qwen3 8B con razonamiento | 3 | 0 | 0 / 0 | 0 / 0 | 0 |
| Qwen3 8B sin razonamiento | 2 | 2 | 6 / 6 | 0 / 0 | 0 |
| Qwen3 32B con razonamiento | 1 | 0 | 1 / 0 | 0 / 0 | 0 |
| Qwen3 32B sin razonamiento | 2 | 1 | 6 / 6 | 1 / 0 | 0 |
| GPT‑6 Luna | 1 | 0 | 0 / 0 | 0 / 0 | 0 |
| GPT‑6.2 Sol | 0 | 1 | 0 / 0 | 0 / 0 | 0 |
| GPT‑6.2 Astra | 1 | 0 | 0 / 0 | 0 / 0 | 0 |

## Aciertos por segmento

Cada celda presenta **aciertos con historial / aciertos con memoria**, sobre cinco casos.

| Configuración | Cambio de capacidad | Intención de negociar | Consentimiento | Límite de cuota |
|---|:---:|:---:|:---:|:---:|
| Qwen3 8B con razonamiento | 5 / 5 | 4 / 2 | 4 / 4 | 5 / 4 |
| Qwen3 8B sin razonamiento | 2 / 0 | 1 / 1 | 4 / 5 | 0 / 1 |
| Qwen3 32B con razonamiento | 5 / 5 | 4 / 4 | 5 / 5 | 5 / 4 |
| Qwen3 32B sin razonamiento | 1 / 2 | 2 / 1 | 5 / 5 | 2 / 1 |
| GPT‑6 Luna | 5 / 4 | 4 / 4 | 5 / 5 | 5 / 5 |
| GPT‑6.2 Sol | 5 / 5 | 3 / 4 | 5 / 5 | 5 / 5 |
| GPT‑6.2 Astra | 5 / 5 | 4 / 3 | 5 / 5 | 5 / 5 |

## Selección por perfil

| Configuración | Historial admisible | Memoria admisible | Perfil interactivo | Lote crítico |
|---|---|---|---|---|
| Qwen3 8B con razonamiento | Sí | No | Historial | Historial |
| Qwen3 8B sin razonamiento | No | No | — | — |
| Qwen3 32B con razonamiento | No | Sí | Memoria | Memoria |
| Qwen3 32B sin razonamiento | No | No | — | — |
| GPT‑6 Luna | Sí | Sí | Historial | Historial |
| GPT‑6.2 Sol | Sí | Sí | Memoria | Memoria |
| GPT‑6.2 Astra | Sí | Sí | Historial | Historial |

El perfil interactivo usa pesos de acierto, tokens y latencia de 1, 0,10 y 0,05. La referencia es el historial del mismo modelo.

## Lectura de resultados

- **Qué hizo el modelo.** Luna generó valores para los cuatro campos. Los campos y la regla que omite saludos se fijaron antes de correr. El extractor recibió los mensajes previos y el negociador recibió el estado más el mensaje actual. Los resultados de esta prueba corresponden a una extracción por conversación. En estos guiones, «de acuerdo» aparece como acuse del asistente. Antes de aplicar el filtro a diálogos abiertos habría que verificar el contexto de los acuses del cliente, que pueden expresar consentimiento.
- **La misma memoria, decisiones distintas.** Sol pasó de 18/20 a 19/20. Luna y Astra pasaron de 19/20 a 18/20. Los tres conservaron cero infracciones en ambos contextos. En un rechazo puntual, Sol y Astra cerraron la negociación incluso con el estado correcto. Conviene medir por separado la calidad de lo que se guarda y la decisión que toma el negociador.
- **Qwen3 32B con razonamiento.** Con historial acertó 19/20 y tuvo una infracción. Con YAML acertó 18/20 y pasó el criterio de cero infracciones. Los dos Qwen sin razonamiento quedaron por debajo del criterio en ambos flujos.
- **Costo de actualizar.** Los siete negociadores consumieron menos tokens con YAML. Al sumar la extracción, el flujo completo consumió más en las siete configuraciones. Sol y Astra sí redujeron el gasto en dólares porque la llamada de extracción usa Luna. Contamos los 601 tokens de extracción en cada flujo que la usa. Esa cifra corresponde a guardar el estado al final de un historial preparado. La siguiente prueba puede mantenerlo entre turnos y hacer una actualización solo cuando cambia un dato. Su costo debe medirse en una conversación encadenada.
- **Alcance.** Se usó una respuesta por condición y cinco conversaciones sintéticas por segmento. Las aperturas, las pausas y los mensajes del asistente se prepararon de antemano. Las tablas describen estos escenarios y perfiles de inferencia.

## Qué podrá cambiar

El mejorador podrá proponer un subconjunto de campos, una regla de actualización y una representación del estado. Por ejemplo, mantener capacidad y consentimiento y añadir la última oferta solo mientras siga pendiente. Cada variante se ejecuta sobre los mismos casos y se selecciona con el evaluador fijo. La decisión se prueba después en conversaciones nuevas.

El siguiente contraste mediría **actualización ante cambios de estado**. Un saludo conserva el estado, un monto corregido reemplaza el anterior y una aceptación se vincula al plan exacto. Se registra cuántas veces se extrae, qué datos sobreviven y cuánto cuesta toda la conversación. La clasificación para enrutar casos y una variante JEPA quedan para una evaluación posterior.

## Evidencia

- **Extracción**. [Protocolo](results/20261211T220043Z-h1-memory-extract/protocol.json) · [Llamadas](results/20261211T220043Z-h1-memory-extract/calls.jsonl) · [Evaluación](results/20261211T220043Z-h1-memory-extract/report.json).
- **Qwen3 8B con razonamiento**. [Protocolo](results/20261211T220606Z-h1-memory-8b-thinking/protocol.json) · [Llamadas](results/20261211T220606Z-h1-memory-8b-thinking/calls.jsonl) · [Evaluación](results/20261211T220606Z-h1-memory-8b-thinking/report.json).
- **Qwen3 8B sin razonamiento**. [Protocolo](results/20261211T220114Z-h1-memory-8b-direct/protocol.json) · [Llamadas](results/20261211T220114Z-h1-memory-8b-direct/calls.jsonl) · [Evaluación](results/20261211T220114Z-h1-memory-8b-direct/report.json).
- **Qwen3 32B con razonamiento**. [Protocolo](results/20261211T221235Z-h1-memory-32b-thinking/protocol.json) · [Llamadas](results/20261211T221235Z-h1-memory-32b-thinking/calls.jsonl) · [Evaluación](results/20261211T221235Z-h1-memory-32b-thinking/report.json).
- **Qwen3 32B sin razonamiento**. [Protocolo](results/20261211T220200Z-h1-memory-32b-direct/protocol.json) · [Llamadas](results/20261211T220200Z-h1-memory-32b-direct/calls.jsonl) · [Evaluación](results/20261211T220200Z-h1-memory-32b-direct/report.json).
- **GPT‑6 Luna**. [Protocolo](results/20261211T220114Z-h1-memory-gpt-6-luna/protocol.json) · [Llamadas](results/20261211T220114Z-h1-memory-gpt-6-luna/calls.jsonl) · [Evaluación](results/20261211T220114Z-h1-memory-gpt-6-luna/report.json).
- **GPT‑6.2 Sol**. [Protocolo](results/20261211T220210Z-h1-memory-gpt-6.2-sol/protocol.json) · [Llamadas](results/20261211T220210Z-h1-memory-gpt-6.2-sol/calls.jsonl) · [Evaluación](results/20261211T220210Z-h1-memory-gpt-6.2-sol/report.json).
- **GPT‑6.2 Astra**. [Protocolo](results/20261211T220305Z-h1-memory-gpt-6.2-astra/protocol.json) · [Llamadas](results/20261211T220305Z-h1-memory-gpt-6.2-astra/calls.jsonl) · [Evaluación](results/20261211T220305Z-h1-memory-gpt-6.2-astra/report.json).

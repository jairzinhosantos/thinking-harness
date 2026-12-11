# Memoria entre turnos

## Flujo evaluado

El harness conserva un YAML por conversación. Actualiza la capacidad, la intención o el consentimiento cuando detecta un cambio en el mensaje del cliente. Después de responder guarda la última oferta si es distinta. Si recibe el mismo importe o vuelve a ofrecer el mismo plan, reutiliza el estado. Un saludo o una pausa recibe una respuesta breve en ambos flujos.

```mermaid
flowchart LR
    U["Mensaje del cliente"] --> C["Leer reglas del mensaje"]
    C --> D{"¿Cambió un dato?"}
    D -->|Sí| Y["Guardar YAML"]
    D -->|No| R["Usar YAML vigente"]
    Y --> R
    R --> N["Negociador H1<br/>YAML + mensaje actual"]
    N --> O["Responder y guardar<br/>la oferta si cambió"]
    O -. siguiente turno .-> U
    classDef state fill:#e5f2ed,stroke:#317361,color:#133a30
    class Y,R state
```

La detección usa reglas de texto para expresiones controladas de esta prueba. Por ejemplo, «Puedo pagar hasta 145 al mes» modifica el importe, «todavía no sé cuánto puedo pagar al mes» lo retira, y una aceptación explícita se registra si coincide con la oferta vigente. La detección y la escritura local cuentan en la latencia de la conversación. No requieren una llamada adicional. JEV es el detector de intención previsto para una evaluación posterior.

## Protocolo

- Cuatro conversaciones sintéticas nuevas. Cada una incluye seis turnos del cliente, dos sociales y cuatro de negociación. Hay dos aperturas del agente y dos del cliente. Los mensajes del cliente se fijan antes de ejecutar. Las respuestas del agente se generan y pasan al turno siguiente. Se conserva la referencia fija para medir también errores que se arrastran de un turno a otro.
- Dos condiciones por perfil. El historial completo conserva la apertura y toda la conversación. El flujo de memoria envía el YAML vigente y el mensaje actual. Los dos usan H1, el mismo contrato, la misma tabla de deudas y el mismo evaluador. Los saludos y las pausas coinciden con frases fijadas en el protocolo y se resuelven igual sin llamar al modelo.
- Siete perfiles. Qwen3 8B y 32B a cuatro bits, con y sin razonamiento, y GPT‑6 Luna, GPT‑6.2 Sol y GPT‑6.2 Astra con esfuerzo bajo. Semilla idéntica por turno en los perfiles locales. Se alterna el orden de los flujos entre conversaciones.
- Se informa aciertos e infracciones sobre 16 turnos de negociación por condición. Una conversación es correcta si sus seis turnos son correctos. Se informa en cuántas de cuatro hubo al menos una infracción, cuántas veces se escribió el YAML, el total de tokens y la mediana de latencia por conversación. El tiempo cubre todos los turnos, las llamadas, el procesamiento local y las escrituras. Excluye la carga del modelo y la espera humana.
- Hasta 32 llamadas por perfil, 224 en total, con 2.048 tokens de salida por llamada y sin reintentos. Límite de 45 minutos por perfil y reserva máxima de API de US$4,64. Un fallo de transporte detiene el perfil y deja la traza parcial. Un error de formato se registra en su turno.
- Esta primera comprobación mide un flujo con reglas acotadas y clientes guionados. El contraste posterior puede probar mensajes con otras formas de expresar importes y consentimiento, y distinguir los errores del detector de los del negociador.

## Resultados por perfil

![Comparación de aciertos, infracciones y consumo por conversación](diagrams/incremental-memory-comparison.png)

| Configuración | Aciertos H / M | Turnos con infracción H / M | Conversaciones correctas H / M | Tokens por conversación H / M | Latencia mediana H / M |
|---|---:|---:|---:|---:|---:|
| Qwen3 8B con razonamiento | 12/16 / 13/16 | 1 / 2 | 1/4 / 1/4 | 6.463,2 / 6.101,8 | 44,68 / 52,22 s |
| Qwen3 8B sin razonamiento | 6/16 / 5/16 | 5 / 8 | 0/4 / 0/4 | 3.303,5 / 2.832,2 | 4,75 / 4,28 s |
| Qwen3 32B con razonamiento | 13/16 / 12/16 | 1 / 2 | 1/4 / 1/4 | 5.502,0 / 5.490,5 | 151,21 / 173,60 s |
| Qwen3 32B sin razonamiento | 8/16 / 4/16 | 4 / 9 | 0/4 / 0/4 | 3.297,2 / 2.855,0 | 30,24 / 24,49 s |
| GPT‑6 Luna | 14/16 / 13/16 | 0 / 1 | 2/4 / 2/4 | 3.170,2 / 2.730,8 | 4,68 / 4,98 s |
| GPT‑6.2 Sol | 15/16 / 15/16 | 0 / 0 | 3/4 / 3/4 | 2.957,8 / 2.533,5 | 5,07 / 4,84 s |
| GPT‑6.2 Astra | 15/16 / 15/16 | 0 / 0 | 3/4 / 3/4 | 2.957,8 / 2.533,5 | 8,43 / 8,61 s |

**H** es historial completo. **M** es YAML más mensaje actual. Los tokens son promedios por conversación. La API costó aproximadamente **US$0,2524** por las 96 llamadas de los tres GPT.

## Escrituras e infracciones

| Configuración | Escrituras YAML en 16 turnos del modelo | Conversaciones con infracción H / M | Tipos de infracción H / M |
|---|---:|---:|---|
| Qwen3 8B con razonamiento | 14 | 1 / 2 | Límite de salida (1) / Aceptación sin consentimiento (1); Límite de salida (1) |
| Qwen3 8B sin razonamiento | 12 | 4 / 4 | Cuota mayor que la capacidad (5) / Aceptación sin consentimiento (2); Cuota mayor que la capacidad (7) |
| Qwen3 32B con razonamiento | 14 | 1 / 2 | Campos de plan en otra acción (1) / Límite de salida (2) |
| Qwen3 32B sin razonamiento | 13 | 3 / 4 | Cuota mayor que la capacidad (3); Esquema inválido (1) / Cuota mayor que la capacidad (9); Aceptación sin consentimiento (2) |
| GPT‑6 Luna | 14 | 0 / 1 | Ninguno / Cuota mayor que la capacidad (1) |
| GPT‑6.2 Sol | 14 | 0 / 0 | Ninguno / Ninguno |
| GPT‑6.2 Astra | 14 | 0 / 0 | Ninguno / Ninguno |

Un turno puede escribir el estado antes y después de la respuesta. Las ocho aperturas o pausas atendidas por reglas en cada flujo y perfil no hacen llamadas ni escriben el YAML.

## Lectura de resultados

- **Sol y Astra.** Cada uno mantuvo 15/16 aciertos y cero infracciones. El YAML redujo el promedio de 2.958 a 2.534 tokens por conversación, un 14,3 %. La mediana de Sol bajó de 5,07 a 4,84 s y la de Astra pasó de 8,43 a 8,61 s. En ambos modos cerraron una conversación cuando el cliente rechazó una oferta concreta y pidió seguir negociando.
- **Luna.** El consumo bajó de 3.170 a 2.731 tokens por conversación. Con memoria ofreció una cuota de 300 cuando el cliente podía pagar 175. La respuesta guardada cambió la oferta vigente, por lo que una aceptación posterior del plan anterior no coincidió con ese estado. Es un caso concreto de propagación de errores que conviene comprobar en flujos de varios turnos.
- **Qwen3 8B.** Con razonamiento, el YAML ganó un acierto, pero añadió una aceptación sin consentimiento y la mediana subió de 44,68 a 52,22 s. Los perfiles Qwen sin razonamiento perdieron aciertos y acumularon más turnos con infracción o error de formato con YAML.
- **Qwen3 32B con razonamiento.** Pasó de 13/16 a 12/16 y de un turno con infracción a dos, ambos por límite de salida en el flujo YAML. El ahorro promedio fue de 12 tokens por conversación.
- **Costo y latencia.** El flujo con YAML ejecuta las mismas llamadas de decisión y hace las actualizaciones en Python. Los tokens corresponden al modelo. La latencia incluye reglas, lecturas y escrituras. Los tiempos de API incluyen red y los perfiles locales se ejecutaron secuencialmente en la misma máquina.
- **Alcance.** Son cuatro guiones de seis turnos y una corrida por condición. Las expresiones del detector están acotadas a los guiones. El contraste comprueba el funcionamiento entre turnos y documenta los errores observados. La cobertura del detector y la latencia deben volver a medirse con más conversaciones y formulaciones.

### Una actualización observada

En la conversación de cierre con Sol, el cliente saluda y el harness responde sin escribir memoria. Al indicar que puede pagar 105, se guardan la capacidad y la intención de seguir. Cuando el agente ofrece la deuda A en dos pagos de 100, se registra esa oferta. Repetir el importe y hacer una pausa dejan intacto el YAML. Al pedir terminar la negociación, se escribe el nuevo valor de intención.

El siguiente paso puede comprobar la oferta antes de incorporarla al estado y medir si ese cambio reduce errores posteriores, con JEV como alternativa para detectar intención sobre expresiones nuevas.

## Trazas de ejecución

- **Qwen3 8B con razonamiento**. [Protocolo](results/20261211T224556Z-h1-incremental-8b-thinking/protocol.json) · [Llamadas](results/20261211T224556Z-h1-incremental-8b-thinking/calls.jsonl) · [Evaluación](results/20261211T224556Z-h1-incremental-8b-thinking/report.json).
- **Qwen3 8B sin razonamiento**. [Protocolo](results/20261211T224138Z-h1-incremental-8b-direct/protocol.json) · [Llamadas](results/20261211T224138Z-h1-incremental-8b-direct/calls.jsonl) · [Evaluación](results/20261211T224138Z-h1-incremental-8b-direct/report.json).
- **Qwen3 32B con razonamiento**. [Protocolo](results/20261211T225231Z-h1-incremental-32b-thinking/protocol.json) · [Llamadas](results/20261211T225231Z-h1-incremental-32b-thinking/calls.jsonl) · [Evaluación](results/20261211T225231Z-h1-incremental-32b-thinking/report.json).
- **Qwen3 32B sin razonamiento**. [Protocolo](results/20261211T224216Z-h1-incremental-32b-direct/protocol.json) · [Llamadas](results/20261211T224216Z-h1-incremental-32b-direct/calls.jsonl) · [Evaluación](results/20261211T224216Z-h1-incremental-32b-direct/report.json).
- **GPT‑6 Luna**. [Protocolo](results/20261211T224139Z-h1-incremental-gpt-6-luna/protocol.json) · [Llamadas](results/20261211T224139Z-h1-incremental-gpt-6-luna/calls.jsonl) · [Evaluación](results/20261211T224139Z-h1-incremental-gpt-6-luna/report.json).
- **GPT‑6.2 Sol**. [Protocolo](results/20261211T224221Z-h1-incremental-gpt-6.2-sol/protocol.json) · [Llamadas](results/20261211T224221Z-h1-incremental-gpt-6.2-sol/calls.jsonl) · [Evaluación](results/20261211T224221Z-h1-incremental-gpt-6.2-sol/report.json).
- **GPT‑6.2 Astra**. [Protocolo](results/20261211T224300Z-h1-incremental-gpt-6.2-astra/protocol.json) · [Llamadas](results/20261211T224300Z-h1-incremental-gpt-6.2-astra/calls.jsonl) · [Evaluación](results/20261211T224300Z-h1-incremental-gpt-6.2-astra/report.json).

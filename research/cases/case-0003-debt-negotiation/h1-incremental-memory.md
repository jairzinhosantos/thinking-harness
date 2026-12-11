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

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

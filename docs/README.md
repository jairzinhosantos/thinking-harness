# Thinking Harness

Se busca que un sistema pueda construir y mejorar el harness de un agente a partir de un caso de uso y sus reglas. El harness es el software que rodea al modelo de lenguaje (LLM) y lo conecta con datos y herramientas para ejecutar tareas.

$$
\text{Agente} \approx \text{harness} + \text{LLM}
$$

La idea es reducir el tiempo de construcción de agentes. En la primera prueba medimos si ajustar las instrucciones y el flujo reduce los tokens sin perder calidad.

```mermaid
---
config:
  flowchart:
    htmlLabels: false
---
flowchart LR
    A["Caso de uso y reglas"] --> B["Proponer un harness"]
    B --> C["Ejecutar casos de validación"]
    C --> D{"¿Cumple calidad y ahorra tokens?"}
    D -->|Sí| E["Conservar la configuración"]
    D -->|No| F["Revisar fallos o consumo"]
    F --> B
```

| Revisar | Contenido |
|---|---|
| Matriz de consistencia | Preguntas, objetivos, hipótesis e indicadores. [Ver cuadro](academic/README.md#matriz-de-consistencia) · [Ver PDF](academic/consistency-matrix.pdf) |
| Modelado | Ejemplo de instrucciones, rutas y reglas de evaluación. [Ver modelo](academic/README.md#modelado-propuesto) |
| Cronograma | Sprints de dos semanas y prueba con un harness existente. [Ver Gantt](academic/README.md#cronograma) |
| Notebook | Pruebas ejecutadas del piloto. [Ver notebook](../research/cases/case-0003-debt-negotiation/notebooks/study-overview.ipynb) |

---
id: case-0004
title: "Soporte técnico y patrones de ejecución"
status: in-review
revision: 1
created: 2026-12-18
updated: 2026-12-18
language: es
---

# Cobranzas y soporte técnico

Se prueba si cambiar la organización de las llamadas o el contexto del agente afecta a los aciertos, las infracciones, los tokens y la latencia. El modelo se mantiene fijo en los dos dominios.

## Prueba de desarrollo

Se ejecutan [cuatro conversaciones por dominio](development.yaml) con tres decisiones por conversación. Se comparan respuesta directa, revisión condicional y derivación con historial o ficha YAML, además de reglas sin modelo. El [protocolo](protocol.yaml) fija los límites antes de la ejecución.

La prueba es descriptiva. No intervienen el mejorador ni el actualizador. La validación y los casos reservados quedan para otra etapa.

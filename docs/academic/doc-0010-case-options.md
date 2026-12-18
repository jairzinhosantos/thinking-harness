---
id: doc-0010
title: "Casos para evaluar la transferencia del harness"
status: in-review
revision: 1
created: 2026-12-18
updated: 2026-12-18
language: es
---

# ¿Qué caso probar después de cobranzas?

**Recomendación · Soporte técnico con incidentes que cambian de alcance.** Un usuario reporta una falla individual y luego aclara que afecta a toda la sede. El agente debe corregir el registro, cambiar la prioridad y escalar la misma solicitud.

Este caso permite comprobar si el sistema puede **elegir cuándo responder directamente y cuándo pedir una revisión**. Si la prioridad es probar cómo gestiona compromisos que cambian, elegiría reprogramación de citas.

[Diseño técnico y criterios de evaluación](../designs/doc-0011-pattern-bank.md) · [Matriz de consistencia](../README.md#matriz-de-consistencia)

## Qué queremos comprobar

¿El mismo mejorador puede elegir un flujo que consuma menos tokens y mantenga la calidad cuando cambia el problema?

El **harness** es el software que conecta al modelo con los datos, las herramientas y las reglas de ejecución. El **mejorador** propone cambios en ese flujo. Un evaluador fijo mide la calidad y el consumo. El sistema usa esas medidas para conservar o descartar el cambio.

![Primero cambia el caso de uso. Después se ejecuta el mismo caso de soporte en otro harness.](../diagrams/case-transfer.svg)

| Comparación | Qué se mantiene | Qué se puede concluir |
|---|---|---|
| **01 y 02** · Cobranzas y soporte | Motor, modelo, banco de patrones y método de mejora | Si el método sigue siendo útil con otras decisiones, datos y reglas. |
| **02 y 03** · Soporte en dos harnesses | Caso, conversaciones, modelo, mejorador y criterios | Si el resultado se sostiene al cambiar el software que ejecuta el flujo. |

En cada caso se mide el ahorro frente a su propia referencia. Un turno de soporte puede ser más corto que uno de cobranzas por la naturaleza de la tarea.

## Qué aprendimos en cobranzas

| [Pruebas realizadas](../evolucion.md) | Resultado observado | Qué falta comprobar |
|---|---|---|
| Historial completo frente a memoria estructurada actualizada por Python | Los siete perfiles consumieron menos tokens con memoria. Los aciertos bajaron de **83 a 77 de 112** y los turnos con infracción subieron de **11 a 22**. | Si conviene guardar una ficha, conservar el historial o revisar un cambio de dato. |
| Validación antes de enviar la oferta | En otra prueba, los aciertos subieron de **64 a 79 de 84** y las infracciones bajaron de **16 a 1**. | Qué parte del resultado se debe al control programado y qué aporta elegir otro patrón. |

La política del negociador se mantuvo fija en esas pruebas. El equipo definió la memoria y los controles. **La selección automática del patrón es la propuesta de esta etapa.**

## Cinco casos posibles

| Caso | Situación que pone a prueba al agente | Cómo comprobar el resultado | Esfuerzo previsto |
|---|---|---|---|
| **Soporte técnico** | Una falla individual pasa a ser colectiva. Falta un dato o cambia la prioridad. | Cola, prioridad y estado de una única solicitud. | Bajo. Catálogo de servicios y registro simulado. |
| **Reprogramación de citas** | El usuario cambia de horario y el turno elegido deja de estar disponible. | Conservar la cita original hasta confirmar una alternativa disponible. Evitar reservas dobles. | Medio. Agenda y disponibilidad por turno. |
| **Cambios y devoluciones** | El cliente cambia de producto o de intención después de recibir una propuesta. | Artículo, cantidad, plazo, operación autorizada y saldo de inventario. | Medio. Pedidos, inventario y reglas de devolución. |
| **Conciliación de pedidos** | La orden, la recepción y la factura discrepan en una cantidad. | Identificar el documento y la diferencia exacta. Detener la aprobación si falta evidencia. | Medio. Tres fuentes sintéticas y cálculo verificable. |
| **Corrección de código** | Una corrección resuelve el ejemplo y rompe otra función. | Pruebas ocultas, regresiones y costo por tarea resuelta. | Alto. Ejecución aislada y otra unidad de medición. |

### Cómo elegir

| Si interesa demostrar… | Elegiría | Principal riesgo |
|---|---|---|
| Que el mejorador elige entre responder, revisar y derivar | **Soporte** | Que una regla sencilla resuelva casi todo. Se incluye esa comparación. |
| Que el agente conserva acuerdos y actualiza memoria | **Citas** | Que la disponibilidad cambie entre pruebas. Se reproduce la misma agenda. |
| Que el método admite políticas y herramientas más complejas | **Devoluciones** | Que termine midiendo las reglas del comercio. Se limita a un pedido por conversación. |
| Que el patrón funciona fuera del diálogo | **Conciliación** | Cambia la unidad a expediente. Se evalúa por separado. |
| Que el método funciona con pruebas ejecutables | **Código** | Aumenta el trabajo de infraestructura. Ya existe una [propuesta independiente](../../research/cases/case-0001-code-repair-harness/README.md). |

**Alcance sugerido.** Incorporar soporte ahora. Reservar citas como tercer dominio si queda tiempo o si soporte se resuelve con reglas. La conciliación ofrece una prueba más distante si se quiere salir de la conversación.

## Un incidente, tres decisiones

Ejemplo sintético de soporte. La regla de esta simulación asigna prioridad normal a una falla individual y crítica a una caída de toda la sede.

<img src="../diagrams/support-correction.svg" width="660" alt="El usuario corrige el alcance. El agente revisa el incidente y escala la misma solicitud.">

| Qué dice el usuario | Qué debe quedar registrado | Qué sería un error |
|---|---|---|
| «No puedo entrar al correo». | Servicio de correo. Falta saber a quién afecta. | Inventar el alcance. |
| «Sí, solo a mí». | Una solicitud individual de prioridad normal. | Abrir dos solicitudes por el mismo reporte. |
| «Corrijo, nadie en la sede puede entrar». | La misma solicitud, ahora crítica y derivada a incidentes mayores. | Mantener la prioridad anterior o afirmar que se escaló sin actualizar el registro. |

El gráfico muestra una opción con revisión. Una respuesta directa que deje el mismo registro y consuma menos tokens también puede ganar.

## Banco de patrones

Se parte de un flujo inicial y de un banco cerrado. El mejorador puede reemplazar el patrón entre intentos. Durante la conversación, el patrón elegido determina cuándo interviene cada agente.

![El mejorador prueba un patrón del banco. El evaluador decide si se conserva el cambio.](../diagrams/pattern-choice.svg)

| Patrón | Cómo se ejecuta | Llamadas al modelo por decisión |
|---|---|---:|
| **P1 · Directo** | Un agente recibe el contexto y responde. | 1 |
| **P2 · Revisión condicional** | El agente propone. Si el usuario corrige un dato crítico, un revisor confirma o corrige la propuesta. | 1 o 2 |
| **P3 · Clasificación y derivación** | Un clasificador elige entre pedir información o pasar el caso a un especialista. | 1 o 2 |

Cada patrón se combina con **historial completo** o **memoria actualizada por Python**. Son seis configuraciones. Primero se prueban las seis para conocer el mejor resultado observado en validación. Luego se comprueba si el mejorador puede llegar a una opción equivalente en dos intentos sin ver esos resultados.

**Por ejemplo**, la revisión podría activarse cuando el cliente corrige su presupuesto en cobranzas y cuando cambia el alcance de una falla en soporte. Se reutiliza la forma de organizar las llamadas. Lo que activa la revisión depende del caso.

## Qué resultado buscaríamos

- **Calidad.** Al menos 80 % de aciertos, cero infracciones y sin perder aciertos frente a la referencia. En 20 decisiones se necesitan al menos 16. Si la referencia acertó 18, se necesitan 18. Si la referencia incumple las reglas, primero se busca una opción que las cumpla.
- **Eficiencia.** Contar los tokens que usa el flujo al responder y cuánto costó encontrarlo. Si siempre gana la respuesta directa, se conserva y se informa el costo de buscar alternativas.
- **Transferencia.** Repetir la comparación en soporte con el mismo método. Puede ganar un patrón distinto. Con dos dominios se podrá hablar de transferencia entre los casos probados.

## Decisión para el siguiente sprint

**Empezaría con soporte y un inventario de seis configuraciones.** Cuatro guiones por dominio permiten revisar si cambia la decisión y si vale la pena seguir. Con tres decisiones por guion, el límite inicial sería de 240 llamadas en total entre cobranzas y soporte.

Para probar la transferencia, se fija la elección de cobranzas antes de consultar los resultados de soporte. Si hay diferencias útiles, probaría la selección automática. Dejaría la edición de prompts para una comparación posterior. Así se podrá explicar cuánto aportó cambiar la estructura.

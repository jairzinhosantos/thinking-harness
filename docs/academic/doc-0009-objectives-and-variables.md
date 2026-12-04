---
id: doc-0009
title: "Objetivos y variables"
status: in-review
revision: 1
created: 2026-12-04
updated: 2026-12-04
language: es
---

# Objetivos y variables

**Thinking Harness · Semana 12 · Propuesta de revisión**

La entrega pide las mejoras del último sprint y la revisión de la matriz de consistencia y de las variables. La evidencia disponible corresponde a la búsqueda de instrucciones para un agente de cobranzas simuladas. La propuesta amplía la búsqueda a **instrucciones y una decisión de orquestación** y mide si adaptar al mejorador compensa su consumo adicional.

## Revisión de objetivos

La guía del curso pide un objetivo general, objetivos específicos que lo expliquen y una hipótesis del mismo nivel por cada objetivo. Admite verbos como *determinar* o *estimar* cuando nombran el efecto que se quiere conocer. Una fila debe indicar qué se contrasta, con qué referencia y qué resultado se mide. El cuadro puede ser autosuficiente con una fórmula breve y sus unidades. El protocolo desarrolla el procedimiento.

| Formulación anterior | Qué falta para evaluarla | Ajuste |
|---|---|---|
| Obtener un flujo que genere instrucciones, las pruebe y conserve una configuración | Generar, probar y conservar describen pasos. La ejecución de esos pasos por sí sola deja sin responder si la adaptación aporta valor. | Pasar la implementación al método. Medir el efecto de adaptar al mejorador sobre el consumo de la búsqueda y sobre el uso del flujo resultante. |
| Lograr más decisiones correctas con el mejorador adaptable | Ya expresa un resultado, pero “correcta” requiere una referencia y el piloto muestra que también importa cuánto cuesta llegar a la misma calidad. | Mantener la decisión correcta y el cumplimiento como condiciones para comparar eficiencia. |
| Reutilizar al menos una instrucción revisada | Comprueba que la adaptación ocurrió. Puede cumplirse aun cuando la política final sea igual. | Registrar como comprobación de la ejecución de B2. |

La guía del profesor es la referencia metodológica para esta revisión. El cuadro vigente y su definición de éxito quedan disponibles para contrastar ambas formulaciones. [Matriz vigente](README.md#problema-y-comparación).

## Evidencia del piloto

**B1** propone cambios con instrucciones de mejora fijas. **B2** puede actualizar esas instrucciones entre intentos. Ambas estrategias usaron el mismo modelo Qwen3 8B y partieron de la misma política inicial.

| Indicador | Política inicial | B1 | B2 |
|---|---:|---:|---:|
| Aciertos sin infracción en la prueba | 3/8 (37,5 %) | 7/8 (87,5 %) | 7/8 (87,5 %) |
| Respuestas con infracción | 0/8 | 0/8 | 0/8 |
| Tokens de búsqueda | | 37.722 | 63.835 |
| Tokens registrados en toda la corrida | | 52.511 | 78.624 |
| Aciertos sin infracción en transferencia | 3/12 | 10/12 | 10/12 |
| Tokens en transferencia de la política congelada | 13.712 | 16.548 | 16.548 |

Cada estrategia ganó **50 puntos porcentuales** frente a la política inicial. Entre B2 y B1 hubo **0 puntos** de diferencia y se conservó el mismo texto. B2 consumió **26.113 tokens más durante la búsqueda** (+69,2 % sobre B1). El +49,7 % corresponde al total de las corridas, que incluye la evaluación final. En transferencia ambas políticas tuvieron el mismo consumo registrado. Fue una búsqueda por estrategia, con una política inicial deliberadamente débil.

**Evidencia del sprint** · La base integrada del parcial incluye una evaluación de transferencia que conserva las decisiones, las infracciones y el consumo de cuatro políticas congeladas. También quedó registrado un protocolo exploratorio de cinco pares B1/B2 y doce casos reservados para el objetivo anterior. La optimización de consumo con rutas está propuesta para el siguiente experimento. [Corrida B1](../../research/cases/case-0003-debt-negotiation/results/20261106T221544Z-paired-fixed/report.json) · [Corrida B2](../../research/cases/case-0003-debt-negotiation/results/20261106T222100Z-paired-adaptive/report.json) · [Transferencia](../../research/cases/case-0003-debt-negotiation/results/20261107T033337Z-policy-transfer/report.json) · [Protocolo emparejado](../../research/cases/case-0003-debt-negotiation/paired-seed-protocol.yaml).

## Dirección de tesis

| Alternativa | Qué permitiría responder | Decisión propuesta |
|---|---|---|
| Repetir la búsqueda sobre prompts | Si el empate del piloto se repite con otras semillas y casos | Referencia histórica y control de factibilidad |
| Buscar sobre el prompt y una ruta | Si el mejorador adaptable encuentra un flujo de menor consumo con calidad suficiente | **Núcleo de la tesis** |
| Generar grafos libres o adaptar al evaluador | Si la adaptación funciona con autonomía más amplia | Trabajo posterior |

Se mantiene un caso y un modelo principal, Qwen3 8B con la misma revisión e inferencia en B1 y B2. El harness tendrá dos rutas candidatas: **respuesta directa** y **respuesta con una revisión adicional por el modelo**. Por ejemplo, la revisión puede reservarse para un estado del escenario definido de antemano, como una capacidad que cambió durante la conversación. El modelo que revisa es parte del flujo. El **evaluador externo** comprueba todas las respuestas con las mismas reglas en ambas rutas. Las dos estrategias pueden editar el mismo prompt y la misma decisión de ruta. Solo B2 puede cambiar las instrucciones con las que se generan las siguientes propuestas.

```mermaid
flowchart LR
    A["Escenario simulado"] --> B["Negociador"]
    B --> C{"Ruta del harness"}
    C -->|Directa| E["Decisión final"]
    C -->|Con revisión| D["Revisión por el modelo"]
    D --> E
    E --> F["Evaluador externo fijo"]
```

**B0** será una configuración funcional de referencia, elegida con desarrollo y validación, fijada antes de la prueba. B1 y B2 partirán de ella con igual presupuesto. Se verificará que las rutas permitan variar el consumo sin perder la capacidad de producir una decisión válida. Si la ruta adicional encarece la ejecución sin elevar la calidad durante la calibración, se revisará el diseño antes de reservar la prueba. Una replicación con otro modelo puede medir sensibilidad cuando el protocolo principal sea estable. En ese caso se comparará B2 frente a B1 dentro de cada modelo, porque pueden usar tokenizadores distintos.

## Matriz de consistencia

**Comparación común:** B2 frente a B1, sobre turnos de cobranzas simuladas. Cada par usa el mismo punto de partida, los mismos escenarios y un tope de búsqueda equivalente. Para comparar eficiencia, ambas configuraciones deben alcanzar el criterio de calidad y cumplimiento.

| Nivel y pregunta | Objetivo | Hipótesis de investigación | Variable dependiente e indicador |
|---|---|---|---|
| **General.** ¿Qué efecto tiene adaptar al mejorador sobre el consumo por turno, incluido el costo de encontrar el flujo? | Determinar el efecto de adaptar al mejorador sobre los tokens totales por turno a un horizonte fijado. | **HG.** B2 consume menos tokens totales por turno que B1 al horizonte fijado, entre configuraciones que cumplen el criterio de calidad. | **Consumo total por turno.** Tokens de búsqueda divididos entre los turnos del horizonte, más los tokens promedio de ejecución. Unidad: tokens por turno. |
| **P1.** ¿Qué efecto tiene la adaptación sobre los tokens para encontrar una configuración? | Estimar la diferencia de consumo durante la búsqueda. | **HE1.** B2 consume más tokens durante la búsqueda que B1 bajo el mismo tope y condición de parada. | **Consumo de búsqueda.** Suma de tokens de las llamadas de propuesta, actualización y evaluación usadas para seleccionar el flujo. Unidad: tokens por búsqueda. |
| **P2.** ¿Qué efecto tiene la adaptación sobre los tokens de las respuestas con el flujo ya elegido? | Estimar la diferencia de consumo durante la ejecución del flujo seleccionado. | **HE2.** El flujo seleccionado por B2 consume menos tokens por turno que el de B1 entre configuraciones que cumplen el criterio de calidad. | **Consumo de ejecución.** Suma de tokens de las llamadas del flujo dividida entre los turnos evaluados. Unidad: tokens por turno. |

La **variable independiente** es el régimen de búsqueda, con niveles B1 (fijo) y B2 (adaptable). B0 da contexto y permite detectar si la búsqueda supera a una configuración manual funcional. HE1 examina el gasto adicional esperado. HG se contrasta directamente, porque una búsqueda más cara puede compensarse con un flujo que usa menos tokens.

```mermaid
flowchart TB
    A["B0 · Punto de partida común"] --> B["B1 · Mejorador fijo"]
    A --> C["B2 · Mejorador adaptable"]
    B --> D["Flujos seleccionados y congelados"]
    C --> D
    D --> E["Mismos turnos reservados"]
    E --> F{"Ambos cumplen calidad"}
    F -->|Sí| G["Comparar consumo por turno"]
    F -->|Alguno falla| H["Reportar incumplimiento y consumo"]
```

## Medición de variables

| Variable | Cálculo, unidad y momento | Instrumento |
|---|---|---|
| $X$ · Estrategia | B1 o B2, asignada dentro de cada par | Protocolo y configuración guardada |
| $S$ · Búsqueda | Tokens de entrada y salida, incluido razonamiento contabilizado por el motor, desde el inicio hasta seleccionar y congelar. Incluye propuestas rechazadas y fallos con consumo registrado. | Traza por llamada y por etapa |
| $R$ · Ejecución | Tokens de todas las llamadas que usa la configuración congelada, divididos entre el número de turnos evaluados. Incluye revisiones y salidas inválidas. | Traza por turno, versión del modelo y ruta |
| $Y(N)$ · Total por turno | $S/N + R$. $N$ es el número fijo de usos de la configuración y $R$ se estima en los casos reservados. Los tokens de la evaluación externa se reportan aparte de la ejecución. | Cálculo sobre las dos trazas |
| $Q$ · Calidad | Aciertos sin infracción divididos entre los turnos evaluados. Deben coincidir acción, deuda, número de cuotas e importe con la decisión esperada. | Casos de referencia y evaluador fijo |
| $V$ · Infracciones | Respuestas con al menos una infracción divididas entre los turnos evaluados. Cuenta salida inválida, plan prohibido, cuota que excede capacidad o aceptación sin consentimiento, entre otras reglas fijadas. | Evaluador fijo y registro de fallos |

**Calidad requerida.** Se propone conservar el piso del piloto de 80 % de aciertos sin infracción y cero infracciones observadas. Para hablar de calidad preservada, se añadirá un margen máximo de pérdida respecto de B0, fijado en validación antes de abrir la prueba. El protocolo debe justificar ese margen, el horizonte $N$ y la cantidad de turnos. Un valor de cero observado solo describe la muestra. [Reglas y ejemplo de decisión correcta](README.md#qué-se-considera-un-resultado-correcto).

**Ejemplo de lectura.** En doce turnos, diez decisiones correctas sin infracción dan $Q=10/12=83.3\%$. Si hubo una salida inválida en otro turno, $V=1/12$ y el flujo queda fuera de la comparación de eficiencia. Los cortes de generación y las salidas inválidas con respuesta intentada cuentan como fallos. Una ejecución interrumpida que deja turnos sin evaluar se registra como incompleta.

### Cálculo del consumo

En validación, una candidata sustituye a la vigente si cumple las reglas y reduce los tokens por turno. El gasto de búsqueda ya incurrido es común a las candidatas en ese paso. En empate se conserva la configuración vigente. Para el contraste final se mide el consumo por turno del flujo congelado en prueba y se le suma el costo de búsqueda repartido entre los $N$ usos.

$$
Y_{B2}(N)-Y_{B1}(N)=\frac{S_{B2}-S_{B1}}{N}+(R_{B2}-R_{B1}).
$$

Si B2 gasta más al buscar y menos al ejecutar, el punto de equilibrio es la diferencia de tokens de búsqueda dividida entre los tokens ahorrados por turno. Por ejemplo, 24.000 tokens adicionales y un ahorro de 120 por turno igualan el consumo a los 200 turnos. B2 empieza a ahorrar desde el turno 201. Con ahorro nulo en ejecución y sobrecosto de búsqueda, ningún horizonte finito revierte el sobrecosto. Los números del ejemplo son ilustrativos.

### Comparación emparejada

Cada búsqueda es una unidad experimental. B1 y B2 se emparejan por semilla y configuración de partida, y se alterna el orden de ejecución. Los turnos estiman $Q$, $V$ y $R$ de cada flujo. Mostrar por par consumo, diferencias de calidad, cumplimiento y salidas truncadas. Contar cuántos pares pasan las restricciones antes de resumir el costo en los pares admisibles. Así se puede distinguir un ahorro con calidad suficiente de una estrategia que falla más veces. Los cinco pares son exploratorios y los turnos compartidos entre pares no constituyen búsquedas independientes.

## Antecedentes directos

| Referencia | Aporte al diseño |
|---|---|
| STOP | Evalúa al mejorador mediante las soluciones que produce. Ayuda a formular la diferencia entre mejorar una política y mejorar el procedimiento que la propone. [STOP](https://arxiv.org/abs/2310.02304v3) |
| AFlow | Busca flujos representados como código. Sustenta explorar una decisión de orquestación con un espacio de cambios pequeño. [AFlow](https://arxiv.org/abs/2410.10762v4) |
| Hyperagents | Hace editable el procedimiento que modifica al agente. Sustenta comparar un mejorador fijo con uno adaptable. B2 limita esa edición a sus instrucciones. [Hyperagents](https://arxiv.org/abs/2603.19461v2) |
| HarnessPro, HarnessMM y SoL-Pi | Los autores estudian rendimiento y consumo mediante selección de variantes, reutilización de decisiones o gestión del contexto. Sirven para establecer qué medir y cómo controlar el costo. La comparación propuesta se limita a un flujo de cobranza y al costo de adaptar al mejorador. [HarnessPro](https://arxiv.org/abs/2610.26770v2) · [HarnessMM](https://arxiv.org/abs/2610.32813v3) · [SoL-Pi](https://arxiv.org/abs/2609.20519v1) |

Las referencias orientan el diseño. La contribución se contrastará con el experimento acotado, incluida la posibilidad de que B1 resulte preferible al horizonte elegido. Para estimar el efecto de adaptar al mejorador se mantienen fijos los pesos, el motor, el evaluador y el espacio de cambios. Ajustar pesos, evolucionar el evaluador o construir un runtime general queda fuera de esta campaña.

## Siguiente sprint

| Orden | Trabajo | Evidencia para revisar |
|---|---|---|
| 1 | Aprobar objetivo, variable principal y alcance de la ruta. Fijar horizonte, margen de calidad, casos y límites antes de evaluar. | Matriz revisada y protocolo con reglas de selección y parada. |
| 2 | Calibrar B0 y medir las dos rutas con Qwen3 8B en desarrollo y validación. Instrumentar por separado búsqueda y ejecución. | Dos trazas comparables, con tokens por fase, decisión, ruta y restricciones. |
| 3 | Si las rutas son viables, correr un par de factibilidad. Congelar después el protocolo para la campaña de pares y casos nuevos de prueba. | Evidencia de que ambos métodos pueden producir, ejecutar y registrar flujos comparables. |
| 4 | Consolidar resultados de la campaña en el estudio existente. | Una vista por par con $Q$, $V$, tokens de búsqueda, tokens por turno y $Y(N)$. |

El [notebook del estudio](../../research/cases/case-0003-debt-negotiation/notebooks/study-overview.ipynb) ya resume el piloto. Conviene conservarlo como entrada y agregar el bloque de eficiencia cuando existan registros comparables, junto con un archivo de resultados por corrida. Para la entrega actual, esta página documenta la matriz propuesta y la evidencia disponible. La fórmula de calidad del piloto se conserva y el nuevo protocolo añade el consumo amortizado como resultado principal.

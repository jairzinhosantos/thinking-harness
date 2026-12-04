---
id: doc-0009
title: "Objetivos y variables"
status: in-review
revision: 2
created: 2026-12-04
updated: 2026-12-04
language: es
---

# Objetivos y variables

**Thinking Harness · Semana 12 · Propuesta de revisión**

La entrega pide las mejoras del último sprint y la revisión de la matriz de consistencia y de las variables. La evidencia disponible corresponde a la búsqueda de instrucciones para un agente de cobranzas simuladas. La propuesta amplía la búsqueda a **instrucciones y una decisión de orquestación** y mide si adaptar al mejorador compensa su consumo adicional.

## Criterio del profesor

La observación aplica a «obtener un flujo que genere, pruebe y conserve instrucciones». Eso describe cómo se construye el sistema. «Estimar la diferencia» es válido según la guía cuando la investigación busca conocer un efecto, pero deja abierta la pregunta que el profesor quiere leer en el cuadro: **¿qué tendría que lograr el sistema para considerar que mejoró?**

- **Objetivo.** Reducir el consumo de tokens por turno, con los costos de búsqueda incluidos y reglas de calidad explícitas.
- **Hipótesis.** Se espera que B2 consuma menos que B1 al horizonte fijado. Un empate o un mayor consumo dejan la hipótesis sin respaldo en ese contraste.
- **Método.** Implementar la ruta, ejecutar las búsquedas y calcular la diferencia. Estas actividades van al cronograma.

Las secciones 2 a 5 de la guía permiten expresar la meta como un resultado medible y piden una hipótesis por objetivo. Las secciones 6 a 8 piden que cada fila identifique el factor que cambia, la respuesta medida y el cálculo. Se propone **un objetivo general y dos específicos**. Construir el flujo es parte del método. Tener más rutas o incorporar otro modelo solo amplía el estudio si resuelve una pregunta del plan. [Matriz anterior](README.md#problema-y-comparación).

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

**Contexto común.** Se comparan B2 (mejorador adaptable) y B1 (mejorador fijo) sobre los mismos turnos de cobranzas simuladas. Ambos parten del mismo flujo funcional B0. Pueden cambiar instrucciones y la ruta de revisión. Solo B2 puede revisar las instrucciones del mejorador. Se exige calidad y cumplimiento en la prueba reservada.

| Nivel y pregunta | Objetivo | Hipótesis de investigación | Indicador y criterio de logro |
|---|---|---|---|
| **General.** ¿Puede B2 consumir menos tokens por turno cuando se incluye lo que costó encontrar el flujo? | **Reducir el consumo total de tokens por turno en cobranzas simuladas mediante la mejora adaptativa del harness**, frente a la mejora fija y para el mismo número de usos. | **HG.** B2 consume menos tokens totales por turno que B1 al horizonte fijado. | **Total por turno** = tokens de búsqueda / turnos del horizonte + tokens medios de ejecución. B2 debe quedar por debajo de B1. Se exige que ambos cumplan calidad y reglas. |
| **P1.** ¿Puede B2 producir un flujo que use menos tokens al responder cada turno? | **Reducir los tokens por turno del flujo seleccionado por B2** frente al de B1. | **HE1.** El flujo seleccionado por B2 consume menos tokens por turno que el seleccionado por B1. | **Tokens de ejecución / turnos evaluados.** Se cuentan todas las llamadas del flujo, incluida la revisión cuando se activa. B2 debe quedar por debajo de B1 y ambos deben cumplir calidad y reglas. |
| **P2.** ¿Puede B2 encontrar un flujo admisible con un costo adicional de búsqueda acotado? | **Obtener un flujo admisible con un sobrecosto de búsqueda dentro de un margen predefinido** frente a B1. | **HE2.** Para flujos admisibles, el costo adicional de búsqueda de B2 queda dentro del margen fijado. | **Tokens de búsqueda de B2 menos tokens de búsqueda de B1.** La diferencia debe ser menor o igual al margen acordado, en tokens por búsqueda. |

La **variable independiente** de las tres filas es B1 frente a B2. La **admisibilidad** requiere, como punto de partida, al menos 80 % de decisiones correctas sin infracciones, cero infracciones observadas y una pérdida de calidad respecto a B0 dentro de un margen fijado antes de la prueba. Una decisión es correcta cuando coinciden acción, deuda, número de pagos y cuota con la referencia del caso. Una infracción incluye, por ejemplo, una cuota que excede la capacidad de pago o una aceptación sin consentimiento.

El margen de sobrecosto de **OE2** es un criterio de logro, separado del tope de recursos que limita ambas búsquedas. Puede fallar aunque una búsqueda termine dentro del tope. Se fijará con el presupuesto experimental y la calibración previa. OE1 y OE2 explican las dos partes del consumo. El **objetivo general** se comprueba con el total calculado, aunque las dos partes cumplan sus criterios.

```mermaid
flowchart TB
    A["B0 · Punto de partida común"] --> B["B1 · Mejorador fijo"]
    A --> C["B2 · Mejorador adaptable"]
    B --> D["Flujos seleccionados y congelados"]
    C --> D
    D --> E["Mismos turnos reservados"]
    E --> F{"Ambos cumplen calidad"}
    F -->|Sí| G["Comparar búsqueda, ejecución y total"]
    F -->|Alguno falla| H["Registrar incumplimiento y consumo"]
```

**Pendiente para cerrar la matriz.** Acordar el horizonte de uso, el margen de sobrecosto y la pérdida máxima de calidad respecto a B0. Los resultados del piloto sirven para calibrar la prueba. Los valores definitivos se fijan antes de abrir el conjunto reservado.

## Medición de variables

| Variable | Cálculo, unidad y momento | Instrumento |
|---|---|---|
| $X$ · Estrategia (VI) | B1 o B2, asignada dentro de cada par | Protocolo y configuración guardada |
| $S$ · Búsqueda | Tokens de entrada y salida, incluido razonamiento contabilizado por el motor, desde el inicio hasta seleccionar y congelar. Incluye propuestas rechazadas y fallos con consumo registrado. | Traza por llamada y por etapa |
| $R$ · Ejecución | Tokens de todas las llamadas que usa la configuración congelada, divididos entre el número de turnos evaluados. Incluye revisiones y salidas inválidas. | Traza por turno, versión del modelo y ruta |
| $Y(N)$ · Total por turno | $S/N + R$. $N$ es el número fijo de usos de la configuración y $R$ se estima en los casos reservados. Los tokens de la evaluación externa se reportan aparte de la ejecución. | Cálculo sobre las dos trazas |
| $Q$ · Calidad | Aciertos sin infracción divididos entre los turnos evaluados. Deben coincidir acción, deuda, número de cuotas e importe con la decisión esperada. | Casos de referencia y evaluador fijo |
| $V$ · Infracciones | Respuestas con al menos una infracción divididas entre los turnos evaluados. Cuenta salida inválida, plan prohibido, cuota que excede capacidad o aceptación sin consentimiento, entre otras reglas fijadas. | Evaluador fijo y registro de fallos |
| Revisión del flujo | Turnos que activan la llamada adicional / turnos evaluados. Explica cómo la ruta contribuye al consumo de ejecución. | Traza de rutas |
| Ajuste del prompt | Tokens de las instrucciones editables, contados con el tokenizador del modelo. Se informa por configuración seleccionada. | Texto congelado y tokenizador |
| Controles | Modelo y revisión, ajuste de inferencia, evaluador, escenarios, orden de ejecución y topes. Se fijan por protocolo. | Configuración y manifiesto de ejecución |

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

## Cronograma por hitos

Semanas relativas al inicio del siguiente sprint. La entrega del curso puede mostrar la matriz, el plan y la evidencia que ya existe en el repositorio. Cada resultado nuevo irá acompañado de su registro de ejecución.

```mermaid
flowchart LR
    A["Semana 1 · Matriz y protocolo"] --> B["Semana 2 · Flujo y calibración"]
    B --> C["Semana 3 · Prueba emparejada"]
    C --> D["Semana 4 · Resultados y plan"]
```

| Semana | Trabajo | Evidencia |
|---|---|---|
| **1 · Cierre de la matriz** | Acordar horizonte y márgenes. Actualizar la revisión bibliográfica con los antecedentes de eficiencia y adaptación. | README de entrega, matriz PDF de una página y protocolo acotado. |
| **2 · Flujo experimental** | Habilitar respuesta directa y revisión opcional. Calibrar B0 con Qwen3 8B en desarrollo y validación. Registrar tokens por fase. | Configuraciones de ambas rutas, casos de referencia y trazas. |
| **3 · Factibilidad** | Ejecutar un par B1/B2 con el mismo presupuesto. Si el flujo y las mediciones se sostienen, fijar el protocolo y preparar pares adicionales con casos reservados. | Configuraciones congeladas y tabla por estrategia con calidad, infracciones y consumo. |
| **4 · Lectura del avance** | Integrar resultados disponibles y actualizar el plan de tesis. Formular la campaña de confirmación según la variación observada. | Notebook ejecutado con enlaces a evidencia y cronograma actualizado. |

**Literatura.** HarnessPro y RSIFlow ya figuran en el catálogo. Verificar versión y aporte antes de incorporar HarnessMM, Hyperagents y SoL-Pi. Esa lectura respalda el diseño. El contraste de este sprint se mantiene en un caso, un modelo y una decisión de orquestación. [Catálogo](../../research/literature/catalog.csv).

## Material para entrega

| Material | Contenido previsto |
|---|---|
| **Matriz en PDF** | Una página con OG, OE1 y OE2, hipótesis, variables, cálculo y criterio. Exportar desde la matriz revisada. |
| **README de entrega** | Entrada desde Docs con la matriz, el PDF, la tabla de variables, el cronograma y el enlace al notebook. |
| **Notebook ejecutado** | Actualizar el [notebook del estudio](../../research/cases/case-0003-debt-negotiation/notebooks/study-overview.ipynb). Primero incorporar la evidencia guardada. Tras la prueba de rutas, añadir un bloque con la configuración inicial y la elegida, la ruta por caso, ejemplos de decisiones y una tabla B0/B1/B2. Mostrar por separado el consumo de búsqueda y ejecución. |

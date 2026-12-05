---
id: doc-0009
title: "Objetivos y variables"
status: in-review
revision: 3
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

**B0** será una configuración funcional de referencia, elegida con desarrollo y validación, fijada antes de la prueba. B1 y B2 partirán de ella con igual presupuesto. Se verificará que las rutas permitan variar el consumo sin perder la capacidad de producir una decisión válida. Si la ruta adicional encarece la ejecución sin elevar la calidad durante la calibración, se revisará el diseño antes de reservar la prueba. La portabilidad a otro harness y la sensibilidad al modelo se comprueban en contrastes separados.

## Matriz de consistencia

**Contexto común.** Se comparan B2 (mejorador adaptable) y B1 (mejorador fijo) sobre los mismos turnos reservados. Ambos parten del flujo funcional B0, tienen el mismo presupuesto y pueden editar el prompt y la ruta de revisión. Solo B2 puede ajustar las instrucciones con las que propone cambios.

| Nivel y pregunta | Objetivo | Hipótesis | Cómo se comprueba |
|---|---|---|---|
| **General.** ¿Compensa adaptar al mejorador cuando el flujo se usa repetidamente? | **Reducir los tokens totales por turno de cobranza, manteniendo la calidad**, con B2 frente a B1 para un mismo número de usos. | **HG.** Entre flujos que cumplen el criterio de calidad, B2 tiene un consumo total por turno menor que B1 al horizonte fijado. | Repartir los tokens de búsqueda entre los usos previstos y sumar los tokens medios de ejecución. B2 debe tener un total menor y pasar las reglas de calidad. |
| **P1.** ¿El flujo elegido por B2 responde cada turno con menos tokens? | **Obtener un flujo que use menos tokens por turno con calidad preservada**, frente al flujo de B1. | **HE1.** Entre flujos con calidad suficiente, el de B2 usa menos tokens por turno que el de B1. | Contar los tokens de todas las llamadas, incluida la revisión si se activa. Dividir entre los turnos de prueba. B2 debe quedar por debajo de B1 y pasar las reglas de calidad. |
| **P2.** ¿Qué sobrecosto requiere B2 para encontrar un flujo admisible? | **Encontrar un flujo admisible con un sobrecosto de búsqueda acotado**, frente a B1. | **HE2.** La búsqueda de B2 para obtener un flujo admisible queda dentro del margen adicional permitido respecto a B1. | Restar los tokens de búsqueda de B1 a los de B2. La diferencia debe ser menor o igual al margen fijado. Si B2 termina sin un flujo admisible, queda sin acreditar el objetivo. |

**Calidad como condición.** El resultado que se busca cambiar es el consumo. «Mantener la calidad» delimita qué resultados cuentan como mejora. La guía del curso aplica la misma lógica al costo de rutas sujeto a ventanas horarias. La calidad tendría un objetivo propio si se quisiera demostrar que B2 aumenta los aciertos. Para leer la matriz, la regla propuesta es al menos 80 % de aciertos válidos, cero infracciones observadas y una caída de aciertos dentro del margen acordado frente al flujo inicial y al comparador, según corresponda.

## Cómo se mide

**En palabras.** B2 gana en ejecución si responde los mismos turnos con menos tokens y mantiene la calidad. Cumple el objetivo general si el ahorro de ejecución supera el gasto adicional de búsqueda para el número de usos definido. Un empate en tokens se registra como empate.

**En la práctica.** Se congela el flujo seleccionado por cada búsqueda y se prueban B0, B1 y B2 en los mismos turnos reservados. Python verifica cuatro campos contra la referencia (acción, deuda, número de pagos y cuota) y comprueba reglas como capacidad de pago, consentimiento y formato. Una decisión incorrecta reduce los aciertos. Una regla infringida también se registra como infracción. Los registros separan las llamadas de búsqueda de las llamadas del flujo en prueba. [Reglas y ejemplo de decisión correcta](README.md#qué-se-considera-un-resultado-correcto).

```mermaid
flowchart TB
    A["Congelar los flujos"] --> B["Ejecutar los mismos turnos"]
    B --> C{"Pasan calidad y reglas"}
    C -->|Sí| D["Comparar tokens por turno"]
    D --> E["Sumar el costo de buscar el flujo"]
    C -->|No| F["Registrar el criterio que falló"]
```

### Parámetros y fórmulas

| Símbolo | Qué significa | Cómo se obtiene |
|---|---|---|
| $b$ | Configuración evaluada (B0, B1 o B2). La estrategia asignada en el contraste es B1 o B2. | Protocolo y configuración congelada. |
| $m$ | Número de turnos de prueba que se deben ejecutar por configuración. | Lista de casos reservados. |
| $a_b$, $i_b$ | Turnos con decisión correcta y sin infracción, y turnos con al menos una infracción, respectivamente. | Evaluador fijo. Cada turno suma como máximo una infracción a $i_b$. |
| $E_b$ | Tokens de ejecución en los $m$ turnos. Cuenta entrada y salida, razonamiento cuando lo registra el motor y todas las llamadas del flujo en cada turno. | Traza de llamadas y ruta ejecutada. |
| $S_b$ | Tokens de una búsqueda completa hasta congelar la configuración. Cuenta propuestas, actualizaciones y evaluaciones de búsqueda, incluidas las candidatas descartadas. | Traza de búsqueda. El costo del evaluador en la prueba final se informa aparte. |
| $N$ | Número de usos sobre los que se reparte una búsqueda. Puede ser distinto de $m$. | Horizonte fijado en el protocolo antes de la prueba. |
| $\delta_Q$, $M_S$ | Caída máxima admisible de la tasa de aciertos (puntos porcentuales) y sobrecosto máximo admisible de búsqueda (tokens). | Valores fijados con calibración y presupuesto, antes de abrir la prueba. |

| Resultado | Fórmula | Lectura |
|---|---|---|
| Calidad y cumplimiento | $Q_b=100a_b/m$, $V_b=100i_b/m$ | Tasa de aciertos válidos y tasa de infracciones observadas, ambas en porcentaje. |
| Consumo por turno (OE1) | $R_b=E_b/m$ | Resultado en tokens por turno. La diferencia $R_{B2}-R_{B1}$ debe ser negativa después de comprobar la calidad. |
| Sobrecosto de búsqueda (OE2) | $S_{B2}-S_{B1}$ | Debe ser menor o igual a $M_S$ para un flujo admisible. |
| Consumo total (OG) | $Y_b(N)=S_b/N+R_b$ | Resultado en tokens por turno. La diferencia $Y_{B2}(N)-Y_{B1}(N)$ debe ser negativa después de comprobar la calidad. |

**Regla propuesta de calidad.** En la prueba, B0, B1 y B2 deben alcanzar al menos 80 % de aciertos válidos y cero infracciones observadas. Además, $Q_{B1}$ y $Q_{B2}$ deben quedar a lo sumo $\delta_Q$ puntos por debajo de $Q_{B0}$. Para acreditar ahorro con calidad preservada frente a B1, se exige también $Q_{B2}\geq Q_{B1}-\delta_Q$. Si se acuerda un margen cero, B2 debe igualar o superar a B1 en aciertos válidos. Estas reglas describen el resultado observado. Una afirmación de no inferioridad para casos futuros requeriría un contraste con incertidumbre y un tamaño de prueba definido para ese fin.

### Ejemplo y excepciones

**Ejemplo ilustrativo.** B0, B1 y B2 resuelven correctamente 11 de 12 turnos, sin infracciones. B1 usa 600 tokens por turno y B2 usa 480. B2 ahorra 120 tokens en ejecución y cumple OE1. Si la búsqueda consume 40.000 tokens en B1 y 64.000 en B2, el sobrecosto es 24.000 tokens. OE2 se cumple con un margen de 25.000 tokens. Con un horizonte de 200 turnos, el total empata en 800 tokens por turno. Con 300 turnos, baja de 733,3 a 693,3 tokens por turno. El objetivo general se juzga al horizonte acordado antes de la prueba. El punto de equilibrio queda como análisis complementario.

| Qué ocurre | Cómo se informa |
|---|---|
| B2 ahorra tokens, pero tiene una infracción o cae por debajo de la calidad acordada | Ahorro observado sin cumplir el criterio de mejora. Registrar cuánto ahorra y qué regla falla. |
| B1 o B0 incumple el mínimo en test | Informar los resultados y el motivo. Ese contraste no acredita una ventaja entre flujos con calidad preservada. |
| Empate en consumo | Registrar empate en ese indicador. Si hay un sobrecosto de búsqueda y el consumo de ejecución empata, el sobrecosto no se recupera con más usos. |
| Respuesta inválida o truncada | Contar el turno como fallo e infracción de salida. Incluir el consumo registrado. |
| Interrupción que deja turnos sin ejecutar | Marcar la prueba como incompleta. Informar los turnos y tokens observados sin imputar aciertos ni declarar un ganador. |

### Comparación emparejada

En validación se conserva una candidata si pasa los criterios de calidad y reduce los tokens por turno frente a la vigente. En empate se conserva la vigente. Las pruebas se aplican una vez congelado el flujo.

Cada búsqueda completa es una unidad experimental. Para comparar estrategias, se calcula la diferencia dentro de cada par y se informa la magnitud del ahorro junto con el conteo de pares favorables, empatados e incompletos. B1 y B2 se emparejan por semilla y configuración de partida, y se alterna el orden de ejecución. Los turnos estiman $Q$, $V$ y $R$ de cada flujo. Mostrar por par consumo, diferencias de calidad, cumplimiento y salidas truncadas. Contar cuántos pares pasan las restricciones antes de resumir el costo en los pares admisibles. Así se puede distinguir un ahorro con calidad suficiente de una estrategia que falla más veces. Los cinco pares son exploratorios y los turnos compartidos entre pares no constituyen búsquedas independientes.

## Transferencia del método

El optimizador puede reutilizarse si recibe configuraciones editables, trazas y métricas con la misma interfaz. Cada harness declara qué instrucciones y rutas permite cambiar y aporta su propio conjunto de referencia. Esto separa el diseño reutilizable de la evidencia sobre dónde funciona.

| Qué se quiere comprobar | Qué se cambia | Qué se puede afirmar |
|---|---|---|
| **Replicación en otro harness** | Aplicar B1 y B2 a un segundo harness con una tarea acotada. Mantener el mismo modelo y las mismas reglas del contraste. Fijar el evaluador de ese caso antes de comparar. | Si ambos pasan calidad y se repite el ahorro, hay evidencia en dos harnesses. Ejecutar la interfaz en el segundo demuestra portabilidad técnica. Repetir el resultado demuestra que el efecto también se observó allí. |
| **Sensibilidad al modelo** | Repetir B1 y B2 sobre el mismo harness con otro modelo. Mantener tareas, espacio editable y evaluación. | Comparar el ahorro de B2 frente a B1 dentro de cada modelo. Los tokenizadores pueden diferir. Si se quiere atribuir formalmente una interacción, hace falta un diseño factorial acordado con el asesor. |

**Alcance propuesto.** Mantener un objetivo general y dos específicos. Usar Qwen3 8B y cobranzas para el contraste principal. Tras la prueba principal, priorizar una réplica acotada con un segundo harness. Usar el mismo optimizador y ajustar solo el adaptador, el espacio editable y la evaluación del caso. Si se exige demostrar transferencia como resultado de la tesis, habrá que añadir ese segundo harness al protocolo y a los criterios de éxito antes de cerrar la matriz.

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
| **1 · Cierre de la matriz** | Acordar horizonte, margen de calidad y margen de sobrecosto. Decidir si el segundo harness entra como réplica del plan. Actualizar la revisión bibliográfica con los antecedentes de eficiencia y adaptación. | README de entrega, matriz PDF de una página y protocolo acotado. |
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

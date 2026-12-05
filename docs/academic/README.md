# Plan de tesis · Semana 12

[Matriz de consistencia en PDF](consistency-matrix.pdf) · [Notebook ejecutado](../../research/cases/case-0003-debt-negotiation/notebooks/study-overview.ipynb) · [Caso y resultados](../../research/cases/case-0003-debt-negotiation/README.md)

## Problema y alcance

Se busca reducir el tiempo que toma construir un agente automatizando parte de su configuración y sus pruebas. El primer contraste mide tokens y calidad. Para comprobar un ahorro de tiempo de desarrollo haría falta contrastar el proceso con una referencia manual.

**Problema.** Cambiar las instrucciones o el orden de las llamadas puede ahorrar tokens, pero también afectar decisiones que ya funcionaban. El problema es encontrar un flujo que consuma menos, conserve la calidad y compense lo que costó encontrarlo.

El **harness** es el software que organiza las instrucciones, las llamadas al modelo y el paso de un agente a otro. La prueba principal usa cobranzas simuladas con Qwen3 8B y pesos fijos. El flujo puede responder directamente o activar una llamada adicional de revisión.

| Componente | Qué hace en la prueba |
|---|---|
| **Mejorador** | Propone cambios en las instrucciones o en la ruta a partir de los fallos observados. |
| **Ejecutor** | Corre cada flujo con el modelo. Registra la decisión, la ruta y los tokens usados. |
| **Evaluador** | Compara la decisión con la referencia y verifica las reglas del caso. Queda fijo dentro de cada contraste. |

| Configuración | Qué cambia durante la búsqueda |
|---|---|
| **B0 · Flujo inicial** | Punto de partida funcional. Se ejecuta sin búsqueda. |
| **B1 · Mejora fija** | Puede cambiar el prompt y la ruta. Sigue las mismas instrucciones para proponer cambios durante toda la búsqueda. |
| **B2 · Mejora adaptable** | Puede cambiar el prompt y la ruta. Entre intentos también puede revisar las instrucciones con las que propone esos cambios. |

B1 y B2 parten del mismo B0. En cada contraste se mantienen iguales el modelo, los casos de prueba, el evaluador y el tope de recursos.

```mermaid
flowchart LR
    A["Flujo inicial"] --> B["Mejora fija"]
    A --> C["Mejora adaptable"]
    B --> D["Flujos elegidos"]
    C --> D
    D --> E["Mismos turnos de prueba"]
    E --> F{"Cumplen calidad"}
    F -->|Sí| G["Comparar tokens por turno"]
    F -->|No| H["Registrar la regla que falló"]
    G --> I["Ver si el ahorro cubre la búsqueda"]
```

## Matriz de consistencia

| Problema | Objetivo | Hipótesis | Variables | Cómo se comprueba |
|---|---|---|---|---|
| **PG** ¿Cómo reducir el consumo total de tokens de un harness agéntico sin perder calidad en la tarea? | **OG.** Reducir el consumo total por turno de cobranza manteniendo la calidad mediante el ajuste automático de instrucciones y rutas. | **HG.** La mejora adaptable consume menos tokens totales por turno que la fija, al mismo horizonte de uso y con la calidad requerida. | **VI.** Instrucciones de mejora fijas o revisables.<br>**VD.** Tokens totales por turno. | Sumar los **tokens promedio al responder** y los **tokens de búsqueda repartidos entre los usos previstos**. La variante adaptable debe obtener un total menor. Ambos flujos deben cumplir calidad. |
| **PE1** ¿Se puede responder un turno de cobranza con menos tokens conservando la calidad? | **OE1.** Obtener un flujo de cobranza que use menos tokens al responder cada turno y mantenga la calidad. | **HE1.** El flujo obtenido con mejora adaptable usa menos tokens al responder que el obtenido con mejora fija. Ambos cumplen calidad. | **VI.** Instrucciones de mejora fijas o revisables.<br>**VD.** Tokens de ejecución por turno. | Dividir los **tokens de todas las llamadas del flujo** entre los **turnos de prueba**. Comparar ambos flujos sobre los mismos casos. El de mejora adaptable debe usar menos y pasar calidad. |
| **PE2** ¿Se puede aplicar la búsqueda a otro harness sin reescribir el mejorador? | **OE2.** Obtener un flujo nuevo y válido en un segundo harness con el mismo mejorador y modelo. | **HE2.** Con el mismo mejorador y un adaptador del segundo harness se obtiene al menos un flujo nuevo, ejecutable y con la calidad requerida para su tarea. | **Control.** Mismo código del mejorador y mismo modelo.<br>**Indicador.** Número de flujos nuevos que pasan la prueba. | Comprobar que la búsqueda generó un flujo distinto al inicial con el mismo mejorador. **Cumple si al menos uno** ejecuta todos los casos reservados y pasa calidad. |

**Lectura del cuadro.** PG es el problema general. PE1 y PE2 son los problemas específicos. A cada pregunta le corresponden su objetivo (OG, OE1 u OE2) y su hipótesis (HG, HE1 o HE2).

**Factor de comparación.** En cobranzas se cambia si las instrucciones que guían al mejorador se mantienen fijas o se pueden revisar entre intentos. Esa es la **variable independiente (VI)**. Lo que resulta de la comparación es la **variable dependiente (VD)**. En el objetivo general se mide el consumo total y en el OE1 se mide solo el consumo al responder. El OE2 comprueba factibilidad con el mismo mejorador y una prueba de aceptación. Esa fila se propone como validación del artefacto para revisar con el profesor.

**Decisión correcta.** Coinciden los campos de la respuesta con la referencia del caso. En cobranzas se comprueban acción, deuda, número de pagos e importe de la cuota.

**Restricciones críticas.** Se exige formato válido y un plan permitido. La cuota debe caber en la capacidad declarada. Un rechazo explícito detiene la oferta. Solo se confirma un plan que el cliente aceptó.

**Calidad requerida.** Se propone un mínimo de 80 % de turnos correctos sin infracción y cero infracciones observadas. En cada caso, los flujos seleccionados deben respetar la pérdida máxima acordada frente al flujo inicial. Para hablar de ahorro frente a la variante fija, la adaptable también debe respetar ese margen en la comparación directa. El horizonte de uso y el margen se fijarán antes de abrir la prueba.

## Cómo se mide

Se prueban ambos flujos sobre los mismos turnos. Si ambos cumplen calidad, se compara cuántos tokens usa cada uno al responder y se suma el costo de búsqueda repartido entre los usos previstos.

| Parámetro | Significado | Fuente |
|---|---|---|
| $b$ | Flujo evaluado: B0, B1 o B2. | Configuración congelada. |
| $m$ | Turnos de prueba previstos para cada flujo. | Casos reservados. |
| $a_b$ | Turnos correctos que además cumplen todas las reglas. | Resultado del evaluador. |
| $i_b$ | Turnos con al menos una infracción. Cada turno cuenta una vez. | Resultado del evaluador. |
| $E_b$ | Tokens de entrada y salida de todas las llamadas del flujo, incluida la revisión cuando se activa. El razonamiento se cuenta si el motor lo registra, una sola vez. | Traza por llamada. |
| $S_b$ | Tokens desde el inicio de la búsqueda hasta congelar el flujo. Incluye propuestas, actualizaciones, evaluación de búsqueda y candidatas descartadas. | Traza de búsqueda. |
| $N$ | Número de usos entre los que se reparte la búsqueda. Puede diferir de los $m$ turnos usados para medir. | Protocolo fijado antes de la prueba. |
| $\delta_Q$ | Caída máxima admisible de aciertos, en puntos porcentuales. | Calibración y protocolo. |

| Indicador | Fórmula y unidad | Regla |
|---|---|---|
| Calidad | $Q_b=100a_b/m$ (%) | Al menos 80 %. B1 y B2 quedan a lo sumo $\delta_Q$ puntos por debajo de B0. B2 queda a lo sumo ese margen por debajo de B1. Con margen cero, B2 debe igualar o superar a B1. |
| Infracciones | $V_b=100i_b/m$ (%) | Cero en la prueba observada. |
| Ejecución | $R_b=E_b/m$ (tokens por turno) | Menor en B2 para cumplir OE1. |
| Flujos nuevos válidos | Número de configuraciones nuevas del segundo harness que completan la prueba y pasan calidad. | Al menos una para OE2. Se verifica que cambie una instrucción o una ruta respecto al flujo inicial. |
| Consumo total | $Y_b(N)=S_b/N+R_b$ (tokens por turno) | Menor en B2 para cumplir OG en cobranzas. También se informa en el segundo harness como resultado de la réplica. |
| Diferencia de búsqueda | $S_{B2}-S_{B1}$ (tokens por búsqueda) | Explica si el ahorro por turno cubre el gasto de adaptar el mejorador. El tope de cada búsqueda se fija en el protocolo. |

**Ejemplo.** Los tres flujos aciertan 11 de 12 turnos y cumplen las reglas. La mejora fija usa 600 tokens por turno y la adaptable, 480. Si buscar los flujos costó 40.000 y 64.000 tokens, respectivamente, el total empata en 800 tokens por turno a 200 usos. A 300 usos, baja de 733,3 a 693,3. El objetivo general se juzga con el número de usos fijado antes de correr la prueba.

| Situación | Lectura |
|---|---|
| B2 ahorra tokens y falla calidad | Se informan el ahorro y el incumplimiento. El objetivo queda sin acreditar. |
| Hay empate en tokens | Se registra el empate. En validación se conserva la configuración vigente. |
| Una salida es inválida o se corta | El turno cuenta como fallo e infracción de salida. Se registra el consumo. |
| Quedan turnos sin ejecutar | Se registra una prueba incompleta. Se informa la cobertura y el consumo observado. |

Cada par B1/B2 es una comparación. Los turnos estiman calidad y consumo del flujo que salió de la búsqueda. Se informarán las diferencias por par y cuántos pares cumplen calidad. Los cinco pares previstos permiten una primera lectura de variación.

## Segundo harness

El mejorador recibe la configuración editable, los fallos y el consumo a través de un adaptador. Cada harness aporta sus propias decisiones esperadas. Para comprobar la reutilización se conserva la misma versión del mejorador y se guarda la diferencia entre el flujo inicial y el flujo obtenido.

**Harness existente.** Se elegirá uno ya disponible que permita cambiar instrucciones y rutas y registrar los tokens por llamada. Se usará como segundo harness con un adaptador propio para correr las pruebas.

**Caso candidato.** Derivación de solicitudes de soporte con datos sintéticos. El agente selecciona la cola, la prioridad y si debe pedir información. Se conserva una ruta directa y una revisión opcional para casos ambiguos. Una solicitud crítica enviada a una cola incorrecta se registraría como infracción. El protocolo debe fijar la referencia y esas reglas antes de la prueba.

Para la réplica se conserva el modelo de cobranzas y se repite la comparación entre la mejora fija y la adaptable. Se informa cuántos flujos nuevos pasan la prueba con el mejorador reutilizado. El ahorro se reporta como resultado adicional de la réplica. Una prueba posterior con otro modelo sobre el mismo harness permitiría ver cuánto depende el resultado del modelo.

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

**Evidencia del sprint** · La base integrada del parcial incluye una evaluación de transferencia que conserva las decisiones, las infracciones y el consumo de cuatro políticas congeladas. También quedó registrado un protocolo exploratorio de cinco pares B1/B2 y doce casos reservados para el objetivo anterior. La siguiente prueba incorpora una decisión de ruta. [Corrida B1](../../research/cases/case-0003-debt-negotiation/results/20261106T221544Z-paired-fixed/report.json) · [Corrida B2](../../research/cases/case-0003-debt-negotiation/results/20261106T222100Z-paired-adaptive/report.json) · [Transferencia](../../research/cases/case-0003-debt-negotiation/results/20261107T033337Z-policy-transfer/report.json) · [Protocolo emparejado](../../research/cases/case-0003-debt-negotiation/paired-seed-protocol.yaml).

## Cronograma

Cada sprint dura dos semanas. El plan toma como referencia el **7 de diciembre de 2026** y cierra el **23 de mayo de 2027**. Las fechas se revisan al cierre de cada sprint según lo que se haya podido comprobar.

```mermaid
---
config:
  theme: base
  themeVariables:
    sectionBkgColor: '#eaf3f1'
    altSectionBkgColor: '#ffffff'
    sectionBkgColor2: '#eef3f6'
    taskBkgColor: '#9bc9bd'
    taskBorderColor: '#27695c'
    taskTextOutsideColor: '#173c36'
    gridColor: '#b4c8c5'
---
gantt
    title Plan de tesis · Diciembre 2026 a mayo 2027
    dateFormat YYYY-MM-DD
    axisFormat %d/%m
    tickInterval 2week
    weekday monday
    todayMarker off

    section Protocolo
    S01 · Matriz y criterios de evaluación   :s01, 2026-12-07, 14d
    S02 · Literatura y elección del harness  :s02, after s01, 14d

    section Cobranzas
    S03 · Flujo inicial y registro de tokens :s03, after s02, 14d
    S04 · Ajuste de instrucciones y rutas    :s04, after s03, 14d
    S05 · Prueba de factibilidad             :s05, after s04, 14d
    S06 · Comparación en casos reservados    :s06, after s05, 14d

    section Harness existente
    S07 · Interfaz común del mejorador      :s07, after s06, 14d
    S08 · Adaptador y casos de soporte      :s08, after s07, 14d
    S09 · Prueba de reutilización           :s09, after s08, 14d

    section Análisis y cierre
    S10 · Límites y tiempo de desarrollo  :s10, after s09, 14d
    S11 · Redacción final                 :s11, after s10, 14d
    S12 · Revisión y sustentación         :s12, after s11, 14d
```

| Sprint | Trabajo | Qué se revisa al cierre |
|---|---|---|
| **S01 · 7 al 20 dic** | Cerrar la matriz. Definir qué cuenta como acierto, cuánto puede caer la calidad, cuántos usos se tomarán como referencia y cuánto puede gastar cada búsqueda. | Matriz aprobada y protocolo con reglas, métricas y presupuesto. |
| **S02 · 21 dic al 3 ene** | Revisar los papers que aportan al diseño de la búsqueda y al cálculo de consumo. Elegir un harness ya disponible que permita editar instrucciones o rutas y registrar sus llamadas. | Catálogo actualizado, referencias del diseño y versión del harness elegido. |
| **S03 · 4 al 17 ene** | Preparar el flujo inicial de cobranzas y los casos con su decisión esperada. Registrar por separado los tokens usados al buscar y al responder. | Flujo inicial validado, casos versionados y un registro de consumo que se pueda comprobar. |
| **S04 · 18 al 31 ene** | Añadir respuesta directa y revisión opcional. Permitir que las dos estrategias ajusten instrucciones y rutas. La adaptable también puede revisar cómo propone cambios. | Configuraciones ejecutables y trazas que muestran qué cambió por intento. |
| **S05 · 1 al 14 feb** | Correr un par con el mismo flujo inicial, modelo y presupuesto. Revisar cortes, reglas, calidad y costo por fase en desarrollo y validación. | Primer par reproducible y protocolo listo para la prueba reservada. |
| **S06 · 15 al 28 feb** | Correr los pares acordados. Congelar los flujos elegidos antes de abrir los casos reservados. Comparar aciertos, infracciones, tokens por turno y costo total según el número de usos acordado. | Notebook ejecutado, resultados por par y costo de búsqueda separado del costo de ejecución. |
| **S07 · 1 al 14 mar** | Definir qué recibe el mejorador de cualquier harness: objetivo del caso, partes editables, fallos y consumo. Pasar los detalles de cobranzas al adaptador del caso. | El mismo mejorador vuelve a correr con el adaptador de cobranzas. |
| **S08 · 15 al 28 mar** | Conectar el harness existente. Preparar el caso candidato de soporte con datos sintéticos, decisiones esperadas y un flujo inicial funcional. | Adaptador, versión del harness, casos reservados y comprobación del registro de tokens. |
| **S09 · 29 mar al 11 abr** | Buscar un flujo nuevo en el segundo harness con el mismo mejorador y el mismo modelo. Ejecutar toda la prueba reservada. | Configuración nueva y resultado de calidad. Si se compara consumo, se informa si el ahorro también se observó. |
| **S10 · 12 al 25 abr** | Revisar en qué casos se sostiene el ahorro y cuánto cambia al variar el número de usos. Si hay una referencia manual comparable, medir tiempo de configuración y validación en el mismo caso. | Límites del resultado y medición exploratoria de tiempo cuando haya referencia. |
| **S11 · 26 abr al 9 may** | Contrastar los resultados con la matriz y los antecedentes. Redactar metodología, resultados y límites. Si hay presupuesto, repetir un contraste con otro modelo sobre el mismo harness. | Borrador con resultados trazables al notebook y a los registros. |
| **S12 · 10 al 23 may** | Incorporar observaciones y preparar la sustentación. Revisar que los enlaces, la matriz y la evidencia correspondan a la misma versión. | Informe, presentación y referencias de reproducción. |

Los pares de prueba se ejecutan cuando el piloto registra calidad y consumo de forma comparable. La réplica pasa a prueba reservada cuando el harness existente puede correr con el mismo mejorador y su propio evaluador.

## Referencias del diseño

- **STOP y Hyperagents.** Orientan la separación entre el flujo que resuelve la tarea y el método que propone mejorarlo. [STOP](https://arxiv.org/abs/2310.02304v3) · [Hyperagents](https://arxiv.org/abs/2603.19461v2).
- **AFlow y HarnessPro.** Orientan el cambio de rutas y el contraste de rendimiento frente a consumo. [AFlow](https://arxiv.org/abs/2410.10762v4) · [HarnessPro](https://arxiv.org/abs/2610.26770v2).
- **HarnessMM y SoL-Pi.** Ayudan a decidir qué llamadas medir y cuándo puede convenir reutilizar una decisión. [HarnessMM](https://arxiv.org/abs/2610.32813v3) · [SoL-Pi](https://arxiv.org/abs/2609.20519v1).

La siguiente revisión del catálogo actualizará versiones y marcará cuáles de estas referencias tienen lectura técnica. [Catálogo](../../research/literature/catalog.csv).

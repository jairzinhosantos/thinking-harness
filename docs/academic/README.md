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

```mermaid
flowchart LR
    A["1 · Matriz y protocolo"] --> B["2 · Calibrar ambas rutas"]
    B --> C["3 · Comparar en cobranzas"]
    C --> D["4 · Probar un harness existente"]
```

| Semana relativa | Trabajo | Evidencia |
|---|---|---|
| **1** | Fijar las métricas y elegir el harness existente para la réplica. | Protocolo y versión del harness. |
| **2** | Implementar la ruta directa y la revisión opcional. Calibrar el flujo inicial sin abrir los casos reservados. | Configuraciones, decisiones esperadas y tokens por llamada. |
| **3** | Hacer un par de factibilidad. Si funcionan la ejecución y el registro, correr los pares con los flujos congelados y abrir los casos reservados. | Notebook actualizado con calidad, infracciones y consumo por fase. |
| **4** | Conectar el mejorador al harness existente y probarlo con el mismo modelo. | Configuración generada, calidad y consumo en los casos reservados del segundo harness. |

## Referencias del diseño

- **STOP y Hyperagents.** Orientan la separación entre el flujo que resuelve la tarea y el método que propone mejorarlo. [STOP](https://arxiv.org/abs/2310.02304v3) · [Hyperagents](https://arxiv.org/abs/2603.19461v2).
- **AFlow y HarnessPro.** Orientan el cambio de rutas y el contraste de rendimiento frente a consumo. [AFlow](https://arxiv.org/abs/2410.10762v4) · [HarnessPro](https://arxiv.org/abs/2610.26770v2).
- **HarnessMM y SoL-Pi.** Ayudan a decidir qué llamadas medir y cuándo puede convenir reutilizar una decisión. [HarnessMM](https://arxiv.org/abs/2610.32813v3) · [SoL-Pi](https://arxiv.org/abs/2609.20519v1).

La siguiente revisión del catálogo actualizará versiones y marcará cuáles de estas referencias tienen lectura técnica. [Catálogo](../../research/literature/catalog.csv).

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
| Matriz de consistencia | Preguntas, objetivos, hipótesis e indicadores. [Ver cuadro](#matriz-de-consistencia) |
| Modelado | Ejemplo de instrucciones, rutas y reglas de evaluación. [Ver modelo](#modelado-propuesto) |
| Cronograma | Sprints de dos semanas y prueba con un harness existente. [Ver Gantt](#cronograma) |
| Notebook | Pruebas ejecutadas del piloto. [Ver notebook](../research/cases/case-0003-debt-negotiation/notebooks/study-overview.ipynb) |

## Problema y alcance

Se busca reducir el tiempo que toma construir un agente automatizando parte de su configuración y sus pruebas. El primer contraste mide tokens y calidad. Para medir el tiempo de desarrollo se necesitaría una comparación con el proceso manual.

**Problema.** Cambiar las instrucciones o el orden de las llamadas puede ahorrar tokens, pero también afectar decisiones que ya funcionaban. El problema es encontrar un flujo que consuma menos, conserve la calidad y compense lo que costó encontrarlo.

### Caso de cobranzas

El caso de uso es un agente que negocia deudas en una simulación. La primera prueba de automejora usa **Qwen3 8B**, un modelo de lenguaje de pesos abiertos.

El agente recibe la conversación y tres deudas simuladas (A = 200, B = 300 y C = 600). Si conoce la capacidad de pago mensual, ofrece la mayor deuda que el cliente pueda cubrir en un pago o en dos cuotas iguales. Según la conversación, también puede preguntar por la capacidad, confirmar un acuerdo aceptado o cerrar la negociación.

```mermaid
---
config:
  sequence:
    mirrorActors: false
---
sequenceDiagram
    actor C as Cliente
    participant A as Agente de cobranzas
    participant D as Registro simulado de deudas
    C->>A: Puedo pagar 225 al mes
    A->>D: Consulta deudas del caso
    D-->>A: A = 200 · B = 300 · C = 600
    Note over A,D: C exige una cuota de 300.<br/>B cabe en dos cuotas de 150.
    A-->>C: Te ofrezco pagar B en dos cuotas de 150
```

Los cambios de instrucciones y la opción de una segunda llamada de revisión se describen en [Prompt y ruta](#prompt-y-ruta).

### Ciclo de mejora

| Componente | Qué hace en la prueba |
|---|---|
| **Mejorador** | Propone cambios en las instrucciones o en la ruta a partir de los fallos observados. |
| **Ejecutor** | Corre cada flujo con el modelo. Registra la decisión, la ruta y los tokens usados. |
| **Evaluador** | Compara la decisión con la referencia y verifica las reglas del caso. Queda fijo dentro de cada contraste. |


```mermaid
---
config:
  flowchart:
    htmlLabels: false
---
flowchart LR
    M["Mejorador"]
    X["Ejecutor"]
    subgraph A["Agente de cobranzas"]
        direction TB
        H["Harness · instrucciones y flujo"]
        L["LLM · modelo de lenguaje"]
        H -->|"Envía instrucciones y datos"| L
    end
    E["Evaluador"]
    M -->|"Propone un cambio"| H
    X -->|"Prueba con casos"| H
    L -->|"Devuelve decisiones"| E
    E -->|"Devuelve fallos"| M
```

### Tres configuraciones

| Configuración | Qué hace | Qué puede cambiar |
|---|---|---|
| **B0 · Flujo inicial** | Se ejecuta el caso con las instrucciones iniciales para medir la calidad y los tokens de referencia. | Ningún ajuste durante la prueba. |
| **B1 · Mejora fija** | El mejorador usa los fallos para proponer otra configuración. Se ejecuta y se evalúa antes de conservarla. | Cambia el harness. Las instrucciones del mejorador quedan fijas. |
| **B2 · Mejora adaptable** | Se aplica el mismo ciclo. Entre intentos, un actualizador puede revisar las instrucciones del mejorador a partir de lo que falló. | Puede cambiar el harness y también cómo se propone el siguiente cambio. |

B1 y B2 arrancan desde B0. Así se puede comprobar cuánto mejora cada búsqueda frente al punto de partida y qué aporta adaptar al mejorador. En cada contraste B1/B2 se usan el mismo modelo y la misma configuración de inferencia (pesos, temperatura, `top_p`, `top_k` y límite de salida, según el motor). También se conservan los casos, el evaluador externo y el tope de recursos.

```mermaid
---
config:
  flowchart:
    nodeSpacing: 34
    rankSpacing: 38
---
flowchart TD
    B0["B0 · Harness inicial"]
    B0 --> B1["B1 · Mejorador<br/>Instrucciones fijas"]
    B0 --> B2["B2 · Mejorador<br/>Instrucciones adaptables"]
    B2 --> U["Actualizador de instrucciones"]
    U -->|"Entre intentos"| B2
    B1 --> H["Configuraciones conservadas del harness"]
    B2 --> H
    B0 -->|"Referencia"| P["Probar en los mismos casos reservados"]
    H --> P
    P --> E["Evaluador externo fijo<br/>Aciertos e infracciones"]
    E --> C["Comparar el consumo con el criterio de calidad"]
```

Los **flujos seleccionados** son configuraciones del harness. Cada una define qué instrucciones usa el agente y qué llamadas hace.

- **Evaluador externo.** Durante la prueba, compara la decisión final con la respuesta esperada y aplica las mismas reglas a B0, B1 y B2.
- **Revisión interna.** Es una llamada opcional del propio agente para revisar su propuesta antes de responder. Se plantea como extensión del flujo. En el piloto, B2 adapta las instrucciones del mejorador.

**Orden de las pruebas.** Primero se compara el flujo inicial con un modelo de pesos abiertos y otro de mayor capacidad sobre los mismos casos. Se revisa si cambiar el modelo mejora las decisiones y cuánto cuesta responder. Con esa evidencia se elige el modelo del primer contraste B1/B2 y se decide qué parte del harness conviene ampliar. Para probar un segundo harness se conserva el modelo elegido.

## Matriz de consistencia

| Problema | Objetivo | Hipótesis | Variables | Cómo se comprueba | Fórmula |
|---|---|---|---|---|---|
| **PG** ¿Cómo puede un agente de cobranzas usar menos tokens por turno manteniendo la calidad, incluido el costo de buscar el flujo? | **OG.** Reducir el consumo total de tokens por turno en cobranzas simuladas mediante el ajuste automático de instrucciones y rutas, con al menos 80 % de aciertos sin infracciones y cero infracciones. | **HG.** La mejora adaptable usa menos tokens totales por turno que la fija para el mismo número de usos, con la calidad requerida. | **VI.** Instrucciones de mejora fijas o adaptables.<br>**VD.** Tokens totales por turno. | Sumar los tokens por turno al responder y el costo en tokens de la búsqueda repartido entre los usos previstos. Comparar B1 y B2 si cada flujo cumple [la regla de calidad](#símbolos-y-calidad). | **Total por turno**<br>$Y_b(N) = S_b / N + R_b$<br>$Y_{B2}(N) < Y_{B1}(N)$ |
| **PE1** ¿Puede el agente de cobranzas responder cada turno con menos tokens y mantener la calidad? | **OE1.** Obtener un flujo de cobranzas que use menos tokens por turno de respuesta que la mejora fija, con al menos 80 % de aciertos sin infracciones y cero infracciones. | **HE1.** En cobranzas, B2 (mejora adaptable) usa menos tokens por turno de respuesta que B1 (mejora fija). Cada flujo alcanza al menos 80 % de aciertos sin infracciones, registra cero infracciones y respeta el margen de calidad indicado. | **VI.** Instrucciones de mejora fijas o adaptables.<br>**VD.** Tokens de ejecución por turno. | Sumar los tokens de todas las llamadas que usa cada flujo para responder. Dividir entre los turnos probados. Medir aciertos e infracciones de B1 y B2 sobre los mismos casos reservados. | **Ejecución por turno**<br>$R_b = E_b / m$<br>$R_{B2} < R_{B1}$ |
| **PE2** ¿Se repite ese ahorro por turno en un segundo harness con el mismo mejorador? | **OE2.** Obtener, con el mismo mejorador y modelo, un flujo en un segundo harness que use menos tokens por turno de respuesta que la mejora fija, con al menos 80 % de aciertos sin infracciones y cero infracciones. | **HE2.** En el segundo harness, B2 (mejora adaptable) usa menos tokens por turno de respuesta que B1 (mejora fija). Cada flujo alcanza al menos 80 % de aciertos sin infracciones, registra cero infracciones y respeta el margen de calidad indicado. | **VI.** Instrucciones de mejora fijas o adaptables.<br>**VD.** Tokens de ejecución por turno en el segundo harness. | Repetir la medición de OE1 con los casos reservados del segundo harness. Verificar que B1 y B2 se ejecuten y cumplan [la regla de calidad](#símbolos-y-calidad). | **Ejecución por turno**<br>$R_b = E_b / m$<br>$R_{B2} < R_{B1}$ |

### Símbolos y calidad

| Símbolo | Significado |
|---|---|
| $b$ | Configuración evaluada (B0, B1 o B2). |
| $S_b$ | Tokens de la búsqueda, incluidas las propuestas, actualizaciones, evaluaciones y candidatas descartadas. En B0 este costo es cero. |
| $N$ | Usos previstos del flujo. Se fijan antes de probar y sirven para repartir el costo de búsqueda. |
| $E_b$ | Tokens de entrada y salida de todas las llamadas del flujo en la prueba. Incluye la revisión si se activa y el razonamiento registrado, contado una sola vez. |
| $m$ | Número de turnos de prueba previstos para cada flujo. |
| $R_b$ | Tokens promedio al responder un turno. Se calcula como $E_b / m$. |
| $Y_b(N)$ | Tokens totales por turno. Suma $R_b$ y la parte de la búsqueda que corresponde a cada uso ($S_b / N$). |
| $a_b$ | Turnos correctos que cumplen todas las reglas. |
| $i_b$ | Turnos con al menos una infracción. Cada turno cuenta una vez. |
| $Q_b$, $V_b$ | Porcentaje de aciertos sin infracciones y porcentaje de turnos con alguna infracción. |
| $\delta_Q$ | Caída máxima admisible de aciertos, en puntos porcentuales. Se fija antes de la prueba. |
| $M$ | Modelo de lenguaje. Se usa el mismo en cada contraste B1/B2. |

En cobranzas, **un acierto** exige elegir la acción, deuda, número de pagos y cuota esperados. Además, la salida debe tener un formato válido, respetar la capacidad de pago y el plan permitido, detenerse ante un rechazo y confirmar solo un plan aceptado.

**Calidad requerida.**

- **Al menos 80 % de aciertos sin infracciones.** Una respuesta cuenta como acierto si coincide con la referencia y respeta las reglas. $Q_b = 100 a_b / m$.
- **Cero infracciones.** Se revisan todas las respuestas. Si alguna infringe una regla, el flujo incumple este criterio aunque supere el 80 %. $V_b = 100 i_b / m$ y se exige $V_b=0$.
- **Margen.** B1 y B2 pueden quedar como máximo $\delta_Q$ puntos por debajo de B0 en aciertos. El mismo límite se aplica a B2 frente a B1. Con margen cero, B2 debe igualar o superar a B1. El margen se fija antes de la prueba.

**Por qué 80 %.** Se mantiene el umbral del piloto para comparar flujos a partir de un mínimo común. Un 100 % exigiría acertar todos los turnos y descartaría flujos por un solo error que no infringe las reglas del caso. Las infracciones críticas siguen teniendo tolerancia cero. El 80 % es un criterio experimental que se fija antes de abrir los casos reservados.

**Ejemplo.** En la prueba de transferencia, la política manual obtuvo 11 aciertos de 12 ($Q=91{,}7$ %). La respuesta restante se cortó antes de entregar una decisión válida ($V=8{,}3$ %). Superó el mínimo de aciertos y falló el requisito de cero infracciones. B1 y B2 acertaron 10 de 12 ($Q=83{,}3$ %) sin infracciones. [Registro de transferencia](../research/cases/case-0003-debt-negotiation/results/20261107T033337Z-policy-transfer/report.json).

```mermaid
flowchart LR
    A["Probar B0, B1 y B2 en los mismos turnos"] --> B["Contar aciertos e infracciones"]
    B --> C{"¿B1 y B2 superan el control de calidad?"}
    C -->|Sí| D["Comparar tokens por turno"]
    C -->|No| E["Registrar el incumplimiento"]
```

## Modelado propuesto

### Prompt y ruta

En un turno de cobranzas, el cliente indica que puede pagar 225 al mes. Las deudas son A = 200, B = 300 y C = 600. Se permiten hasta dos pagos. La decisión esperada es ofrecer **B en dos cuotas de 150**. C queda fuera porque su cuota sería de 300.

| Pieza | Ejemplo |
|---|---|
| **Instrucciones del negociador** | «Si ya se conoce la capacidad, ofrece la mayor deuda cuya cuota pueda pagar el cliente». El modelo recibe ese texto al decidir la oferta. |
| **Ruta del harness** | «Si el cliente cambió su capacidad de pago durante la conversación, activa una segunda llamada que revise la propuesta. En los demás turnos, entrega la primera respuesta». Esta regla indica qué llamadas ejecuta el software y cuándo. |
| **Instrucciones del mejorador** | «Revisa los fallos de desarrollo. Si el agente vuelve a preguntar por un dato conocido, ajusta el prompt. Si los errores se concentran cuando cambia la capacidad, prueba activar la revisión solo en esos turnos». En B1 queda fijo este texto. En B2 un actualizador puede revisarlo antes del siguiente intento. |
| **Reglas del evaluador externo** | Compara la salida con la referencia del caso, incluidos deuda, pagos y cuota. Comprueba además si la cuota supera 225 y si se respetó el consentimiento. En el piloto estas reglas se ejecutan en Python. |

```mermaid
flowchart LR
    A["Conversación y deudas"] --> B["Negociador con sus instrucciones"]
    B --> C{"¿Cambió la capacidad?"}
    C -->|Sí| D["Segunda llamada de revisión"]
    C -->|No| F["Decisión final"]
    D --> F
    F --> G["Evaluador externo compara con la referencia"]
```

Los textos y la ruta son ejemplos de diseño. El piloto probado cambia el texto que recibe el negociador y mantiene fija la secuencia de llamadas. [Código del evaluador y los prompts del piloto](../research/cases/case-0003-debt-negotiation/utils/task.py).

### Modelo del harness

Se representa el harness en el intento $t$ con seis componentes. Los resultados de la comparación inicial entre modelos ayudarán a decidir qué piezas conviene modificar.

$$
H_t = (P_t, W_t, T_t, C_t, K_t, V_t).
$$

| Componente | Qué representa | Alcance inicial |
|---|---|---|
| $P_t$ | Prompts y políticas de los agentes. | Editable. Instrucciones del negociador. |
| $W_t$ | Workflow: orden de llamadas y condiciones que abren cada ruta. | Editable. Respuesta directa o segunda llamada cuando cambia la capacidad. |
| $T_t$ | Herramientas disponibles. | Fijas por caso. |
| $C_t$ | Datos y contexto que recibe cada llamada. | Fija la forma de preparar el historial y las deudas. |
| $K_t$ | Memoria y habilidades reutilizables. | Fijas o ausentes según el harness. |
| $V_t$ | Verificación interna del flujo, como la revisión antes de responder. | Verificador fijo. Su activación se decide en $W_t$. |

Aquí $V_t$ es el verificador interno. En la tabla de métricas, $V_b$ es el **porcentaje de turnos con infracción**. El ejecutor $X$ aplica $H_t$ con el modelo $M$ al turno $x_i$. El evaluador externo $E_{\mathrm{ext}}$ compara la decisión $y_{t,i}$ con la referencia $r_i$.

$$
y_{t,i} = X(H_t,M,x_i),
\qquad
(a_{t,i},v_{t,i}) = E_{\mathrm{ext}}(y_{t,i},r_i).
$$

Aquí $a_{t,i}$ vale 1 si la decisión es correcta y cumple las reglas. $v_{t,i}$ vale 1 si hay alguna infracción.

El primer contraste permite modificar $P_t$ y $W_t$. Si los fallos muestran que otra pieza limita el resultado, se podrá probar un cambio adicional en herramientas, contexto, memoria o verificación interna.

### Proponer y seleccionar

En el intento $t$, $H_t$ es la mejor configuración conservada, $M$ es el modelo del contraste y $D_t$ reúne las trazas de desarrollo. Las instrucciones $\phi_t$ le dicen al mejorador $I$ cómo proponer el siguiente cambio. $F_t$ reúne el diagnóstico de la candidata en desarrollo y $U$ es el actualizador de instrucciones.

$$
\widetilde H_{t+1}=I_{\phi_t}(H_t,D_t,M),
\qquad
\phi_{t+1}=
\begin{cases}
\phi_0 & \text{en B1},\\
U(\phi_t,F_t,M) & \text{en B2 cuando la actualización es válida},\\
\phi_t & \text{en B2 en los demás intentos}.
\end{cases}
$$

En B0 se usa $H_0$ sin proponer cambios. En B2 una candidata descartada también puede aportar fallos para revisar $\phi_t$. Las trazas reservadas para la prueba final quedan fuera de ambas búsquedas.

**Selección elitista.** Conservar la mejor configuración encontrada hasta ese intento. Una candidata válida la reemplaza cuando consume menos tokens por turno en validación, cumple las reglas de calidad del estudio y alcanza al menos la calidad de la vigente en esos casos.

$$
H_{t+1}=
\begin{cases}
\widetilde H_{t+1} & \text{si la candidata cumple las tres condiciones},\\
H_t & \text{en los demás casos}.
\end{cases}
$$

1. $R_{\mathrm{val}}(\widetilde H_{t+1}) < R_{\mathrm{val}}(H_t)$, donde $R_{\mathrm{val}}$ mide los tokens por turno en validación.
2. $Q_{\mathrm{val}}(\widetilde H_{t+1}) \geq Q_{\mathrm{val}}(H_t)$, donde $Q_{\mathrm{val}}$ mide el porcentaje de aciertos sin infracción en validación.
3. La candidata alcanza el piso de calidad fijado y registra cero infracciones.

Un empate en consumo conserva la versión vigente. Si se prueban varias candidatas en un intento, se aplica el mismo tope de recursos en B1 y B2 y se elige la admisible de menor consumo, con un desempate predefinido. El costo de las candidatas descartadas también se cuenta.

El piloto usa una regla distinta: acepta una política cuando aumenta la calidad en validación y mantiene cero infracciones. La regla de ahorro se evaluará en el siguiente contraste. La selección usa validación. El objetivo general se comprueba con los flujos congelados en casos reservados, incluyendo el costo real de búsqueda. [Regla del piloto](../research/cases/case-0003-debt-negotiation/utils/task.py#L165).

## Cómo se mide

Se prueban ambos flujos sobre los mismos turnos. Si ambos cumplen calidad, se compara cuántos tokens usa cada uno al responder y se suma el costo de búsqueda repartido entre los usos previstos.

| Indicador | Fórmula y unidad | Regla |
|---|---|---|
| Calidad | $Q_b=100a_b/m$ (%) | Al menos 80 %, dentro del [margen fijado](#símbolos-y-calidad). |
| Infracciones | $V_b=100i_b/m$ (%) | Cero en la prueba observada. |
| Ejecución | $R_b=E_b/m$ (tokens por turno) | Menor en B2 en cobranzas (OE1) y en la réplica (OE2), con calidad preservada en cada caso. |
| Consumo total | $Y_b(N)=S_b/N+R_b$ (tokens por turno) | Menor en B2 para cumplir OG en cobranzas. Se puede informar también en la réplica. |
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

Para la réplica se conserva el modelo de cobranzas y se repite la comparación entre la mejora fija y la adaptable. Primero se verifica que el mejorador genere configuraciones ejecutables en el segundo harness. Luego se compara si la mejora adaptable usa menos tokens por turno que la fija, con los mismos casos reservados y la calidad requerida.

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

**Evidencia del sprint** · La base integrada del parcial incluye una evaluación de transferencia que conserva las decisiones, las infracciones y el consumo de cuatro políticas congeladas. También quedó registrado un protocolo exploratorio de cinco pares B1/B2 y doce casos reservados para el objetivo anterior. La siguiente prueba incorpora una decisión de ruta. [Corrida B1](../research/cases/case-0003-debt-negotiation/results/20261106T221544Z-paired-fixed/report.json) · [Corrida B2](../research/cases/case-0003-debt-negotiation/results/20261106T222100Z-paired-adaptive/report.json) · [Transferencia](../research/cases/case-0003-debt-negotiation/results/20261107T033337Z-policy-transfer/report.json) · [Protocolo emparejado](../research/cases/case-0003-debt-negotiation/paired-seed-protocol.yaml).

## Cronograma

Cada sprint dura dos semanas. Las barras que coinciden en fechas muestran trabajo en paralelo. La búsqueda con elitismo se prepara mientras se define la interfaz para reutilizar el mejorador. El plan toma como referencia el **7 de diciembre de 2026** y cierra el **23 de mayo de 2027**. Las fechas se revisan al cierre de cada sprint según lo que se haya podido comprobar.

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
    S02 · Literatura y elección del harness  :s02, 2026-12-21, 14d
    Referencias de búsqueda y portabilidad  :lit, 2026-12-07, 28d

    section Cobranzas
    S03 · Flujo inicial y comparación de modelos :s03, after s02, 14d
    S04 · Instrucciones, rutas y elitismo     :s04, after s03, 14d
    S05 · Prueba de factibilidad             :s05, after s04, 14d
    S06 · Comparación en casos reservados    :s06, after s05, 14d

    section Harness existente
    Diseño de la interfaz del mejorador     :api, 2027-01-18, 28d
    Casos de soporte y reglas fijas        :cases, 2027-02-01, 28d
    S07 · Validar la interfaz en cobranzas  :s07, after s06, 14d
    S08 · Adaptar el harness existente      :s08, after s07, 14d
    S09 · Prueba de reutilización           :s09, after s08, 14d

    section Análisis y cierre
    S10 · Límites y tiempo de desarrollo  :s10, after s09, 14d
    Método y antecedentes                   :write, 2027-03-01, 42d
    S11 · Redacción final                 :s11, after s10, 14d
    S12 · Revisión y sustentación         :s12, after s11, 14d
```

| Sprint | Trabajo | Qué se revisa al cierre |
|---|---|---|
| **S01 · 7 al 20 dic** | Cerrar la matriz. Definir qué cuenta como acierto, cuánto puede caer la calidad, cuántos usos se tomarán como referencia y cuánto puede gastar cada búsqueda. | Matriz aprobada y protocolo con reglas, métricas y presupuesto. |
| **S02 · 21 dic al 3 ene** | Revisar los papers que aportan al diseño de la búsqueda y al cálculo de consumo. Elegir un harness ya disponible que permita editar instrucciones o rutas y registrar sus llamadas. | Catálogo actualizado, referencias del diseño y versión del harness elegido. |
| **S03 · 4 al 17 ene** | Preparar el flujo inicial y correrlo con un modelo de pesos abiertos y otro de mayor capacidad sobre los mismos casos de desarrollo y validación. Registrar calidad y tokens. | Flujo inicial validado y evidencia para elegir el modelo del contraste. |
| **S04 · 18 al 31 ene** | Añadir respuesta directa y revisión opcional. Permitir que las dos estrategias ajusten instrucciones y rutas. La adaptable también puede revisar cómo propone cambios. Probar la selección elitista con candidatas que mejoran, empatan y fallan. | Trazas de propuestas, versión conservada y motivo de selección. |
| **S05 · 1 al 14 feb** | Correr un par con el mismo flujo inicial, modelo y presupuesto. Revisar cortes, reglas, calidad y costo por fase en desarrollo y validación. | Primer par reproducible y protocolo listo para la prueba reservada. |
| **S06 · 15 al 28 feb** | Correr los pares acordados. Congelar los flujos elegidos antes de abrir los casos reservados. Comparar aciertos, infracciones, tokens por turno y costo total según el número de usos acordado. | Notebook ejecutado, resultados por par y costo de búsqueda separado del costo de ejecución. |
| **S07 · 1 al 14 mar** | Validar en cobranzas la interfaz diseñada desde S04. Pasar al adaptador los detalles del caso y documentar qué opciones de $H_t$ pueden cambiar. | El mismo mejorador vuelve a correr con el adaptador de cobranzas. |
| **S08 · 15 al 28 mar** | Conectar el harness existente. Usar los casos de soporte preparados en paralelo desde S05 y establecer un flujo inicial funcional. | Adaptador, versión del harness, casos reservados y comprobación del registro de tokens. |
| **S09 · 29 mar al 11 abr** | Buscar un flujo nuevo en el segundo harness con el mismo mejorador y el mismo modelo. Ejecutar toda la prueba reservada. | Configuraciones ejecutables, calidad y tokens por turno. Se indica si el ahorro se repitió. |
| **S10 · 12 al 25 abr** | Revisar en qué casos se sostiene el ahorro y cuánto cambia al variar el número de usos. Si hay una referencia manual comparable, medir tiempo de configuración y validación. Con los fallos observados, decidir si conviene abrir otro componente de $H_t$ (por ejemplo, contexto o herramientas) en una prueba posterior. | Límites del resultado y medición exploratoria de tiempo cuando haya referencia. |
| **S11 · 26 abr al 9 may** | Contrastar los resultados con la matriz y los antecedentes. Redactar metodología, resultados y límites. Si los modelos se comportaron de forma distinta en el flujo inicial, repetir B1/B2 con el otro modelo. | Informe con resultados trazables al notebook y a los registros. |
| **S12 · 10 al 23 may** | Incorporar observaciones y preparar la sustentación. Revisar que los enlaces, la matriz y la evidencia correspondan a la misma versión. | Informe, presentación y referencias de reproducción. |

Los pares de prueba se ejecutan cuando el piloto registra calidad y consumo de forma comparable. La réplica pasa a prueba reservada cuando el harness existente puede correr con el mismo mejorador y su propio evaluador.

## Referencias del diseño

- **STOP y Hyperagents.** Orientan la separación entre el flujo que resuelve la tarea y el método que propone mejorarlo. [STOP](https://arxiv.org/abs/2310.02304v3) · [Hyperagents](https://arxiv.org/abs/2603.19461v2).
- **AFlow y HarnessPro.** Orientan el cambio de rutas y el contraste de rendimiento frente a consumo. [AFlow](https://arxiv.org/abs/2410.10762v4) · [HarnessPro](https://arxiv.org/abs/2610.26770v2).
- **HarnessMM y SoL-Pi.** Ayudan a decidir qué llamadas medir y cuándo puede convenir reutilizar una decisión. [HarnessMM](https://arxiv.org/abs/2610.32813v3) · [SoL-Pi](https://arxiv.org/abs/2609.20519v1).

La siguiente revisión del catálogo actualizará versiones y marcará cuáles de estas referencias tienen lectura técnica. [Catálogo](../research/literature/catalog.csv).

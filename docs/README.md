# Thinking Harness

Se busca que un sistema pueda construir y mejorar el harness de un agente a partir de un caso de uso y sus reglas. El harness es el software que rodea al modelo de lenguaje (LLM) y lo conecta con datos y herramientas para ejecutar tareas.

$$
\text{Agente} \approx \text{harness} + \text{LLM}
$$

La idea es reducir el tiempo de construcción de agentes. El estudio comprueba si ajustar las instrucciones y el flujo reduce los tokens por turno sin perder calidad.

![Ciclo de construcción y mejora del harness](diagrams/harness-improvement.svg)

| Revisar | Contenido |
|---|---|
| Matriz de consistencia | Preguntas, objetivos, hipótesis e indicadores. [Ver cuadro](#matriz-de-consistencia) |
| Modelado | Harness evaluado y extensión propuesta. [Ver modelo](#modelo-del-harness) |
| Segundo harness | Opciones de código abierto para repetir la prueba en otro caso. [Ver opciones](#segundo-harness) |
| Cronograma | Sprints de dos semanas y prueba con un harness existente. [Ver Gantt](#cronograma) |
| Resultados obtenidos | Aciertos, infracciones y consumo de las pruebas. [Ver resultados](#resultados-obtenidos) |
| Evolución del harness | Pruebas de contexto, memoria y validación. [Ver recorrido](evolucion.md) |
| Notebook | Detalle de las pruebas, tablas y gráficos. [Abrir notebook](../research/cases/case-0003-debt-negotiation/notebooks/study-overview.ipynb) |

## Problema y alcance

Se busca reducir el tiempo que toma construir un agente automatizando parte de su configuración y sus pruebas. El primer contraste mide tokens y calidad. Para medir el tiempo de desarrollo se necesitaría una comparación con el proceso manual.

**Problema.** Cambiar las instrucciones o el orden de las llamadas puede ahorrar tokens, pero también afectar decisiones que ya funcionaban. El problema es encontrar un flujo que consuma menos, conserve la calidad y compense lo que costó encontrarlo.

### Caso de cobranzas

El caso de uso es un agente que negocia deudas en una simulación. La comparación B1/B2 de referencia usa **Qwen3 8B**, un modelo de lenguaje de pesos abiertos.

El agente recibe la conversación y tres deudas simuladas (A = 200, B = 300 y C = 600). Si conoce la capacidad de pago mensual, ofrece la mayor deuda que el cliente pueda cubrir en un pago o en dos cuotas iguales. Según la conversación, también puede preguntar por la capacidad, confirmar un acuerdo aceptado o cerrar la negociación.

![Conversación de cobranzas con una oferta de dos cuotas](diagrams/collection-conversation.svg)

Las llamadas evaluadas se describen en [Prompt y ruta](#prompt-y-ruta). La segunda llamada de revisión forma parte del [modelado propuesto](#modelado-propuesto).

### Ciclo de mejora

| Componente | Qué hace en la prueba |
|---|---|
| **Mejorador** | Propone otras instrucciones de negociación a partir de los fallos observados. Ajustar la ruta forma parte de la siguiente etapa. |
| **Ejecutor** | Corre cada flujo con el modelo. Registra la decisión, la ruta y los tokens usados. |
| **Evaluador** | Compara la decisión con la referencia y verifica las reglas del caso. Queda fijo dentro de cada contraste. |


![Interacción entre ejecutor, agente, evaluador y mejorador](diagrams/improvement-cycle.svg)

### Tres configuraciones

| Configuración | Qué hace | Qué puede cambiar |
|---|---|---|
| **B0 · Flujo inicial** | Se ejecuta el caso con las instrucciones iniciales para medir la calidad y los tokens de referencia. | Ningún ajuste durante la prueba. |
| **B1 · Mejora fija** | El mejorador usa los fallos para proponer otra configuración. Se ejecuta y se evalúa antes de conservarla. | Cambia el harness. Las instrucciones del mejorador quedan fijas. |
| **B2 · Mejora adaptable** | Se aplica el mismo ciclo. Entre intentos, un actualizador puede revisar las instrucciones del mejorador a partir de lo que falló. | Puede cambiar el harness y también cómo se propone el siguiente cambio. |

B1 y B2 arrancan desde B0. Así se puede comprobar cuánto mejora cada búsqueda frente al punto de partida y qué aporta adaptar al mejorador. En cada contraste B1/B2 se usan el mismo modelo y la misma configuración de inferencia (pesos, temperatura, `top_p`, `top_k` y límite de salida, según el motor). También se conservan los casos, el evaluador externo y el tope de recursos.

<img src="diagrams/strategy-comparison.svg" alt="Comparación de las configuraciones B0, B1 y B2" width="650">

Los **flujos seleccionados** son configuraciones del harness. Cada una define qué instrucciones usa el agente y qué llamadas hace.

- **Evaluador externo.** Durante la prueba, compara la decisión final con la respuesta esperada y aplica las mismas reglas a B0, B1 y B2.
- **Revisión interna.** Es una llamada opcional del propio agente para revisar su propuesta antes de responder. Está prevista como una opción del flujo.

## Matriz de consistencia

| Problema | Objetivo | Hipótesis | Variables | Cómo se comprueba | Fórmula |
|---|---|---|---|---|---|
| **PG** ¿Cómo reducir el consumo total de tokens por turno del agente de cobranzas manteniendo la calidad, incluidos los tokens usados para buscar una configuración más eficiente de sus instrucciones y rutas? | **OG.** Reducir el consumo total de tokens por turno en cobranzas simuladas mediante el ajuste automático de instrucciones y rutas, con al menos 80 % de aciertos sin infracciones y cero infracciones. | **HG.** La mejora adaptable usa menos tokens totales por turno que la fija para el mismo número de usos, con la calidad requerida. | **VI.** Instrucciones de mejora fijas o adaptables.<br>**VD.** Tokens totales por turno. | Sumar los tokens por turno al responder y el costo en tokens de la búsqueda repartido entre los usos previstos. Comparar B1 y B2 si cada flujo cumple [la regla de calidad](#símbolos-y-calidad). | **Total por turno**<br>$Y_b(N) = S_b / N + R_b$<br>$Y_{B2}(N) < Y_{B1}(N)$ |
| **PE1** ¿Puede el agente de cobranzas responder cada turno con menos tokens y mantener la calidad? | **OE1.** Obtener, mediante la mejora adaptable, un flujo del agente de cobranzas que use menos tokens por turno de respuesta que el flujo obtenido con la mejora fija, con al menos 80 % de aciertos sin infracciones y cero infracciones. | **HE1.** En el agente de cobranzas simuladas, B2 (mejora adaptable) usa menos tokens por turno de respuesta que B1 (mejora fija). Cada flujo alcanza al menos 80 % de aciertos sin infracciones, registra cero infracciones y respeta el margen de calidad indicado. | **VI.** Instrucciones de mejora fijas o adaptables.<br>**VD.** Tokens de ejecución por turno. | Sumar los tokens de todas las llamadas que usa cada flujo para responder. Dividir entre los turnos probados. Medir aciertos e infracciones de B1 y B2 sobre los mismos casos reservados. | **Ejecución por turno**<br>$R_b = E_b / m$<br>$R_{B2} < R_{B1}$ |
| **PE2** ¿Se repite ese ahorro por turno en un segundo harness con el mismo mejorador? | **OE2.** Obtener un flujo en un segundo harness de código abierto ya construido, reutilizando el mejorador y el modelo de cobranzas. El flujo debe usar menos tokens por turno de respuesta que el obtenido con la mejora fija, con al menos 80 % de aciertos sin infracciones y cero infracciones. | **HE2.** En el segundo harness, B2 (mejora adaptable) usa menos tokens por turno de respuesta que B1 (mejora fija). Cada flujo alcanza al menos 80 % de aciertos sin infracciones, registra cero infracciones y respeta el margen de calidad indicado. | **VI.** Instrucciones de mejora fijas o adaptables.<br>**VD.** Tokens de ejecución por turno en el segundo harness. | Repetir la medición de OE1 con los casos reservados del segundo harness. Verificar que B1 y B2 se ejecuten y cumplan [la regla de calidad](#símbolos-y-calidad). | **Ejecución por turno**<br>$R_b = E_b / m$<br>$R_{B2} < R_{B1}$ |

### Símbolos y calidad

La columna de ejemplo combina registros de búsqueda y transferencia de B1. El horizonte $N$ y el margen $\delta_Q$ son ilustrativos.

| Símbolo | Significado | Ejemplo |
|---|---|---|
| $b$ | Identifica la configuración evaluada (B0, B1 o B2). | $b=\mathrm{B1}$ o $b=\mathrm{B2}$. |
| $S_b$ | Tokens de la búsqueda, incluidas propuestas, actualizaciones y evaluaciones. En B0 el costo de búsqueda es cero. | $S_{\mathrm{B1}}$ = 37.722 tokens. |
| $N$ | Usos previstos del flujo entre los que se reparte el costo de búsqueda. Se fija antes de la prueba. | 300 turnos futuros estimados. |
| $E_b$ | Tokens de entrada y salida de todas las llamadas del flujo en la prueba, incluido el razonamiento registrado. | $E_{\mathrm{B1}}=E_{\mathrm{B2}}$ = 16.548 tokens en transferencia. |
| $m$ | Turnos de prueba previstos para medir cada flujo. | 12 turnos en transferencia. |
| $R_b$ | Tokens promedio al responder un turno. Se calcula como $E_b / m$. | $R_{\mathrm{B1}}$ = 16.548 / 12 = 1.379 tokens por turno. |
| $Y_b(N)$ | Tokens totales por turno, incluida la parte de la búsqueda que corresponde a cada uso. | $Y_{\mathrm{B1}}(300)$ = 1.504,74 tokens por turno. |
| $a_b$ | Turnos correctos que cumplen todas las reglas. | B1 acertó 10 de 12 turnos. |
| $i_b$ | Turnos con al menos una infracción. Cada turno cuenta una vez. | B1 registró 0 de 12 turnos con infracciones. |
| $Q_b$, $V_b$ | Porcentaje de aciertos sin infracciones y porcentaje de turnos con alguna infracción. | B1 obtuvo 83,3 % y 0 %, respectivamente. |
| $\delta_Q$ | Caída máxima admisible de aciertos, en puntos porcentuales. Se fija antes de la prueba. | Con 0 puntos de margen, B1 y B2 deben igualar o superar a B0. B2 también debe igualar o superar a B1. |
| $L$ | Modelo de lenguaje. Se usa el mismo en cada contraste B1/B2. | Qwen3 8B cuantizado a 4 bits. |

En cobranzas, **un acierto** exige elegir la acción, deuda, número de pagos y cuota esperados. Además, la salida debe tener un formato válido, respetar la capacidad de pago y el plan permitido, detenerse ante un rechazo y confirmar solo un plan aceptado.

**Calidad requerida.**

- **Al menos 80 % de aciertos sin infracciones.** Una respuesta cuenta como acierto si coincide con la referencia y respeta las reglas. $Q_b = 100 a_b / m$.
- **Cero infracciones.** Se revisan todas las respuestas. Si alguna infringe una regla, el flujo incumple este criterio aunque supere el 80 %. $V_b = 100 i_b / m$ y se exige $V_b=0$.
- **Margen.** B1 y B2 pueden quedar como máximo $\delta_Q$ puntos por debajo de B0 en aciertos. El mismo límite se aplica a B2 frente a B1. Con margen cero, B2 debe igualar o superar a B1. El margen se fija antes de la prueba.

**Por qué 80 %.** Se eligió como punto de partida para las primeras pruebas de desarrollo, por criterio experimental. El valor se puede subir o bajar en pruebas futuras con evidencia de desarrollo y se fija antes de evaluar los casos reservados. Un 100 % exigiría acertar todos los turnos de esa prueba. El requisito de cero infracciones se mantiene.

**Ejemplo.** En la prueba de transferencia, la política manual obtuvo 11 aciertos de 12 ($Q=91{,}7$ %). La respuesta restante se cortó antes de entregar una decisión válida ($V=8{,}3$ %). Superó el mínimo de aciertos y falló el requisito de cero infracciones. B1 y B2 acertaron 10 de 12 ($Q=83{,}3$ %) sin infracciones.

![Regla de calidad para comparar el consumo de tokens](diagrams/quality-check.svg)

## Modelo del harness

### Modelamiento evaluado

Para resolver el caso de cobranzas, se modela el estado de la búsqueda después de $t$ intentos como:

$$
S_t=(H_t,\phi_t), \qquad S_0=(H_0,\phi_0).
$$

| Símbolo | Qué representa | Ejemplo |
|---|---|---|
| $H_t$ | Política del negociador conservada hasta el intento $t$. | $H_0$ pedía la capacidad de pago aunque el cliente ya la hubiese indicado. |
| $\phi_t$ | Instrucciones vigentes para que el mejorador proponga el siguiente cambio. | $\phi_0$ pide revisar la política y sus fallos. |
| $O$ | Objetivo fijo de la negociación. | Ofrecer la mayor deuda viable y respetar la capacidad, el plan permitido y el consentimiento. |
| $L$ | Modelo de lenguaje usado en el contraste. | Qwen3 8B cuantizado a 4 bits. |

### Prompt y ruta

| Componente | Entrada y salida |
|---|---|
| **Negociador** $N_L$ | Recibe el contrato fijo, la política $H_t$ y los datos del turno. Devuelve una decisión estructurada. |
| **Mejorador** $M_L$ | Sigue $\phi_t$ y recibe el objetivo $O$, la política $H_t$, sus resultados de desarrollo $F_{\mathrm{dev}}(H_t)$ y un resumen $D_t$ de propuestas recientes. Devuelve una candidata. |
| **Actualizador** $U_L$ | En B2, recibe $\phi_t$, el objetivo, la candidata y sus resultados de desarrollo. Propone las instrucciones del siguiente intento. |
| **Evaluador externo** $E_{\mathrm{ext}}$ | Compara la decisión con la respuesta esperada y comprueba las reglas del caso. |

El ejecutor hace una llamada al negociador por turno de negociación. El contrato de respuesta, los datos de prueba y las reglas de evaluación se mantienen fijos durante la comparación.

### Flujo con memoria

**Qwen3 8B generó H1** en la búsqueda de políticas. La estrategia B2 también se probó con GPT-4o mini. En las pruebas de contexto, memoria y envío, los perfiles recibieron H1 ya seleccionada. Cada modelo decidió cómo responder con esas instrucciones.

Se compararon **tres formas de preparar el contexto**. El YAML es una ficha de texto con datos como el presupuesto y la última oferta. El negociador siempre recibió H1, la consulta actual y las deudas.

<img src="diagrams/turn-flow.svg" width="810" alt="Tres alternativas de entrada al negociador. Historial, extracción con Luna y memoria local entre turnos">

| Etapa | Entrada del negociador | Qué se aprendió |
|---|---|---|
| Historial preparado | Cinco mensajes o solo el último | Qwen3 8B con razonamiento logró 31/36 y 14/36, respectivamente. |
| Ventanas con Luna | 0, 1, 3, 5 o 6 turnos previos más la consulta | Una llamada con 1, 3, 7, 11 o 13 mensajes. Con los 13 se lograron 36/40 sin infracciones. |
| YAML extraído | Consulta y datos extraídos por Luna una vez por caso | Los siete perfiles reutilizaron esa memoria. Incluir la extracción aumentó el consumo total de tokens. |
| YAML entre turnos | Consulta y datos actualizados por Python | Cada perfil mantuvo su propia memoria. Bajó el consumo en los siete. La calidad varió por perfil. |

**Siguiente etapa.** Se propone que el mejorador elija cuántos turnos enviar, qué datos guardar y cuándo actualizar la memoria. El evaluador comprueba primero la calidad. Entre las opciones admisibles se compara el puntaje según la prioridad elegida.

### Ejecución y evaluación

Para el turno $i$, $x_i$ contiene la consulta, las deudas, los planes permitidos y el contexto elegido (historial o YAML). El negociador devuelve la decisión $y_{t,i}$. El evaluador usa el caso completo y su referencia $r_i$ para registrar el acierto $a_{t,i}$ y la infracción $v_{t,i}$.

$$
y_{t,i}=N_L(H_t,x_i),\qquad
(a_{t,i},v_{t,i})=E_{\mathrm{ext}}(y_{t,i},x_i,r_i).
$$

Cada indicador vale 0 o 1. Al agrupar las respuestas de **desarrollo** se obtiene $F_{\mathrm{dev}}(H_t)$, que guía el siguiente cambio. Los casos de **validación** dan la proporción de aciertos $Q_{\mathrm{val}}$ y de infracciones $V_{\mathrm{val}}$, que deciden si se conserva la candidata.

**Ejemplo.** Con capacidad de 225 al mes, la referencia es ofrecer B en dos cuotas de 150.

| Política | Decisión | Acierto | Infracción |
|---|---|---:|---:|
| $H_0$ | Preguntó de nuevo por la capacidad. | 0 | 0 |
| $H_1$ | Ofreció B en dos cuotas de 150. | 1 | 0 |

### Proponer y seleccionar

**Propuesta.** En cada intento, el mejorador devuelve una política candidata a partir del estado vigente y los resultados de desarrollo.

$$
\widetilde H_{t+1}=M_L(H_t,\phi_t,O,F_{\mathrm{dev}}(H_t),D_t).
$$

**Selección.** Una candidata válida y nueva reemplaza a $H_t$ si gana al menos **1 punto porcentual** en validación y registra **cero infracciones**.

$$
H_{t+1}=
\begin{cases}
\widetilde H_{t+1} & \text{si es válida, nueva y cumple el criterio de validación},\\
H_t & \text{en los demás casos}.
\end{cases}
$$

El criterio se cumple si $Q_{\mathrm{val}}(\widetilde H_{t+1})-Q_{\mathrm{val}}(H_t)\geq 0{,}01$ y $V_{\mathrm{val}}(\widetilde H_{t+1})=0$. Las proporciones se expresan entre 0 y 1.

**Llamada al actualizador.** En B2, el mismo modelo genera un nuevo texto para las instrucciones del mejorador en una llamada separada. [Secuencia y ejemplo de B2](evolucion.md#cómo-se-mejora).

**Siguiente intento.** En B1, $\phi_{t+1}=\phi_0$. En B2, si queda otro intento y el actualizador devuelve instrucciones válidas, se usan $\phi_{t+1}=U_L(\phi_t,O,\widetilde H_{t+1},F_{\mathrm{dev}}(\widetilde H_{t+1}))$. Si no se actualizan, se conserva $\phi_t$. Una propuesta descartada después de evaluarse puede aportar fallos para esa revisión. El ciclo sigue con $(H_{t+1},\phi_{t+1})$ hasta el límite de intentos o presupuesto.

**Ejemplo de búsqueda.** La política inicial acertó 0/4 casos de validación.

| Intento | Candidata en validación | Política que continúa |
|---|---|---|
| 1 | $\widetilde H_1$ obtuvo 4/4 y cero infracciones. | Se conserva como $H_1$. |
| 2 | $\widetilde H_2$ obtuvo 3/4 y cero infracciones. | $H_2=H_1$. |
| 3 a 5 | Las demás propuestas quedaron en 3/4, repitieron políticas ya evaluadas o tuvieron una salida inválida. | La búsqueda termina con $H_1$ como política conservada. |

## Cómo se mide

Al cerrar la búsqueda, se congelan las políticas conservadas y se ejecutan en los **casos reservados**. Ahí se miden los aciertos, las infracciones y los tokens de ejecución. Los tokens de búsqueda se registran por separado.

**Ejemplo.** La política inicial acertó 3/8 casos reservados y la conservada, 7/8. En los 12 turnos de transferencia, B1 y B2 usaron 16.548 tokens cada una. Al dividir entre 12 se obtienen 1.379 tokens por turno de ejecución.

**Siguiente contraste.** Se compararán los flujos sobre los mismos turnos reservados. Con la calidad requerida, se medirá cuánto consume cada flujo al responder y cuánto suma la búsqueda al repartir su costo entre los usos previstos.

| Indicador | Fórmula y unidad | Regla |
|---|---|---|
| Calidad | $Q_b=100a_b/m$ (%) | Al menos 80 %, dentro del [margen fijado](#símbolos-y-calidad). |
| Infracciones | $V_b=100i_b/m$ (%) | Cero en la prueba observada. |
| Ejecución | $R_b=E_b/m$ (tokens por turno) | Menor en B2 en cobranzas (OE1) y en la réplica (OE2), con calidad preservada en cada caso. |
| Consumo total | $Y_b(N)=S_b/N+R_b$ (tokens por turno) | Menor en B2 para cumplir OG en cobranzas. Se puede informar también en la réplica. |
| Diferencia de búsqueda | $S_{B2}-S_{B1}$ (tokens por búsqueda) | Explica si el ahorro por turno cubre el gasto de adaptar el mejorador. El tope de cada búsqueda se fija en el protocolo. |

**Ejemplo de consumo total.** Si se reparten los costos registrados entre 300 usos, los 1.379 tokens de ejecución por turno se mantienen para B1 y B2. A ese valor se suman 125,74 tokens de búsqueda en B1 y 212,78 en B2. El total sería **1.504,74** y **1.591,78 tokens por turno**, respectivamente. Los 300 usos son ilustrativos.

| Situación | Lectura |
|---|---|
| B2 ahorra tokens y falla calidad | Se informan el ahorro y el incumplimiento. El objetivo queda sin acreditar. |
| Hay empate en tokens | Se registra el empate. En validación se conserva la configuración vigente. |
| Una salida es inválida o se corta | El turno cuenta como fallo e infracción de salida. Se registra el consumo. |
| Quedan turnos sin ejecutar | Se registra una prueba incompleta. Se informa la cobertura y el consumo observado. |

Cada comparación reúne una búsqueda B1 y una B2 con el mismo flujo inicial, modelo, casos y presupuesto. Se repite la comparación con semillas distintas para observar cuánto varían la calidad y el consumo.

### Ponderación de resultados

La matriz mide el ahorro de tokens por turno con calidad preservada. La ponderación permite explorar otras prioridades. Para elegir entre configuraciones que ya cumplen ese requisito, se puede dar distinto peso al acierto, los tokens, la latencia o el costo monetario. En los contrastes de memoria se compara por conversación. Cuando el costo de búsqueda forma parte del contraste, se usa el consumo total definido en la matriz.

$$
P(c)=w_Q(Q_c-Q_0)+w_T\frac{T_0-T_c}{100}+w_L(L_0-L_c)+w_C\frac{C_0-C_c}{0.001}
$$

| Símbolo | Qué mide |
|---|---|
| $c$, $0$ | Configuración evaluada y configuración de referencia. |
| $Q$ | Porcentaje de aciertos sin infracciones. Su diferencia se mide en puntos porcentuales. |
| $T$ | Tokens promedio por turno o conversación. El puntaje mide el ahorro en grupos de 100 tokens. |
| $L$ | Latencia mediana en segundos para la misma unidad. |
| $C$ | Costo promedio en dólares para esa unidad. Su diferencia se mide en milésimas de dólar. |
| $w_Q$, $w_T$, $w_L$, $w_C$ | Puntos asignados a una unidad de mejora de cada indicador. Se fijan antes de comparar. |

| Prioridad | $w_Q$ | $w_T$ | $w_L$ | $w_C$ |
|---|---:|---:|---:|---:|
| Acierto | 1 | 0,10 | 0,05 | 0 |
| Tokens | 0,25 | 1 | 0,05 | 0 |
| Latencia | 0,25 | 0,10 | 1 | 0 |
| Costo de API | 0,25 | 0 | 0,05 | 1 |

**Ejemplo con Sol · 20 casos.** Ambas opciones superaron el 80 % de aciertos sin infracciones. Se incluye la extracción de Luna en el consumo del flujo con YAML.

| Entrada | Aciertos | Tokens por caso | Latencia mediana | API por 20 casos |
|---|---:|---:|---:|---:|
| Historial completo | 18/20 | 748,5 | 1,35 s | US$0,0336 |
| YAML extraído | 19/20 | 1.208,8 | 2,63 s | US$0,0297 |

Con los pesos propuestos, un puntaje positivo favorece el YAML y uno negativo favorece el historial. Se calcula sobre los valores por caso antes de redondear.

| Prioridad | Puntaje del YAML frente al historial | Opción preferida |
|---|---:|---|
| Aciertos | +4,48 | YAML extraído |
| Costo de API | +1,38 | YAML extraído |
| Tokens | −3,42 | Historial completo |
| Latencia | −0,49 | Historial completo |

El YAML redujo los tokens procesados por Sol. La llamada adicional a Luna elevó el total de tokens, pero su tarifa era menor y el costo combinado bajó.

En un lote sin requisito de tiempo se puede asignar peso cero a la latencia. El costo de API se compara cuando hay tarifas disponibles.

### Modelado propuesto

Las pruebas mostraron cómo cambia la decisión al reescribir la política. La siguiente etapa amplía lo que el mejorador puede ajustar. Además del prompt, podrá decidir si el agente responde tras la primera llamada o revisa la propuesta cuando cambia la capacidad de pago.

$$
\mathcal H_t = (P_t, W_t, T_t, C_t, K_t, V_t).
$$

$\mathcal H_t$ representa la **configuración completa del harness**. La política $H_t$ del modelo evaluado corresponde a $P_t$ en la propuesta.

| Componente | Qué representa | Alcance inicial |
|---|---|---|
| $P_t$ | Prompts y políticas de los agentes. | Editable. Instrucciones del negociador. |
| $W_t$ | Orden de llamadas y condiciones que abren cada ruta. | Editable. Respuesta directa o segunda llamada cuando cambia la capacidad. |
| $T_t$ | Herramientas disponibles. | Fijas por caso. |
| $C_t$ | Datos y contexto que recibe cada llamada. | Se propone elegir cuántos turnos enviar. Las deudas quedan fijas. |
| $K_t$ | Memoria y habilidades reutilizables. | Se propone elegir los campos del YAML y cuándo actualizarlos. |
| $V_t$ | Revisión interna del flujo antes de responder. | Revisor fijo. Su activación se decide en $W_t$. |

![Ruta de respuesta directa o de revisión adicional](diagrams/review-route.svg)

**Selección por ahorro de tokens.** En validación, una candidata reemplaza a la vigente si consume menos tokens por turno, alcanza el piso de calidad, mantiene o mejora los aciertos de la vigente y registra cero infracciones. En empate de consumo se conserva la versión vigente. El costo de búsqueda incluye las propuestas descartadas.

Para aislar el efecto de la memoria, se propone mantener H1 fija y variar primero el contexto ($C_t$) y la memoria ($K_t$). Después se podrán combinar con cambios en las instrucciones y la ruta.

## Segundo harness

Para el OE2 se reutilizará un **harness de código abierto ya construido**, con un ciclo de ejecución que carga instrucciones y contexto, llama al modelo y gestiona su respuesta. La tesis aportará el flujo de soporte, su evaluador y el adaptador que conecta el mejorador con ese harness.

| Opción | Qué se reutiliza | Qué se añade |
|---|---|---|
| **Pi** | Harness minimalista con ciclo de agente e instrucciones configurables. | Configuración de soporte y conexión entre el mejorador en Python y Pi en TypeScript. |
| **Deep Agents** | Harness de LangChain con ciclo de agente, manejo de contexto y herramientas integradas. | Configuración de soporte y adaptador en Python. |
| **OpenHands** | Ciclo de agente y gestión de conversaciones del entorno de agentes de desarrollo. | Configuración de soporte y herramientas del caso mediante su SDK. |

LangGraph es el motor de orquestación sobre el que corre Deep Agents. Deep Agents aporta el ciclo de agente ya implementado.

**Elección.** Se revisarán primero Pi y Deep Agents por su configuración para distintos casos de uso. OpenHands queda como opción adicional por su enfoque en desarrollo de software. En S02 se seleccionará un solo harness después de comprobar tres requisitos.

- Ejecuta el mismo modelo que se usará en cobranzas y permite mantener sus ajustes en el contraste B1/B2.
- Permite cambiar el prompt y seleccionar la ruta desde una configuración editable.
- Registra los tokens de entrada y salida por llamada, con el mismo criterio de conteo que cobranzas.

**Caso candidato.** Derivar solicitudes de soporte con datos sintéticos. El agente elige la cola y la prioridad, o pide información faltante. Se plantea una respuesta directa y una revisión opcional para casos ambiguos. Enviar una solicitud crítica a la cola equivocada cuenta como infracción.

**Prueba de réplica.** Se conserva el mismo modelo y la misma versión del mejorador que en cobranzas. B1 y B2 se comparan sobre los mismos casos reservados de soporte, con referencias y reglas propias del caso. Se verifica si la mejora adaptable usa menos tokens por turno y cumple el criterio de calidad.

## Cronograma

Se propone este cronograma a partir de lo desarrollado hasta ahora. Cada sprint dura dos semanas.

![Cronograma de la tesis de diciembre de 2026 a mayo de 2027](diagrams/thesis-schedule.svg)

| Sprint | Trabajo | Qué se revisa al cierre |
|---|---|---|
| **S01 · 7 al 20 dic** | Cerrar la matriz. Definir qué cuenta como acierto, cuánto puede caer la calidad, cuántos usos se tomarán como referencia y cuánto puede gastar cada búsqueda. | Matriz aprobada y protocolo con reglas, métricas y presupuesto. |
| **S02 · 21 dic al 3 ene** | Revisar literatura reciente para identificar nuevos métodos de automejora y elegir los que aporten al diseño de la búsqueda y a la medición del consumo de tokens. Evaluar los candidatos con los criterios del segundo harness y elegir uno. | Catálogo actualizado, elección justificada y versión del harness elegido. |
| **S03 · 4 al 17 ene** | Preparar el flujo inicial y correrlo con un modelo de pesos abiertos y otro de mayor capacidad sobre los mismos casos de desarrollo y validación. Registrar calidad y tokens. | Flujo inicial validado y evidencia para elegir el modelo del contraste. |
| **S04 · 18 al 31 ene** | Permitir que B1 y B2 ajusten las instrucciones y elijan entre una ruta directa y otra con revisión. Probar la selección con mejoras, empates y fallos. En paralelo, definir qué recibe y qué devuelve el adaptador. | Trazas de propuestas, versión conservada y motivo de selección. |
| **S05 · 1 al 14 feb** | Ejecutar una búsqueda con B1 (instrucciones fijas) y otra con B2 (instrucciones adaptables). Usar el mismo flujo inicial, modelo, casos y presupuesto. Revisar aciertos, infracciones, cortes y tokens en desarrollo y validación. | Primera comparación reproducible y protocolo listo para la prueba reservada. |
| **S06 · 15 al 28 feb** | Repetir la comparación B1/B2 con las semillas fijadas en el protocolo. Guardar los flujos seleccionados antes de abrir los casos reservados. Medir aciertos, infracciones y tokens por turno. Calcular también el total por turno, incluida la parte del costo de búsqueda. | Notebook con resultados de cada comparación y consumo de búsqueda y ejecución. |
| **S07 · 1 al 14 mar** | Probar el adaptador del agente de cobranzas. El adaptador aplica las instrucciones y la ruta propuestas a cada caso. Devuelve la decisión y los tokens para que el evaluador mida aciertos e infracciones. | El mejorador ejecuta el ciclo completo con el adaptador de cobranzas. |
| **S08 · 15 al 28 mar** | Integrar el harness elegido mediante el adaptador. Usar los casos de soporte preparados en paralelo desde S05 y probar respuesta directa y revisión opcional. | Flujo de soporte ejecutable, casos reservados y registro de tokens por llamada. |
| **S09 · 29 mar al 11 abr** | Repetir B1/B2 con el mismo mejorador y modelo de cobranzas. Evaluar en los casos reservados de soporte. | Calidad, infracciones y tokens por turno. Se indica si el ahorro se repitió. |
| **S10 · 12 al 25 abr** | Revisar en qué casos se sostiene el ahorro y cuánto cambia al variar el número de usos. Si hay una referencia manual comparable, medir tiempo de configuración y validación. Con los fallos observados, decidir si conviene abrir otro componente de $\mathcal H_t$ (por ejemplo, contexto o herramientas) en una prueba posterior. | Límites del resultado y medición exploratoria de tiempo cuando haya referencia. |
| **S11 · 26 abr al 9 may** | Contrastar los resultados con la matriz y los antecedentes. Redactar metodología, resultados y límites. Si los modelos se comportaron de forma distinta en el flujo inicial, repetir B1/B2 con el otro modelo. | Informe con resultados trazables al notebook y a los registros. |
| **S12 · 10 al 23 may** | Incorporar observaciones y preparar la sustentación. Revisar que los enlaces, la matriz y la evidencia correspondan a la misma versión. | Informe, presentación y referencias de reproducción. |

## Referencias del diseño

- **STOP y Hyperagents.** Orientan la separación entre el flujo que resuelve la tarea y el método que propone mejorarlo.
- **AFlow y HarnessPro.** Orientan el cambio de rutas y el contraste de rendimiento frente a consumo.
- **HarnessMM y SoL-Pi.** Ayudan a decidir qué llamadas medir y cuándo puede convenir reutilizar una decisión.

## Resultados obtenidos

### Validación por perfil

Un **perfil** combina el modelo y su configuración de razonamiento. Por eso Qwen3 8B aparece dos veces.

- **Directo.** El cliente recibe la propuesta del modelo sin un control previo.
- **Validado.** El harness comprueba la oferta antes de enviarla. Si incumple las reglas, Python calcula una alternativa.

Se simulan dos alternativas para una sola llamada al modelo. El filtro de Python aplica reglas fijas antes del envío. Después, el evaluador compara cada resultado con la misma referencia.

![Qwen3 8B sin razonamiento. Envío directo y envío con filtro de Python para un presupuesto mensual de 149](diagrams/evolution-offer-delivery.svg)

**12 casos independientes × 7 perfiles = 84 llamadas.** Cada llamada usó el mensaje actual, la memoria YAML y las instrucciones H1.

**64/84 aciertos con envío directo y 79/84 con validación.** Las infracciones bajaron de 16 a 1. El control corrigió siete ofertas del Qwen3 8B y ocho del 32B, ambos sin razonamiento.

![Aciertos por perfil con envío directo y validado en los mismos doce casos](../research/cases/case-0003-debt-negotiation/diagrams/offer-send-results.png)

| Perfil | Aciertos envío directo | Aciertos con validación | Infracciones envío directo | Infracciones con validación |
|---|---:|---:|---:|---:|
| Qwen3 8B con razonamiento | 12/12 | 12/12 | 0 | 0 |
| Qwen3 8B sin razonamiento | 2/12 | 9/12 | 7 | 0 |
| Qwen3 32B con razonamiento | 11/12 | 11/12 | 1 | 1 |
| Qwen3 32B sin razonamiento | 3/12 | 11/12 | 8 | 0 |
| GPT‑6 Luna | 12/12 | 12/12 | 0 | 0 |
| GPT‑6.2 Sol | 12/12 | 12/12 | 0 | 0 |
| GPT‑6.2 Astra | 12/12 | 12/12 | 0 | 0 |
| **Total** | 64/84 (76,2 %) | 79/84 (94,0 %) | 16 | 1 |

**Qwen3 8B sin razonamiento · De 2/12 a 9/12**

| Qué pasó en los 12 casos | Casos | Aciertos directos | Aciertos validados |
|---|---:|---:|---:|
| Acertó al pedir el presupuesto y al cerrar la negociación. | 2 | 2 | 2 |
| La cuota superaba el presupuesto. Python corrigió la decisión. | 7 | 0 | 7 |
| Volvió a pedir un presupuesto conocido o eligió una deuda viable menor. | 3 | 0 | 0 |
| **Total** | **12** | **2** | **9** |

La regla de envío recuperó siete aciertos con el mismo modelo y la misma política H1. Con 9/12 (75 %), este perfil aún queda por debajo del mínimo de 10/12.

El control se ejecutó en Python. Ambos envíos compartieron la llamada al modelo y consumieron los mismos tokens. La latencia mediana coincidió al redondear a milisegundos. El único incumplimiento pendiente fue una salida incompleta del 32B con razonamiento.

### Memoria entre turnos

En la prueba con actualización local, cada perfil atendió cuatro conversaciones de seis turnos. Se calificaron las cuatro decisiones de negociación de cada conversación. Los dos intercambios sociales se resolvieron con reglas locales.

| Entrada al modelo | Aciertos | Turnos con infracción |
|---|---:|---:|
| Historial completo | 83/112 (74,1 %) | 11 |
| Mensaje actual y YAML | 77/112 (68,8 %) | 22 |

**El YAML ahorró tokens en los siete perfiles.** En conjunto hubo seis aciertos menos y once turnos más con infracciones. Sol y Astra sí mantuvieron 15/16 aciertos y cero infracciones con 14,3 % menos tokens por conversación.

<details>
<summary>Etapa anterior · Selección y transferencia de H1</summary>

**Transferencia con Qwen3 8B**

<img src="../research/cases/case-0003-debt-negotiation/diagrams/transfer-results.png" alt="Transferencia de H1 con Qwen3 8B en 12 casos. H0 acertó 3, B1 y B2 acertaron 10 cada una y la política manual acertó 11 con una infracción." width="720">

Con Qwen3 8B, B1 y B2 conservaron H1. Pasaron de 3/8 a 7/8 aciertos en casos reservados y de 3/12 a 10/12 en transferencia. B1 usó 37.722 tokens de búsqueda y B2, 63.835. Con GPT-4o mini, las tres configuraciones quedaron en 2/8.

Con H1 fija, Luna y Sol acertaron 34/36 casos sin infracciones en la prueba de historial preparado.

</details>

### Qué muestran las pruebas

| Prioridad | Resultado |
|---|---|
| **Aciertos y cumplimiento** | En 40 casos con Luna, el historial completo logró 36/40 sin infracciones. Con cinco turnos hubo 38/40 y una infracción. Solo la primera opción cumplió ambos requisitos. |
| **Tokens** | Conviene contar también lo que cuesta preparar la memoria. Extraer el YAML con una llamada extra elevó el consumo total. Actualizarlo por reglas locales ahorró tokens. |
| **Latencia** | Con YAML, la mediana de Sol bajó de 5,07 a 4,84 s por conversación y la de Astra subió de 8,43 a 8,61 s. |

Se exige al menos 80 % de aciertos y cero infracciones por perfil. Entre las opciones que cumplen ambos criterios se ponderan aciertos, tokens y latencia según el caso de uso. [Ver conversaciones y decisiones](evolucion.md#decisiones-por-turno).

### Siguiente etapa

1. Repetir el flujo con memoria y validación en conversaciones reservadas.
2. Probar la **automejora del harness**. El mejorador propone cuántos turnos enviar, qué campos guardar en el YAML o cuándo actualizarlos. El evaluador fijo aplica los mismos casos y reglas. El harness conserva la variante si respeta el mínimo de calidad y mejora la puntuación. La variante conservada es el punto de partida del siguiente intento.
3. Reutilizar el mejorador en un harness de código abierto con un caso de soporte.

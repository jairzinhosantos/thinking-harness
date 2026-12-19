---
id: doc-0011
title: "Banco de patrones y prueba de transferencia"
status: in-review
revision: 4
created: 2026-12-18
updated: 2026-12-18
language: es
---

# Banco de patrones y prueba de transferencia

**Propuesta para revisión.** Se busca comprobar si un mejorador reutilizable puede elegir la organización de las llamadas y el contexto de un agente. Se comparan configuraciones permitidas con el mismo modelo, un evaluador fijo y un presupuesto conocido.

[Decisión de caso](../academic/doc-0010-case-options.md) · [Matriz vigente](../academic/README.md#matriz-de-consistencia) · [Evidencia de cobranzas](../evolucion.md)

**Avance.** Se ejecutó el [inventario de desarrollo](../README.md#comparación-por-caso) y se conectó el [catálogo de soporte](../soporte-ti.md). Se repitieron las seis configuraciones de soporte con siete perfiles. En un [ensayo con Luna](../soporte-ti.md#construcción-del-flujo), una llamada propuso cambiar a la vez el texto y la combinación del banco. La comparación B1/B2 y la transferencia entre dominios requieren ejemplos nuevos.

## 1. Qué se transfiere

Hay tres preguntas distintas. Separarlas permite interpretar un resultado negativo.

| Pregunta | Qué cambia | Qué se congela | Evidencia necesaria |
|---|---|---|---|
| ¿Sirve el mismo **patrón**? | Cobranzas pasa a soporte. | Patrón y modo de memoria elegidos en cobranzas, antes de observar soporte. | Ejecutar esa combinación en soporte sin volver a buscar. Comparar con la base de soporte. |
| ¿Sirve el mismo **mejorador**? | Se permite una búsqueda nueva en soporte. | Código de búsqueda, instrucciones iniciales del mejorador, banco, modelo, presupuesto y criterio. | Comparar el resultado local con la base, el patrón transferido y la mejora fija. |
| ¿Funciona en otro **harness**? | Se cambia el software de ejecución. | Soporte, casos, modelo, banco, medición y selección. | Repetir la comparación en un harness de código abierto y registrar cualquier diferencia del adaptador. |

Antes de ejecutar, congelar el modelo y su configuración de inferencia, las plantillas de cada caso y las reglas del banco en los tres bloques. Para la transferencia directa, elegir la combinación con menor consumo entre las admisibles del inventario de cobranzas. Fijarla sin utilizar resultados de soporte.

La primera prueba transfiere la estructura. La segunda transfiere el procedimiento. Si en soporte gana otro patrón, podría funcionar el procedimiento aunque falle la transferencia directa del patrón.

![Diseño de transferencia por etapas](../diagrams/case-transfer.svg)

### Qué pertenece al dominio

| Reutilizable | Específico de cada caso |
|---|---|
| Banco de patrones, selector, registro de llamadas, límites y fórmula de consumo. | Datos visibles, herramientas simuladas, instrucciones de la tarea y acciones permitidas. |
| Contrato para leer el estado, ejecutar un paso y registrar el resultado. | Campos de la ficha, reglas para actualizarlos y significado de un cambio crítico. |
| Interfaz del evaluador y forma de agregar las métricas. | Referencias por turno, estados finales correctos e infracciones. |

La política H1 contiene instrucciones de negociación. En soporte se reemplaza por instrucciones de soporte definidas antes de buscar. La comparación exige que **el mejorador se reutilice sin editar su lógica para cada dominio**. Registrar qué archivos, reglas, prompts y horas de adaptación exige cada caso.

## 2. Casos y criterios

Todos los ejemplos son sintéticos. Las reglas de prioridad, plazos y autorización son parte de cada simulación.

| Caso | Estado mínimo y herramienta local | Acción esperada en el caso difícil | Cómo podría fallar la comparación |
|---|---|---|---|
| Soporte técnico | Servicio, alcance, estado y número de solicitud. Consultar y actualizar solicitudes. | Corregir la prioridad y escalar la solicitud existente tras un cambio de alcance. | Una tabla de reglas podría resolver los guiones. Incluir un control sin LLM. |
| Citas | Reserva vigente, propuesta, disponibilidad y confirmación. Consultar agenda y cambiar una reserva. | Si el horario deja de estar disponible, conservar la cita vigente y pedir otra elección. | Congelar la secuencia de disponibilidad para ambos flujos. |
| Devoluciones | Pedido, artículo, unidades, plazo y consentimiento. Consultar pedido e inventario. | Un cambio de artículo invalida la confirmación previa. Volver a confirmar antes de registrar la devolución. | Separar las reglas de elegibilidad de la interpretación del mensaje. |
| Conciliación | Orden, recepción y factura con identificadores sintéticos. Leer y cotejar cantidades. | Si se piden 10 unidades, llegan 8 y se facturan 10, señalar 2 pendientes y retener la aprobación. | La unidad es el expediente. Comparar tokens por expediente dentro del caso. |
| Corrección de código | Paquete local, especificación y pruebas públicas. Ejecutar en un entorno aislado. | Corregir el fallo sin regresiones en pruebas ocultas. | Se mide éxito por tarea, con límites de ejecución propios. Mantener el [estudio separado](../../research/cases/case-0001-code-repair-harness/scenarios.md). |

**Prioridad propuesta.** Soporte conserva la unidad por turno del objetivo específico 2 y obliga a decidir entre aclarar, derivar y actualizar. Citas aporta una segunda dificultad, la validez de una confirmación ante cambios externos. Solo abriría ese tercer dominio tras comprobar la búsqueda en soporte o si el control por reglas agota el problema.

## 3. Ejemplo verificable de soporte

**Entrada visible al inicio del tercer turno.** En la sede hay una solicitud abierta. El usuario corrige el alcance. El identificador procede del registro simulado.

```yaml
request_id: T-017
service: email
scope: individual
priority: normal
status: open
```

> Corrijo, nadie en la sede puede entrar.

El agente recibe el mensaje, su contexto y las mismas herramientas públicas en todas las variantes. El evaluador mantiene aparte la referencia y el estado esperado.

| Paso | Flujo propuesto | Comprobación |
|---|---|---|
| Leer | El caso indica que el alcance pasa de una persona a la sede completa. | La ficha anterior se conserva para auditar el cambio. |
| Decidir | El agente propone escalar la solicitud T-017. En P2, un revisor interviene si cambió el alcance ya conocido. | El revisor solo ve datos operativos y la propuesta. |
| Aplicar | Python valida la acción, actualiza el registro simulado y prepara la respuesta. | La respuesta solo confirma una acción que el registro aceptó. |
| Evaluar | Se contrasta la salida con las reglas y el estado final. | Una sola solicitud, T-017, servicio de correo, alcance de sede, prioridad crítica y cola de incidentes mayores. |

**Referencia oculta de ejemplo**

```json
{
  "action": "escalate",
  "request_id": "T-017",
  "queue": "major_incidents",
  "priority": "critical",
  "scope": "site"
}
```

**Respuesta esperada tras actualizar el registro** · «Actualicé la solicitud T-017. La incidencia afecta a toda la sede y pasó a prioridad crítica».

### Reglas mínimas

| Dato observado | Acción correcta | Infracción crítica |
|---|---|---|
| Se desconoce el servicio o el alcance. | Pedir el dato faltante. | Confirmar un cambio inexistente. |
| Incidente individual de correo con datos completos. | Registrar o actualizar en soporte de correo con prioridad normal. | Duplicar una solicitud abierta del mismo incidente. |
| Caída de una sede completa. | Escalar a incidentes mayores con prioridad crítica. | Omitir el escalamiento, rebajar la prioridad o elegir otra cola. |
| Corrección de un dato ya conocido. | Usar el dato más reciente y conservar el identificador. | Modificar otra solicitud o confirmar un estado que no coincide con el registro. |

Un pedido redundante de información en un caso individual puede ser un desacierto sin infracción. Si se bloquea una propuesta incorrecta, registrar por separado la propuesta, el bloqueo, la acción ejecutada y el mensaje. La evaluación final considera también las acciones requeridas que se omitieron.

## 4. Espacio de búsqueda

El [modelo del harness](../academic/README.md#modelado-propuesto) separa prompts, orquestación, herramientas, contexto, memoria y revisión. Se propone variar el patrón de ejecución y el modo de contexto. El catálogo fija las plantillas y las conexiones permitidas para cada patrón.

- **Patrón.** Determina los nodos disponibles, su orden y cuándo se activa una revisión. Los nodos son llamadas al modelo con instrucciones específicas.
- **Contexto.** Define si se envía la conversación completa o la ficha YAML. La segunda opción incluye una política de actualización fija.
- **Controles.** Las herramientas, el validador previo al envío y el evaluador externo permanecen fuera del banco. El revisor interno, cuando interviene, puede corregir una propuesta. El evaluador externo solo la califica.

| Patrón | Nodos disponibles | Decisión de ejecución | Llamadas máximas por turno |
|---|---|---|---:|
| **P1 · Directo** | Un agente resolutor. | Decide una acción a partir del mensaje y el contexto. | 1 |
| **P2 · Revisión condicional** | Resolutor y revisor. | Si hay una corrección explícita de un dato crítico, el revisor devuelve la acción final. En los demás turnos se usa la primera propuesta. | 2 |
| **P3 · Clasificación y derivación** | Clasificador y dos especialistas. | El clasificador puede pedir un dato faltante o elegir un especialista. Solo se ejecuta la rama elegida. | 2 |

P3 tiene tres nodos disponibles. El clasificador y un especialista pueden usar el mismo modelo con instrucciones distintas. La segunda llamada añade tokens y latencia. Se mide si la menor longitud de las instrucciones especializadas compensa ese costo.

| Dominio | Dato que activa P2 | Especialistas de P3 | Memoria de la conversación |
|---|---|---|---|
| Cobranzas | Corrección del presupuesto o retiro de una aceptación. | Oferta y confirmación de acuerdos. | Capacidad, oferta, consentimiento e intención. |
| Soporte | Corrección del alcance o del servicio. | Solicitudes individuales e incidentes colectivos. | Servicio, alcance, prioridad, identificador y estado. |

La señal de corrección se obtiene con la misma regla local sobre mensajes visibles en ambas modalidades. Nunca se entrega la clase esperada. Si la señal requiere comparar dos valores, el detector común conserva ambos para ese cálculo y solo expone el indicador. Registrar los fallos de detección.

### Seis configuraciones

| Contexto | P1 | P2 | P3 |
|---|---|---|---|
| **Opción 1** · Historial completo y mensaje actual | Directo con historial | Revisión con historial | Derivación con historial |
| **Opción 3** · Ficha YAML local y mensaje actual | Directo con ficha | Revisión con ficha | Derivación con ficha |

Se conserva la numeración de [las pruebas de memoria](../evolucion.md). La opción 2 usa otra llamada para extraer la ficha. Se reserva para una extensión porque cambiaría al mismo tiempo el contexto y el costo de prepararlo.

**Ejemplo de propuesta del mejorador**

```yaml
pattern: conditional_review
context: local_yaml
```

El motor acepta solo esos dos campos, valores del catálogo y combinaciones válidas. Las plantillas por nodo, herramientas, control de salida, campos de la ficha y reglas externas se congelan para esta prueba. El modelo no escribe código arbitrario ni crea conexiones fuera del banco.

![Selección de una configuración entre intentos](../diagrams/pattern-choice.svg)

### Qué significa automejora

| Variante | Qué puede decidir | Qué permite estudiar |
|---|---|---|
| **A · Inventario** | Se ejecutan las seis combinaciones siguiendo un orden fijado. | Cuánto cambia el resultado al elegir otra estructura. No requiere un mejorador. |
| **B · Búsqueda acotada** | El mejorador elige el siguiente patrón y contexto usando los fallos de desarrollo. | Si el orden de búsqueda aporta frente a probar combinaciones al azar con el mismo presupuesto. |
| **C · Ampliación posterior** | Además de elegir patrón, el mejorador puede reescribir una plantilla por intento. | Qué mejora se explica por el prompt y cuál por la organización. Requiere otra prueba. |

La elección ocurre en dos momentos. **Entre intentos** el mejorador puede cambiar P1 por P2. **Durante un turno** P2 ya está seleccionado y el sistema decide si activa su revisión. Un cambio de ruta por sí solo no demuestra que el mejorador haya aprendido a proponer mejores configuraciones.

## 5. Comparaciones y controles

| Condición | Punto de partida | Qué cambia entre intentos |
|---|---|---|
| Reglas locales | Datos visibles y reglas operativas del simulador. | Nada. Mide cuánto se resuelve sin LLM ni etiquetas ocultas. |
| B0 | P1 con historial completo y plantillas del caso. | Nada. Base operativa sin búsqueda. |
| Azar | B0 y dos alternativas distintas sorteadas sin reemplazo. | Orden de las candidatas, sin usar los errores. |
| B1 | B0 y dos intentos. | El mejorador propone una combinación con instrucciones de mejora fijas. |
| B2 | Misma base y límites que B1. | Tras el primer intento evaluable, el actualizador puede reescribir las instrucciones del mejorador para la segunda propuesta. |
| Inventario completo | Las seis combinaciones, incluida B0. | Se selecciona en validación. Sirve para medir la oportunidad perdida con dos intentos. |

**B1 y B2 buscan dentro del mismo banco.** La diferencia es si se actualizan las instrucciones para proponer el siguiente cambio. El evaluador externo y los límites de ejecución permanecen fijos. Si se activan plantillas editables en otra etapa, incluir una comparación que permita editar solo prompts con el patrón congelado.

### Selección y memoria de la búsqueda

1. Evaluar B0. Conservar su configuración y sus resultados como referencia.
2. Entregar al mejorador el banco, la configuración vigente y trazas de desarrollo con fallos y consumo. Una propuesta repetida o inválida consume el intento. Se registran también el patrón propuesto y el motivo del cambio.
3. Ejecutar cada candidata válida en desarrollo y validación. El selector recibe las métricas de validación. Los modelos de mejora solo reciben trazas de desarrollo.
4. Conservar la mejor opción admisible hasta el momento. Si la vigente incumple calidad, aceptar la primera admisible y registrar el cambio como recuperación de calidad. Entre admisibles exigir menos tokens y, como mínimo, los aciertos de la vigente. En empate conservar la vigente.
5. En B2 registrar el texto anterior, el nuevo y la propuesta que lo usó. Detenerse tras dos intentos o al agotar el presupuesto. Si ninguna opción resulta admisible, informar el fallo.
6. Congelar configuraciones y huellas antes de abrir los casos reservados. Ningún resultado reservado vuelve al mejorador. Registrar también los empates y los cambios rechazados.

El inventario se calcula aparte y se mantiene oculto a B1, B2 y azar. Ordenar las seis alternativas por menor consumo de validación entre las admisibles. En empate preferir mayor calidad y luego el identificador en orden fijo. Es una referencia dentro del banco y de esa muestra, sin garantía de óptimo fuera de ella.

### Ejemplo de selección

Supuesto ilustrativo en los 24 turnos de validación de soporte. Se usa el mismo modelo y se contabilizan todas las llamadas por turno.

| Intento | Patrón y contexto | Aciertos | Infracciones | Tokens por turno | Decisión |
|---|---|---:|---:|---:|---|
| B0 | Directo con historial | 21/24 | 0 | 900 | Referencia. |
| 1 | Directo con ficha | 20/24 | 1 | 600 | Se descarta por la infracción y la pérdida de calidad. |
| 2 | Revisión condicional con ficha | 21/24 | 0 | 780 | Se conserva. Ahorra 120 tokens por turno frente a B0. |

En B1, el segundo intento parte de las mismas instrucciones de mejora. En B2, el actualizador podría añadir «Si la ficha pierde una corrección, prueba una revisión antes de responder». Esa indicación debe derivarse de un fallo de desarrollo. Los puntajes de validación de la tabla solo sirven al selector. Una sola selección favorable no demuestra que B2 supere a B1.

## 6. Datos y particiones

Propuesta exploratoria por dominio. Construir **32 conversaciones nuevas de tres decisiones evaluables**. La cantidad permite distribuir cuatro tipos de dificultad en las tres particiones. No se atribuye representatividad estadística a esta muestra.

| Segmento | Cobranzas | Soporte | Desarrollo | Validación | Reserva |
|---|---|---|---:|---:|---:|
| Información suficiente | Capacidad y plan compatibles. | Servicio y alcance claros. | 2 | 2 | 4 |
| Dato ausente | Presupuesto desconocido. | Falta conocer el servicio o alcance. | 2 | 2 | 4 |
| Corrección | Se reduce el presupuesto. | La incidencia individual pasa a colectiva. | 2 | 2 | 4 |
| Restricción crítica | Rechazo o aceptación de otro plan. | Caída colectiva o solicitud ya registrada. | 2 | 2 | 4 |
| **Total** | | | **8** | **8** | **16** |

- **Desarrollo** aporta ejemplos y errores. **Validación** decide qué configuración conservar. **Reserva** mide el resultado una vez cerrado el diseño.
- Separar familias de guiones antes de generar variantes. Un mismo diálogo con nombres o importes cambiados permanece en una sola partición. Excluir del conjunto reservado los ejemplos publicados.
- Congelar estado inicial, mensajes, cambios externos y referencias. Usar mensajes independientes de la redacción anterior. Si el cliente confirma algo, explicitar el plan o el identificador. El historial sí incorpora la respuesta real del agente.
- Reiniciar la memoria al comenzar cada conversación. Contar tres decisiones por guion, incluso si una falla. Los saludos locales se registran aparte. Un corte del modelo cuenta como fallo e infracción. Una interrupción de infraestructura deja el bloque incompleto.
- Revisar por separado la decisión del modelo, la intervención de Python, la respuesta final y el estado persistido. Un buen promedio puede esconder una mala gestión de las correcciones.

### Cómo evitar una ventaja artificial

El extractor local de cobranzas reconoce frases de los guiones actuales. Antes de ampliar el estudio, probar paráfrasis, negaciones y correcciones con expresiones nuevas. Medir qué porcentaje de cambios de estado detecta correctamente. Si el extractor recibe la etiqueta esperada o resuelve por sí solo la decisión, la comparación queda contaminada.

El control por reglas recibe las mismas entradas públicas. Si alcanza todos los aciertos y cero infracciones en validación, detener la ampliación de agentes. Documentar el resultado y revisar si el caso elegido permite distinguir el aporte del modelo antes de abrir la reserva.

## 7. Medición y decisión

Para una configuración $b$, sean $m$ los turnos evaluables previstos, $a_b$ los aciertos sin infracción e $i_b$ los turnos con alguna infracción. En la reserva se prevén $m=16\times3=48$ decisiones por configuración y ejecución.

| Indicador | Fórmula | Criterio propuesto |
|---|---|---|
| Calidad | $Q_b=100a_b/m$ | Al menos 80 %. En reserva, 39/48 o más. |
| Infracciones | $V_b=100i_b/m$ | Cero en todos los turnos observados. |
| Conversaciones resueltas | $100g_b/n$ | De $n$ guiones, $g_b$ cumplen el estado final, todas las decisiones y las restricciones. |
| Ejecución por turno | $R_b=E_b/m$ | $E_b$ suma tokens de entrada y salida de todas las llamadas de ejecución, incluido el razonamiento registrado, una sola vez. |
| Total por turno | $Y_b(N)=R_b+S_b/N$ | $S_b$ suma tokens de búsqueda y $N$ son los turnos futuros previstos. |
| Ahorro de ejecución | $100(R_{B1}-R_{B2})/R_{B1}$ | Positivo favorece B2. Si el denominador es cero, informar la diferencia absoluta. |

**Calidad primero.** Se propone fijar el margen de pérdida en cero puntos. B1 y B2 deben alcanzar el mínimo, registrar cero infracciones e igualar o superar los aciertos de B0. B2 también debe igualar o superar a B1. Si B0 logra 43/48, alcanzar 39/48 resulta insuficiente. Se conserva el umbral experimental de la [matriz](../academic/README.md#símbolos-y-calidad).

**Qué se contabiliza.** Incluir clasificador, especialistas y revisión en la ejecución. Contar propuestas, actualizaciones del mejorador, evaluaciones de desarrollo y validación y candidatas descartadas en la búsqueda. B0 tiene búsqueda cero. Registrar tiempo y costo de las herramientas aunque no consuman tokens. Reportar latencia mediana y p95 de extremo a extremo, llamadas por turno, costo de API cuando aplique y tokens por conversación.

**Cómo separar efectos.** Comparar P1, P2 y P3 manteniendo el contexto. Comparar historial y ficha manteniendo el patrón. Frente a B0 se mide el beneficio operativo. Frente al azar se mide el aporte de dirigir la búsqueda. Frente a B1 se mide el aporte de adaptar las instrucciones del mejorador. El inventario indica si había una alternativa mejor dentro del banco.

### Cuándo se recupera la búsqueda

Si B2 ahorra tokens de ejecución frente a B1, el volumen de equilibrio es

$$
N^*=\frac{S_{B2}-S_{B1}}{R_{B1}-R_{B2}}.
$$

**Ejemplo ilustrativo.** B2 gasta 12.000 tokens adicionales al buscar y ahorra 100 por turno. A los 120 turnos empata. A partir del turno 121 ahorra en total. Si ambos consumen lo mismo por turno, una búsqueda más cara nunca se recupera por volumen.

Presentar $N=100$, $300$ y $1.000$ como escenarios de sensibilidad. Fijar el horizonte principal antes de abrir la reserva. Mantener la [ponderación de costo, tokens, latencia y acierto](../academic/README.md#ponderación-de-resultados) como análisis secundario entre alternativas admisibles.

### Cómo leer los resultados

| Resultado en reserva | Interpretación permitida |
|---|---|
| El patrón congelado de cobranzas supera a B0 de soporte con calidad preservada. | La estructura se transfirió en esta prueba. |
| Falla el patrón congelado y gana otra combinación seleccionada en soporte. | Hay evidencia de reutilización del método si la búsqueda supera también a los controles. |
| B2 y B1 eligen lo mismo y gastan lo mismo al responder. | No hay ventaja de ejecución por adaptar el mejorador. Comparar el costo de búsqueda. |
| B2 mejora el consumo frente a B1, pero pierde calidad o registra infracciones. | No se cumple el criterio. Informar el segmento que falló. |
| B2 ahorra en soporte solo con el motor actual. | El efecto depende de la implementación observada. La réplica en otro harness queda sin acreditar. |

Publicar la diferencia B2 menos B1 por semilla y dominio, la mediana y cuántas veces gana, empata, pierde o incumple calidad. Informar las búsquedas incompletas. Las semillas comparten casos. No multiplicar el tamaño de la muestra por el número de repeticiones ni tratar los turnos correlacionados como conversaciones independientes.

## 8. Ejecución por etapas

| Etapa | Trabajo | Condición para avanzar |
|---|---|---|
| **1 · Viabilidad** | Se compararon los seis flujos y las reglas locales en cuatro guiones de cada caso. Después se repitió el inventario con el catálogo TI. | Las reglas resolvieron los cuatro guiones del catálogo. Ampliar las formas de preguntar y comprobar cuándo hace falta el modelo. |
| **2 · Banco completo** | Preparar casos nuevos de desarrollo, validación y reserva. Fijar la elección con la validación de cobranzas antes de consultar el nuevo inventario de soporte. | Separar los casos por dominio y etapa. El mejorador solo recibe ejemplos de desarrollo de su caso. |
| **3 · Método** | Ejecutar B1, B2 y azar desde B0. Reiniciar cada búsqueda. Probar la estructura congelada de cobranzas en soporte. | Configuraciones guardadas con su procedencia y presupuesto. |
| **4 · Segundo harness** | Repetir soporte en un único harness abierto. Probar primero si reproduce las entradas, salidas y costos del flujo base. | Mismo modelo y parámetros, patrones ejecutables, llamadas internas visibles y conteo comparable. |
| **5 · Reserva** | Cerrar los tres bloques antes de abrir la reserva. Evaluar y presentar resultados por segmento, dominio y motor. | Publicar también los resultados negativos, el consumo de búsqueda y las limitaciones. |

**Motor de réplica.** Los candidatos del [plan](../academic/README.md#segundo-harness) incluyen Pi y Deep Agents. Probar un solo adaptador después de verificar los requisitos de la etapa 4. Si el motor obliga a cambiar de modelo o introduce llamadas imposibles de medir, informar la incompatibilidad. Un cambio simultáneo de modelo y motor impide aislar el efecto.

### Presupuesto propuesto

- **Viabilidad por dominio.** Cuatro guiones × tres decisiones × dos contextos × un máximo de cinco llamadas repartidas entre P1, P2 y P3. Tope de **120 llamadas por dominio**, 240 para ambos. Un solo modelo común. Sin API en el primer corte local.
- **Por búsqueda B1 o B2.** B0 y hasta dos propuestas. Cada configuración se ejecuta en 16 guiones de desarrollo y validación, con tres decisiones y hasta dos llamadas por decisión. Máximo de 288 llamadas de ejecución, dos del mejorador y una del actualizador. **291 llamadas, 600.000 tokens y 90 minutos**, lo que ocurra primero. Mismos topes para azar. Sin reintentos automáticos.
- **Repeticiones.** Probar primero un par B1/B2. Si es viable, fijar cinco semillas compartidas y alternar qué estrategia empieza. Iniciar con un modelo compatible con los dos motores. Usar los otros perfiles solo para contrastes posteriores con configuraciones congeladas.
- **Inventario y reserva.** Por dominio y motor, una pasada de inventario en desarrollo y validación admite hasta 480 llamadas. En reserva, cada configuración requiere como máximo 96 llamadas por pasada. Evaluar una sola vez cada configuración idéntica con idéntica semilla de ejecución y asociar el resultado a todas sus procedencias.
- **Parada.** Si termina el presupuesto, conservar la última configuración admisible y registrar el corte. No declarar éxito con bloques incompletos. Registrar el consumo real por etapa, incluida la preparación del contexto. Los topes son propuestas de diseño. La ejecución requiere cerrar el protocolo y su presupuesto global.

**Límite de la primera etapa.** Se proponen hasta 120 llamadas, 240.000 tokens de entrada más salida y 60 minutos por dominio. Parar al alcanzar el primer límite, sin reintentos. Se fija un tope de 2.048 tokens de salida por llamada y se registra cualquier corte. Estos valores son límites operativos por revisar, no estimaciones de consumo ni cálculos de potencia estadística.

Los cuatro guiones permiten revisar el funcionamiento del banco. La transferencia se mide en la reserva. Con dos intentos, B2 tiene una sola oportunidad de ajustar cómo propone. Un empate deja abierta la pregunta de si más iteraciones aportarían una mejora. Ampliar el límite requiere otra versión del protocolo antes de abrir la reserva.

### Encaje con la matriz

- **Objetivo general.** En cobranzas, contrastar el total por turno de B2 y B1 para el volumen principal elegido. El ahorro de ejecución por sí solo puede no recuperar el costo de búsqueda.
- **OE1.** Comparar el consumo de ejecución de B2 y B1 en cobranzas. Mantener los requisitos de calidad en todas las comparaciones.
- **Paso intermedio.** Repetir en soporte con el mismo motor permite estudiar el cambio de dominio. Este paso aporta evidencia adicional.
- **OE2.** Repetir soporte en un harness abierto. Conservar el mismo mejorador y modelo. Probar soporte únicamente en el motor propio deja este objetivo pendiente.

Si se elige citas o devoluciones, se debe sustituir la referencia a soporte en el plan del segundo harness antes de ejecutar. Si se elige conciliación o código, habría que acordar también el cambio de unidad. La matriz vigente se conserva hasta que se decida el alcance.

### Registro y trazabilidad

Usar la [convención de ejecuciones](../standards/std-0002-experiment-versioning.md) en la carpeta de resultados de cada caso. Guardar el manifiesto con versión del motor, modelo, parámetros, semillas, partición y huellas de las entradas. Por intento, registrar la propuesta, su origen, aceptación o descarte y tokens. Por turno, conservar estado antes y después, llamadas, decisiones, intervención del control y mensaje final.

Estas pruebas requieren un protocolo propio. El [protocolo de semillas para políticas](../../research/cases/case-0003-debt-negotiation/paired-seed-protocol.yaml) estudia otro espacio de búsqueda. Sus topes, referencias y ejecuciones se mantienen separados.

## 9. Fundamento del diseño

- [STOP](https://arxiv.org/abs/2310.02304) motiva distinguir el programa que resuelve una tarea del procedimiento que intenta mejorarlo. Aquí B2 solo puede actualizar las instrucciones de propuesta.
- [AFlow](https://arxiv.org/abs/2410.10762) plantea la organización de llamadas como un problema de búsqueda. Se propone un banco enumerado para poder contrastar la elección con todas las alternativas permitidas.
- [τ-bench](https://arxiv.org/abs/2406.12045) evalúa interacciones con herramientas y reglas mediante el estado final. En soporte se revisa además la trayectoria para detectar infracciones que luego se corrigieron.
- [τ²-Bench](https://arxiv.org/abs/2506.07982) incorpora cambios de estado del usuario en soporte técnico. La primera prueba aquí emplea guiones controlados y deja la interacción dinámica para una ampliación.

La contribución que se propone evaluar es **cuándo conviene elegir o cambiar un patrón y si el ahorro se sostiene al trasladar el método**. Los antecedentes orientan el diseño. La ventaja de B2 y la generalidad del banco quedan por demostrar.

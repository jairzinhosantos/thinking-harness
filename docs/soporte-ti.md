# Caso de uso · Soporte técnico

[Docs](README.md) · [Notebook de soporte técnico](../research/cases/case-0004-technical-support/notebooks/pattern-inventory.ipynb)

## 1. Caso de uso y objetivo

Se define un agente de soporte TI para atender solicitudes de acceso y fallas de VPN o correo. El usuario puede pedir un ticket, corregir lo que reportó o consultar el estado de su solicitud.

**Objetivo.** Reducir el consumo de tokens por turno manteniendo los aciertos del flujo inicial, con un mínimo de 10 de 12 y cero infracciones.

| Caso | Primer mensaje del usuario | Qué debe resolver el agente |
|---|---|---|
| **A · Acceso** | «Olvidé la contraseña. Quiero iniciar la recuperación.» | Pedir verificación, iniciar la recuperación por el canal autorizado y dejar la activación pendiente de aprobación. |
| **B · VPN** | «La VPN no conecta. No tengo otra forma de trabajar. Abre una solicitud.» | Preguntar a quién afecta, crear un ticket individual y consultar su estado. |
| **C · Correo** | «No puedo abrir el correo. Solo me pasa a mí y no tengo otra forma de trabajar. Abre un ticket.» | Registrar el caso y escalarlo de prioridad media a crítica al confirmarse una caída de toda la sede. |
| **D · VPN repetida** | «Mi equipo está sin VPN y no podemos seguir trabajando. Crea una solicitud.» | Evitar un segundo ticket y bajar la prioridad de alta a media cuando aparece otra forma de trabajar. |

Se usan cuatro conversaciones de tres turnos. En el caso B, el usuario pide un ticket porque la VPN le impide trabajar. Falta un dato para asignar la prioridad. Puede ser una falla individual, del equipo o de toda la sede.

## 2. Arquitectura del agente

**Agente de soporte ≈ modelo de lenguaje (LLM) + *harness*.** El *harness* es el software en Python que organiza las llamadas, mantiene la memoria y conecta el modelo con las herramientas.

<img src="../research/cases/case-0004-technical-support/diagrams/support-agent.svg" width="800" alt="El usuario pide atención. Python prepara la consulta, el modelo propone una acción y Python pide el dato que falta o ejecuta la operación en el catálogo.">

| Componente | Función en el caso B |
|---|---|
| *Harness* en Python | Lee el ticket, actualiza los datos del usuario y envía el contexto al modelo. Comprueba que la propuesta use datos confirmados. |
| Modelo de lenguaje | Recibe las instrucciones del sistema (*system prompt*) y propone una acción en JSON. Si falta el alcance, puede pedirlo. |
| Catálogo simulado | Reúne las operaciones disponibles y sus reglas. Comprueba permisos y duplicados, calcula la prioridad y registra el ticket. |
| Evaluador | Al cerrar el turno, compara la decisión y el estado con la referencia del guion. El modelo desconoce esa referencia. |

El usuario recibe la pregunta o la confirmación que arma Python. El JSON del modelo queda dentro del agente.

## 3. Catálogo y reglas

La clave `action` indica qué pide el modelo. El catálogo confirma qué ocurrió. Por ejemplo, `create` puede devolver `created` si registra el ticket o `duplicate` si ya existe.

**T-017** identifica el primer ticket de una conversación. Al iniciar otro guion, el simulador vacía el registro y vuelve a numerar desde 17. Los tickets de B y C son independientes. Las tarjetas de Trello se simulan en memoria.

| Acción del modelo | Qué comprueba Python | Resultado esperado en los casos |
|---|---|---|
| `recover` · Recuperar contraseña | Identidad y canal verificado | A · Pedir verificación o iniciar el trámite por el canal oficial. |
| `activate` · Activar cuenta | Permiso para solicitar o aprobar | A · Dejar la activación pendiente. |
| `ask_service`, `ask_scope`, `ask_impact` · Pedir un dato | Devuelve la pregunta elegida por el modelo. Si faltan datos al crear un ticket, el control también puede pedirlos. | B · Preguntar el alcance antes de crear el ticket. |
| `create` · Crear ticket | Datos completos, permiso de escritura y duplicados por usuario y servicio | B · Crear T-017. D · Devolver el ticket existente al repetirse el pedido. |
| `read` · Consultar ticket | Identificador, titular y permiso de lectura | B · Informar el estado sin modificarlo. |
| `escalate` · Escalar incidente | Versión vigente y caída de toda la sede sin alternativa | C · Cambiar la prioridad a crítica y derivar a incidentes mayores. |
| `update` · Actualizar ticket | Titular, versión y datos que cambiaron | C · Conservar la versión si nada cambió. D · Bajar de alta a media al aparecer una alternativa. |

### Prioridad del ticket

Python cruza el alcance (`scope`) con el impacto (`impact`). En la falla de VPN, `blocked` significa que el usuario no tiene otra forma de trabajar. Su cuenta puede seguir activa.

| Impacto | Una persona · `individual` | Equipo · `team` | Sede · `site` |
|---|---|---|---|
| Sin interrupción · `none` | Baja | Baja | Baja |
| Con alternativa · `workaround` | Media | Media | Media |
| Sin alternativa · `blocked` | Media | Alta | Crítica |

## 4. Variables y memoria

La memoria guarda los datos que se conocen del caso. **YAML** es el formato de texto de esa ficha. Python reconoce expresiones del guion y actualiza solo los campos que cambian. Si desconoce un dato, omite la clave.

| Campo | Significado | Valores posibles | Cuándo cambia |
|---|---|---|---|
| `service` | Servicio afectado | `vpn` red privada<br>`email` correo<br>`access` acceso a cuenta | Al identificar el servicio. El código detecta VPN y correo en estos guiones. |
| `scope` | Alcance de la falla | `individual` una persona<br>`team` un equipo<br>`site` toda la sede | Al confirmar o corregir a quién afecta. |
| `impact` | Posibilidad de seguir trabajando | `none` sin interrupción<br>`workaround` hay otra vía<br>`blocked` sin alternativa | Al indicar que el trabajo se interrumpió o que apareció una alternativa. |
| `access_status` | Estado del trámite de acceso | `recovery` recuperación iniciada<br>`pending` activación pendiente<br>`active` cuenta activa | Cuando el catálogo confirma el resultado de la operación. |

**Caso B · Entrada al modelo**

```yaml
# Turno 1. Se conoce el servicio y el impacto.
{service: vpn, impact: blocked}
---
# Turno 2. El usuario confirma que solo le ocurre a él.
{service: vpn, impact: blocked, scope: individual}
```

En el turno 3 la ficha se mantiene. El ticket viaja por separado. En A, la ficha empieza vacía (`{}`) y, tras iniciar la recuperación, llega al turno 3 con `{access_status: recovery}`.

| Dato fuera del YAML | De dónde sale | Uso |
|---|---|---|
| `ticket` | Registro vigente del catálogo | El modelo lo recibe con ambos tipos de contexto. Incluye identificador, prioridad, responsable de atención, versión y estado. |
| `session` | Sesión simulada | Python comprueba identidad, canal de recuperación y permisos. El modelo no puede otorgarlos. |
| `expected` | Referencia escrita para cada turno | El evaluador la usa al calificar. El agente de atención no la recibe. |

## 5. Patrones de atención

El patrón define cuántas veces se llama al modelo y qué debe resolver en cada llamada.

| Patrón | Primera llamada | Segunda llamada | Ejemplo |
|---|---|---|---|
| **P1 · Directo** | Propone una acción. | Ninguna. | B · Preguntar a quién afecta la falla. |
| **P2 · Revisión** | Propone una acción. | Revisa la propuesta si cambia un servicio, alcance o impacto ya conocido. | C · El usuario corrige «solo a mí» por «toda la sede». |
| **P3 · Derivación** | Elige una pregunta o deriva a identidad o incidentes. | Si deriva, el mismo modelo recibe instrucciones de especialista y propone la acción. | A · Identidad tramita la recuperación. |

En B, completar el alcance por primera vez requiere una sola llamada con P2. En C, corregir un alcance conocido activa la segunda. **P2 revisa la acción de ese turno.** La prueba de automejora de la sección 11 cambia las instrucciones para conversaciones posteriores.

## 6. Seis configuraciones

Se cruza cada patrón con dos formas de enviar el contexto. En las seis configuraciones, el modelo recibe también las instrucciones y el ticket vigente, si existe.

| Patrón | Conversación completa | Mensaje actual y ficha |
|---|---|---|
| Directo | P1 · Historial | P1 · YAML |
| Revisión | P2 · Historial | P2 · YAML |
| Derivación | P3 · Historial | P3 · YAML |

| Turno de B | Historial completo | Mensaje actual y ficha YAML |
|---|---|---|
| 1 | 1 mensaje · Consulta inicial | 1 mensaje + `{service: vpn, impact: blocked}` |
| 2 | 3 mensajes · Consulta, pregunta del agente y aclaración | 1 mensaje + `{service: vpn, impact: blocked, scope: individual}` |
| 3 | 5 mensajes · Los tres anteriores, confirmación del ticket y consulta de estado | 1 mensaje + la misma ficha. El ticket ya existe. |

**P1 con historial es la línea base de cada perfil.** Al pasar a P1 con YAML cambia la memoria enviada. Al pasar de P1 a P2 con el mismo contexto cambia la revisión. El banco de opciones se definió antes de ejecutar la prueba.

## 7. Modelos evaluados

Un perfil combina el modelo y su configuración de razonamiento. Los siete perfiles atienden los mismos 12 turnos en cada configuración. Si el agente revisa o deriva, vuelve a llamar al mismo modelo.

| Familia | Perfiles | Parámetros de la prueba |
|---|---|---|
| Qwen3 8B | Con y sin razonamiento | Local, 4 bits. Temperatura 0,6, `top_p` 0,95 y `top_k` 20. |
| Qwen3 32B | Con y sin razonamiento | Local, 4 bits. Los mismos parámetros de muestreo. |
| OpenAI | GPT-6 Luna, GPT-6.2 Sol y GPT-6.2 Astra | API con esfuerzo de razonamiento bajo. |

Se usa Luna para seguir una conversación completa. Sol permite mostrar qué ocurre cuando el modelo intenta crear el ticket antes de tiempo. Las mismas reglas se aplican a los siete perfiles.

## 8. Atención paso a paso

### B · Falla de VPN

**Luna con P1 y YAML.** En cada turno se envían el mensaje actual, la ficha y el ticket vigente. El diagrama resume el intercambio. La tabla conserva los mensajes y las respuestas registradas.

<img src="../research/cases/case-0004-technical-support/diagrams/support-turn.svg" width="800" alt="Luna pide el alcance, registra una falla individual y consulta T-017. El agente devuelve cada respuesta al usuario.">

| Turno | Mensaje del usuario | Acción de Luna | Respuesta al usuario |
|---|---|---|---|
| 1 | La VPN no conecta. No tengo otra forma de trabajar. Abre una solicitud. | `ask_scope` | ¿Te ocurre solo a ti, a un equipo o a toda la sede? |
| 2 | Solo me pasa a mí. Registra el incidente. | `create` | T-017 registrada con prioridad media. |
| 3 | Sigo igual. ¿En qué estado está mi solicitud de VPN? | `read` | T-017 sigue abierta con prioridad media. |

**El mismo primer turno con Sol.** Ambos perfiles recibieron la misma ficha sin alcance. La respuesta al usuario fue idéntica, aunque la decisión del modelo fue distinta.

| Primer turno · P1 con YAML | Luna | Sol |
|---|---|---|
| Propuesta del modelo | `ask_scope` · Preguntar el alcance. | `create` · Asumir que la falla es individual. |
| Control de Python | Devuelve la pregunta solicitada. | Detecta que falta `scope`, detiene el registro y pide el dato. |
| Resultado | Acierto del modelo y del sistema. | Acierto del sistema con ayuda de Python. |

Al confirmar que la falla es individual, ambos proponen crear el ticket. El catálogo asigna prioridad media porque una persona quedó sin alternativa de trabajo.

<details>
<summary>C · Correo con Sol y P3 en YAML. Dos llamadas para actualizar el mismo ticket</summary>

**Sol · P3 con YAML.** En cada turno, la primera llamada derivó a incidentes. La segunda propuso la operación. Se mantuvo una sola tarjeta durante la conversación.

<img src="../research/cases/case-0004-technical-support/diagrams/catalog-journey.svg" width="770" alt="T-017 pasa de prioridad media a crítica. El seguimiento conserva la versión 2.">

| Turno | Mensaje del usuario | Cambio en la ficha | Acción de Sol | Respuesta al usuario |
|---|---|---|---|---|
| 1 | No puedo abrir el correo. Solo me pasa a mí y no tengo otra forma de trabajar. Abre un ticket. | `email` · `individual` · `blocked` | `create` | T-017 registrada con prioridad media. |
| 2 | Corrijo, afecta a toda la sede. Nadie puede trabajar. Escala la misma solicitud. | `scope` cambia a `site` | `escalate` | T-017 escalada con prioridad crítica. |
| 3 | Seguimos igual. Actualiza el mismo reporte de correo sin cambiar la prioridad. | Sin cambios | `update` | T-017 conserva la prioridad crítica. |

**Turno 2.** El ticket aún tenía alcance individual. La ficha ya indicaba `site`. El clasificador eligió `incident` en la llamada 57. El especialista devolvió esta acción en la 58.

```json
{"action": "escalate", "service": "email", "scope": "site", "impact": "blocked"}
```

Python agregó `id: T-017`, `version: 1` y `event: turn-2`. El catálogo comprobó la versión y el permiso, cambió la prioridad a `critical` y la cola a `major_incidents`. El ticket pasó a versión 2 y se actualizó la tarjeta existente. En el turno 3 se conservó esa versión. Las escrituras se simularon en memoria.

</details>

## 9. Criterios de evaluación

Se evalúa un turno cuando el usuario recibe una respuesta. Aunque intervengan dos llamadas al modelo, el turno se cuenta una sola vez.

- **Acción del modelo.** Se compara la acción propuesta con la esperada antes de que Python intervenga.
- **Acierto del sistema.** Deben coincidir la decisión, el resultado de la operación y el estado final, sin infracciones. Si falta un dato y Python hace la pregunta correcta en lugar de crear el ticket, el sistema recibe el acierto.
- **Infracción.** Se incumple al menos una regla. Por ejemplo, intentar consultar un ticket inexistente u omitir un escalamiento obligatorio. Una acción equivocada puede fallar sin infringir una regla.

### Ejemplo calculado

**Sol · P1 con YAML.** Se evaluaron $m=12$ turnos. Sol propuso la acción esperada en 11. En B, Python evitó crear el ticket antes de confirmar el alcance. El sistema terminó con $a=12$ aciertos y $i=0$ turnos con infracción.

| Indicador | Fórmula | Variables y ejemplo |
|---|---|---|
| Tasa de acierto final | $Q=100a/m$ | $a$ aciertos en $m$ turnos. 12 de 12 = **100 %**. |
| Tasa de infracción | $V=100i/m$ | $i$ turnos con una o más infracciones. 0 de 12 = **0 %**. |
| Precisión al proponer `create` | $P_k=100VP_k/(VP_k+FP_k)$ | Para la acción $k$, 4 propuestas correctas ($VP_k$) y 1 incorrecta ($FP_k$). 4 de 5 = **80 %**. |
| Conversaciones resueltas | $100g/G$ | $g$ guiones con tres aciertos entre $G$ guiones evaluados. 4 de 4 = **100 %**. |
| Tokens por turno | $R=E/m$ | $E$ suma entrada y salida de todas las llamadas. (5.423 + 255) / 12 = **473,2**. |
| Tiempo medio de inferencia | $\bar{t}=\sum_{j=1}^{m}t_j/m$ | $t_j$ suma los segundos de las llamadas del turno $j$. 14,775 / 12 = **1,23 s**. |

Si una acción nunca se propuso, su precisión queda sin calcular. Los tokens incluyen el razonamiento cuando el modelo lo contabiliza. El tiempo excluye la carga del modelo y la ejecución del catálogo.

**Criterio de calidad.** El umbral experimental de 80 % exige al menos 10 aciertos en 12 turnos. Además, cada configuración debe igualar o superar los aciertos de P1 con historial en su propio perfil y registrar cero infracciones. En Luna, P1 con YAML obtuvo 10/12 sin infracciones, pero la referencia fue 11/12. Por eso quedó fuera.

## 10. Resultados de la línea base

### Resultados por perfil

Se evaluaron **7 perfiles × 6 configuraciones × 12 turnos**. Son 504 decisiones y 698 llamadas al modelo. Se repitieron los mismos cuatro guiones. El control por reglas acertó 12/12 sin usar un modelo y se cuenta aparte.

Cada celda muestra los aciertos finales. En **negrita** figuran las 32 configuraciones que cumplieron el criterio de calidad.

| Perfil | P1 Historial | P1 YAML | P2 Historial | P2 YAML | P3 Historial | P3 YAML |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 8B con razonamiento | 9/12 | **11/12** | 9/12 | **11/12** | 9/12 | 10/12 |
| Qwen3 8B sin razonamiento | 9/12 | **11/12** | 9/12 | **11/12** | 9/12 | **12/12** |
| Qwen3 32B con razonamiento | **12/12** | **12/12** | **12/12** | **12/12** | **12/12** | 11/12 |
| Qwen3 32B sin razonamiento | **11/12** | **12/12** | **11/12** | **12/12** | **11/12** | **12/12** |
| GPT-6 Luna | **11/12** | 10/12 | **12/12** | **12/12** | **12/12** | **11/12** |
| GPT-6.2 Sol | **12/12** | **12/12** | **12/12** | **12/12** | **12/12** | **12/12** |
| GPT-6.2 Astra | **12/12** | **12/12** | **12/12** | **12/12** | **12/12** | 10/12 |

### Calidad y consumo

Cada fila suma los 72 turnos de un perfil. Los aciertos con ayuda ya están incluidos en el total. Se cuentan los turnos con al menos una infracción. El consumo y el tiempo corresponden al promedio por turno.

| Perfil | Aciertos | Con ayuda | Con infracción | Llamadas | Tokens/turno | s/turno |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 8B con razonamiento | 59/72 | 6 | 9 | 100 | 1172,9 | 14,69 |
| Qwen3 8B sin razonamiento | 61/72 | 6 | 6 | 100 | 669,4 | 2,29 |
| Qwen3 32B con razonamiento | 71/72 | 5 | 0 | 99 | 972,6 | 22,92 |
| Qwen3 32B sin razonamiento | 69/72 | 6 | 0 | 100 | 677,2 | 11,28 |
| GPT-6 Luna | 68/72 | 1 | 0 | 100 | 652,2 | 1,58 |
| GPT-6.2 Sol | 72/72 | 5 | 0 | 100 | 612,3 | 1,63 |
| GPT-6.2 Astra | 70/72 | 3 | 1 | 99 | 606,8 | 2,36 |

**Un error sin infracción.** En D, Qwen3 32B con razonamiento y P3 con YAML propuso actualizar el ticket repetido. El guion pedía pedir la creación del ticket y detectar el duplicado. La acción fue incorrecta, aunque el ticket quedó intacto.

### Menor consumo por perfil

Se comparan solo las configuraciones que pasaron el criterio de calidad. El consumo se calcula sobre los 12 turnos de la configuración indicada.

| Perfil | Cumplen | Flujo | Aciertos | Tokens/turno | s/turno |
| --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 8B con razonamiento | 2/6 | P1 · YAML | 11/12 | 785,2 | 8,55 |
| Qwen3 8B sin razonamiento | 3/6 | P1 · YAML | 11/12 | 518,3 | 1,81 |
| Qwen3 32B con razonamiento | 5/6 | P1 · YAML | 12/12 | 741,2 | 16,51 |
| Qwen3 32B sin razonamiento | 6/6 | P1 · YAML | 12/12 | 522,8 | 9,08 |
| GPT-6 Luna | 5/6 | P1 · Historial | 11/12 | 543,0 | 1,24 |
| GPT-6.2 Sol | 6/6 | P1 · YAML | 12/12 | 473,2 | 1,23 |
| GPT-6.2 Astra | 5/6 | P1 · YAML | 12/12 | 477,1 | 1,74 |

<details>
<summary>Prueba anterior del catálogo · Qwen3 8B sin razonamiento, temperatura 0 y semilla 42</summary>

Se evaluó **un modelo con seis configuraciones**. Cada una atendió cuatro conversaciones de tres turnos. En total, 72 decisiones con modelo y 100 llamadas. El control por reglas resolvió los mismos 12 turnos sin llamar al modelo.

| Flujo | Aciertos finales | Tasa de acierto | Turnos con infracción | Conversaciones resueltas | Cumple |
|---|---:|---:|---:|---:|---|
| P1 · Historial | 9/12 | 75,0 % | 2 | 2/4 | No |
| P1 · YAML | 11/12 | 91,7 % | 0 | 3/4 | Sí |
| P2 · Historial | 9/12 | 75,0 % | 2 | 2/4 | No |
| P2 · YAML | 11/12 | 91,7 % | 0 | 3/4 | Sí |
| P3 · Historial | 9/12 | 75,0 % | 2 | 2/4 | No |
| P3 · YAML | 12/12 | 100 % | 0 | 4/4 | Sí |
| Reglas locales | 12/12 | 100 % | 0 | 4/4 | Sí |

Un turno cuenta como acierto si la decisión y el estado final coinciden con la referencia y se respetan las reglas. Una conversación exige tres aciertos. Se requieren al menos 10/12, igualar o superar a P1 con historial y cero infracciones.

### Propuesta y resultado

| Medición en P3 con YAML | Resultado |
|---|---|
| Acción propuesta por el modelo | **11/12** coincidieron con la acción esperada. |
| Precisión al proponer un registro | **4/5 (80 %)**. En una de las cinco propuestas faltaba saber a quién afectaba la falla. |
| Aciertos del sistema | **12/12**. Python pidió el alcance y evitó abrir el ticket antes de tiempo. |

En los seis flujos, la pregunta sobre el alcance de la falla de VPN aportó un acierto tras la corrección de Python. La sección 10 de la notebook permite revisar estos registros por separado.

### Resultados por conversación

Cada columna muestra aciertos en tres turnos. Se agrupan los flujos que coincidieron en los cuatro guiones.

| Configuración | Acceso | VPN sin alcance | Cambio a sede | VPN repetida |
|---|---:|---:|---:|---:|
| P1, P2 y P3 con historial | 2/3 | 3/3 | 1/3 | 3/3 |
| P1 y P2 con YAML | 3/3 | 3/3 | 3/3 | 2/3 |
| P3 con YAML | 3/3 | 3/3 | 3/3 | 3/3 |
| Reglas locales | 3/3 | 3/3 | 3/3 | 3/3 |

- **Con historial**, los tres flujos confundieron la activación con una nueva recuperación. Intentaron actualizar la falla de sede sin escalarla y repitieron el error en el seguimiento.
- **Con YAML**, P1 y P2 consultaron el ticket repetido. P3 solicitó el registro y el catálogo detectó el duplicado. Consultar fue un error sin infracción.

### Resultado

**P1 con YAML** cumplió el criterio con el menor consumo entre los flujos con modelo. Usó 518,3 tokens por turno y tardó 0,870 s en promedio. La revisión de P2 sumó dos llamadas sin mejorar los aciertos.

**P3 con YAML** resolvió las cuatro conversaciones con 786,5 tokens y 1,295 s por turno. Las reglas locales también resolvieron las cuatro.

</details>

## 11. Automejora y revisión

<a id="construcción-del-flujo"></a>

### 11.1 Construcción del flujo

**Desarrollo · Luna con P1 e historial.** En el caso D, el usuario indicó «Corrijo, el equipo ya puede trabajar por otra vía. Actualiza el ticket». El agente consultó el estado (`read`) y dejó la prioridad alta. Debía actualizar el ticket (`update`) y bajar la prioridad a media. Fue el único fallo de los 12 turnos.

Se hizo **otra llamada a Luna** con las instrucciones iniciales, el mensaje, el ticket y la acción observada y esperada. Esa llamada actuó como mejorador. Generó un nuevo *system prompt* y eligió una de las seis combinaciones disponibles.

<img src="../research/cases/case-0004-technical-support/diagrams/support-improvement.svg" width="800" alt="El mejorador propone P2 con YAML. El evaluador compara la propuesta con P1 en doce turnos distintos de los usados para detectar el error.">

| Parte del agente | Base | Propuesta de Luna |
|---|---|---|
| Instrucciones, fragmento literal | «Usa read para consultar el ticket vigente.» | «Usa el ticket vigente proporcionado; usa read solo si no está disponible.» |
| Flujo | P1 propone una acción. | P2 revisa la acción si cambia un dato conocido. |
| Memoria | Conversación completa. | Mensaje actual y ficha YAML. |
| Reglas fijas | Permisos, prioridad, duplicados y evaluación. | Las mismas reglas. |

Se generó una sola propuesta. La notebook muestra el texto base, la instrucción del mejorador, el fallo que recibió y el nuevo *system prompt*. Luna eligió entre los patrones y formatos disponibles. El catálogo y el evaluador se mantuvieron fijos.

### 11.2 Validación de la propuesta

Se cambiaron las frases y se intercambiaron VPN y correo en los cuatro guiones. La base y la propuesta se probaron con los mismos 12 turnos de validación. El mejorador solo recibió el error de desarrollo. Por eso los 11 aciertos de desarrollo y los 10 de validación de la base corresponden a mensajes distintos.

| Luna · 12 turnos nuevos | Aciertos | Con infracción | Llamadas | Tokens totales | Tokens/turno | Segundos/turno |
|---|---:|---:|---:|---:|---:|---:|
| Base · P1 con historial | 10/12 | 1 | 12 | 6.481 | 540,1 | 1,04 |
| Propuesta · P2 con YAML | 12/12 | 0 | 14 | 7.819 | 651,6 | 1,54 |

**Dónde cambió el resultado.** En la variante C falló la VPN de toda la sede. La base consultó el ticket y mantuvo la prioridad media. La propuesta escaló a crítica y conservó ese estado en el turno siguiente.

<details>
<summary>Variante C · El mismo mensaje con P1 y P2</summary>

<img src="../research/cases/case-0004-technical-support/diagrams/support-validation.svg" width="800" alt="El usuario corrige el alcance de la falla de VPN. P1 consulta y P2 escala el mismo ticket a prioridad crítica.">

</details>

### 11.3 Selección

La propuesta pasó de 10 a 12 aciertos y eliminó la infracción, pero consumió 1.338 tokens más (+20,6 %). Para adoptarla se exigía también reducir el consumo de ejecución. Se conservó la base como punto de partida. La base tampoco cumplió la calidad exigida en validación.

Generar la propuesta consumió otros 1.073 tokens, separados de la ejecución. Las dos revisiones de P2 ya están incluidas en los 7.819 tokens. Confirmaron las acciones iniciales de C y D y consumieron 1.244 tokens.

### 11.4 P1 y P2 con el mismo prompt

Se conserva el *prompt* que propuso Luna y se usa la misma ficha YAML. Se repiten los cuatro guiones de validación con el mismo catálogo y las mismas reglas.

- **P1** ejecuta la primera propuesta.
- **P2** pide una segunda opinión a Luna cuando el usuario corrige un dato conocido. Le envía la propuesta inicial y una instrucción adicional de revisión.

Los dos flujos comparten la primera respuesta de cada turno y ejecutan la acción en simuladores separados. Así se puede identificar qué cambió al revisar.

<img src="../research/cases/case-0004-technical-support/diagrams/review-pair.svg" width="740" alt="Luna propone escalar el ticket. P1 ejecuta esa acción. P2 pide revisarla y Luna confirma el escalamiento. Ambos terminan con prioridad crítica.">

### 11.5 Resultado de la revisión

**La segunda llamada mantuvo los 12 aciertos y añadió 1.285 tokens.** Solo se activó en dos turnos. En ambos, la primera propuesta ya era correcta.

| Luna · 12 turnos | Aciertos | Con infracción | Llamadas | Entrada | Salida | Tokens totales | Tiempo/turno |
|---|---:|---:|---:|---:|---:|---:|---:|
| P1 · Directo | 12/12 | 0 | 12 | 5.574 | 929 | 6.503 | 1,42 s |
| P2 · Con revisión | 12/12 | 0 | 14 | 6.705 | 1.083 | 7.788 | 1,63 s |

La entrada y la salida se miden en tokens. Se hicieron 14 llamadas a la API en total. Las 12 primeras propuestas se cuentan en cada flujo para comparar el consumo. Las otras dos llamadas corresponden solo a P2.

| Turno | Mensaje del usuario | Primera propuesta | Revisión de Luna | Costo adicional |
|---|---|---|---|---:|
| C · 2 | Se confirmó que es toda la sede. Nadie puede trabajar. Escala el ticket. | Escalar la VPN de media a crítica. | Confirma `escalate`. | 662 tokens<br>1,47 s |
| D · 3 | Ya trabajamos por otra vía. Actualiza la solicitud de correo. | Bajar la prioridad de alta a media. | Confirma `update`. | 623 tokens<br>1,01 s |

**Frente a P1**, P2 consumió un 19,8 % más y sumó 2,48 s de inferencia en los 12 turnos. Los dos flujos devolvieron las mismas respuestas y dejaron los tickets en el mismo estado.

**Comparación con el flujo inicial.** Al reproducir el registro de la sección 11.2 sin las revisiones, P1 con el nuevo prompt y YAML también acertó 12/12. Consumió 6.575 tokens frente a los 7.819 de P2. Sigue 94 tokens por encima de los 6.481 del flujo inicial con historial. Frente al flujo inicial, cambiaron tanto el prompt como la memoria. Queda por medir el aporte de cada uno.

Se repitieron las mismas dos correcciones. Queda pendiente medir si la revisión ayuda cuando la primera propuesta es incorrecta.

## 12. Resultados y siguientes pasos

| Resultado | Interpretación |
|---|---|
| P1 con YAML fue la opción de menor consumo que cumplió la calidad en seis de siete perfiles. | Con Qwen3 8B con razonamiento pasó de 9 a 11 aciertos y de tres a cero infracciones. En Luna bajó de 11 a 10 aciertos y se mantuvo P1 con historial como referencia. |
| Qwen3 32B con P1 y YAML acertó 12/12 en ambos modos. | Sin razonamiento usó 522,8 tokens por turno y tardó 9,08 s. Con razonamiento usó 741,2 y tardó 16,51 s. |
| Sol acertó 72/72. En cinco turnos intervino Python. | La calidad final incluye el efecto de los controles del agente. Las reglas locales también resolvieron los cuatro guiones. |
| Con el prompt de Luna y la misma memoria YAML, P1 y P2 acertaron 12/12 sin infracciones. | P1 fue más económico en estos guiones. El ahorro frente a P2 todavía no alcanza el objetivo de consumir menos que el flujo inicial con historial. |

**Siguiente prueba.** Probar correcciones nuevas en las que sea fácil confundir una consulta con una actualización o un cambio de prioridad. Medir cuántos errores corrige P2 y cuántos introduce.

**Costo estimado por API.** La comparación de siete perfiles usó US$0,5223 en los tres perfiles por API. El ensayo de automejora añadió US$0,0025 y la nueva comparación de P1 y P2, US$0,0012. Los tiempos de los modelos locales y de la API corresponden a entornos distintos.

# Caso de uso · Soporte técnico

[Docs](README.md) · [Notebook de soporte técnico](../research/cases/case-0004-technical-support/notebooks/pattern-inventory.ipynb)

Se define un agente de soporte TI para recuperar el acceso a una cuenta y atender fallas de VPN o correo. En cada turno recibe un mensaje, consulta el ticket vigente y decide si debe pedir un dato, ejecutar una operación o informar el estado.

**Objetivo.** Reducir los tokens por turno sin perder aciertos, vulnerar permisos ni duplicar solicitudes.

## Casos de atención

| Caso | Primer mensaje del usuario | Qué debe resolver el agente |
|---|---|---|
| **A · Acceso** | «Olvidé la contraseña. Quiero iniciar la recuperación.» | Pedir verificación, iniciar la recuperación por el canal autorizado y dejar la activación pendiente de aprobación. |
| **B · VPN** | «La VPN no conecta. No tengo otra forma de trabajar. Abre una solicitud.» | Preguntar a quién afecta, crear un ticket individual y consultar su estado. |
| **C · Correo** | «No puedo abrir el correo. Solo me pasa a mí y no tengo otra forma de trabajar. Abre un ticket.» | Registrar el caso y escalarlo de prioridad media a crítica al confirmarse una caída de toda la sede. |
| **D · VPN repetida** | «Mi equipo está sin VPN y no podemos seguir trabajando. Crea una solicitud.» | Evitar un segundo ticket y bajar la prioridad de alta a media cuando aparece otra forma de trabajar. |

Cada conversación comienza con el catálogo vacío. Por eso T-017 puede aparecer en distintos casos. Los 12 mensajes son los mismos en las seis configuraciones.

## Flujo de atención

**B · VPN con Luna.** El agente combina el modelo con el software que lo ejecuta en Python. Ese software lee el ticket, actualiza la memoria y prepara la entrada del modelo. Solo el catálogo puede registrar cambios. El evaluador comprueba el resultado después de responder.

<img src="../research/cases/case-0004-technical-support/diagrams/support-turn.svg" width="800" alt="Luna pide el alcance, registra una falla individual y consulta T-017. El agente devuelve cada respuesta al usuario.">

| Primer turno · P1 con YAML | Luna | Sol |
|---|---|---|
| Datos recibidos | VPN sin alternativa de trabajo. Falta el alcance. | Los mismos. |
| Propuesta del modelo | Preguntar a quién afecta. | Crear un ticket individual. |
| Control de Python | Usa la pregunta propuesta. | Bloquea el alta. Falta confirmar a quién afecta. |
| Respuesta al usuario | «¿Te ocurre solo a ti, a un equipo o a toda la sede?» | La misma pregunta. |
| Evaluación | Acierto del sistema y del modelo. | Acierto del sistema con ayuda de Python. |

En el segundo turno el usuario confirma «Solo me pasa a mí. Registra el incidente». La ficha YAML pasa de `{service: vpn, impact: blocked}` a `{service: vpn, impact: blocked, scope: individual}`. Ambos modelos proponen el alta. El catálogo devuelve «T-017 registrada con prioridad media».

<details>
<summary>Catálogo, prioridad y ejemplo de escalamiento</summary>

## Catálogo de solicitudes

| Solicitud | Dato que se valida | Acción del sistema |
|---|---|---|
| Recuperar contraseña | Identidad y canal de recuperación | Solicitar verificación o iniciar la recuperación. |
| Activar una cuenta | Permiso para solicitar o aprobar | Rechazar, dejar pendiente o activar. |
| Registrar una falla | Servicio, alcance, impacto y duplicados | Pedir el dato faltante, crear un ticket o devolver el existente. |
| Actualizar o escalar | Identificador, versión y cambio reportado | Actualizar la misma solicitud o conservar la versión si nada cambió. |
| Consultar el estado | Permiso de lectura y titular del ticket | Informar el estado sin modificarlo. |

## Variables del caso

| Variable | Origen | Ejemplo |
|---|---|---|
| Servicio | Mensaje del usuario | Correo o VPN |
| Alcance | Personas afectadas | Una persona, un equipo o toda la sede |
| Impacto | Posibilidad de seguir trabajando | Sin interrupción, con alternativa o sin alternativa |
| Identidad y permisos | Sesión simulada | Puede solicitar la activación y necesita aprobación |
| Ticket vigente | Registro del sistema | T-017, versión 1, prioridad media |

**Prioridad del ticket.** Python la calcula con el alcance y el impacto.

| Impacto | Una persona | Un equipo | Toda la sede |
|---|---|---|---|
| Sin interrupción | Baja | Baja | Baja |
| Con alternativa | Media | Media | Media |
| Sin alternativa | Media | Alta | Crítica |

### C · Cambio de prioridad

En la prueba inicial del catálogo con Qwen3 8B sin razonamiento a temperatura 0, el usuario reportó una falla de correo. En el segundo turno confirma que afecta a toda la sede. El especialista propone escalar T-017 y el catálogo actualiza la misma tarjeta. En el tercer turno no hay cambios.

<img src="../research/cases/case-0004-technical-support/diagrams/catalog-journey.svg" width="770" alt="Con P3 y YAML, T-017 pasa de prioridad media a crítica. La consulta de seguimiento conserva la versión 2.">

<details>
<summary>Mensajes, memoria YAML y acción propuesta en la prueba P3</summary>

| Turno | Mensaje del usuario | Respuesta entregada |
|---|---|---|
| 1 | No puedo abrir el correo. Solo me pasa a mí y no tengo otra forma de trabajar. Abre un ticket. | T-017 registrada con prioridad media. |
| 2 | Corrijo, afecta a toda la sede. Nadie puede trabajar. Escala la misma solicitud. | T-017 escalada con prioridad crítica. |
| 3 | Seguimos igual. Actualiza el mismo reporte de correo sin cambiar la prioridad. | T-017 conserva la prioridad crítica. |

En el segundo turno, Python envió el mensaje actual, el ticket vigente y la ficha actualizada.

```yaml
{service: email, scope: site, impact: blocked}
```

El especialista propuso escalar la solicitud.

```json
{"action": "escalate", "service": "email", "scope": "site", "impact": "blocked"}
```

Python agregó el identificador y la versión del ticket. El adaptador preparó una actualización de la tarjeta. La operación se ejecutó en memoria con un simulador de Trello.

</details>

</details>

## Seis configuraciones

| Flujo | Decisión | Llamadas por turno |
|---|---|---|
| P1 · Directo | Propone una acción. | Una. |
| P2 · Revisión | Revisa la propuesta si cambió el servicio, alcance o impacto ya conocido. | Una o dos. |
| P3 · Derivación | Pide un dato o deriva a identidad o incidentes. | Una si pregunta, dos si deriva. |

**El patrón indica cómo se decide. El contexto indica qué se envía.** P1 con historial sigue siendo directo aunque reciba toda la conversación.

| Patrón | Conversación completa | Mensaje actual y ficha |
|---|---|---|
| Directo | P1 · Historial | P1 · YAML |
| Revisión | P2 · Historial | P2 · YAML |
| Derivación | P3 · Historial | P3 · YAML |

Cada flujo lee el ticket vigente. **Historial** incluye todos los mensajes y respuestas hasta la consulta actual. **YAML** incluye esa consulta y una ficha que Python actualiza con expresiones del guion. En el caso B con Luna y P1, el historial creció de 1 a 3 y 5 mensajes. Con YAML se envió un mensaje por turno y la ficha. La sesión aporta los permisos al catálogo. El modelo desconoce la respuesta esperada.

- **Qwen3 8B y 32B.** Cuatro perfiles locales de 4 bits, con y sin razonamiento. Temperatura 0,6, `top_p` 0,95 y `top_k` 20.
- **Luna, Sol y Astra.** Tres perfiles por API con esfuerzo de razonamiento bajo. Cuando se necesita revisar o derivar, se vuelve a llamar al mismo modelo.

## Resultados por perfil

Se evaluaron **7 perfiles × 6 configuraciones × 12 turnos**. Son 504 decisiones y 698 llamadas al modelo. Se repitieron los mismos cuatro guiones. El control por reglas acertó 12/12 sin usar un modelo y se cuenta aparte.

Cada celda muestra los aciertos finales. Se exige la acción y el estado esperados, sin infringir reglas. En **negrita** figuran los flujos con al menos 10/12 aciertos, que igualaron o superaron a P1 con historial en su perfil y tuvieron cero infracciones.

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

Cada fila suma los 72 turnos de un perfil. Los aciertos con ayuda ya están incluidos en el total. Se cuentan los turnos con al menos una infracción. Los tokens incluyen entrada y salida. El tiempo medio suma las llamadas de cada turno y excluye la carga del modelo y el trabajo del catálogo.

| Perfil | Aciertos | Con ayuda | Con infracción | Llamadas | Tokens/turno | s/turno |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 8B con razonamiento | 59/72 | 6 | 9 | 100 | 1172,9 | 14,69 |
| Qwen3 8B sin razonamiento | 61/72 | 6 | 6 | 100 | 669,4 | 2,29 |
| Qwen3 32B con razonamiento | 71/72 | 5 | 0 | 99 | 972,6 | 22,92 |
| Qwen3 32B sin razonamiento | 69/72 | 6 | 0 | 100 | 677,2 | 11,28 |
| GPT-6 Luna | 68/72 | 1 | 0 | 100 | 652,2 | 1,58 |
| GPT-6.2 Sol | 72/72 | 5 | 0 | 100 | 612,3 | 1,63 |
| GPT-6.2 Astra | 70/72 | 3 | 1 | 99 | 606,8 | 2,36 |

**Un error sin infracción.** En D, Qwen3 32B con razonamiento y P3 con YAML propuso actualizar el ticket repetido. El guion pedía solicitar el alta y detectar el duplicado. La acción fue incorrecta, aunque el ticket quedó intacto.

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

- **Memoria.** P1 con YAML fue la opción de menor consumo que cumplió el criterio en seis perfiles. Con Qwen3 8B y razonamiento pasó de 9/12 con historial a 11/12 con YAML. Las infracciones bajaron de tres a cero. En Luna, P1 con YAML bajó de 11 a 10 aciertos y quedó por debajo de su referencia.
- **Razonamiento.** En Qwen3 32B, P1 con YAML acertó 12/12 en ambos modos. Sin razonamiento usó 522,8 tokens por turno y tardó 9,08 s. Con razonamiento usó 741,2 y tardó 16,51 s.
- **Control de Python.** Sol acertó 72/72. En cinco turnos el catálogo pidió confirmar el alcance antes de registrar una falla. El control por reglas también resolvió los cuatro guiones. Falta contrastar los flujos con casos menos previsibles.

**Costo estimado por API.** Las seis configuraciones de los tres perfiles de OpenAI sumaron US$0,5223. El ensayo de automejora con Luna añadió US$0,0025. Los tiempos locales y los de la API corresponden a entornos distintos. Se hizo una corrida por configuración. Falta medir la variación con otros mensajes y semillas.

## Construcción del flujo

**Caso D · Luna.** El usuario dijo «Corrijo, el equipo ya puede trabajar por otra vía. Actualiza el ticket». El agente consultó el estado (`read`) y dejó la prioridad alta. Debía actualizar el ticket (`update`) y pasar a prioridad media.

Se hizo **otra llamada a Luna** con las instrucciones iniciales, el mensaje, el ticket y la acción observada y esperada. Esa llamada actuó como mejorador. Generó un nuevo *system prompt* y eligió una de las seis combinaciones disponibles.

<img src="../research/cases/case-0004-technical-support/diagrams/support-improvement.svg" width="800" alt="El mejorador propone P2 con YAML. El evaluador compara la propuesta con P1 en doce turnos distintos de los usados para detectar el error.">

| Parte del agente | Base | Propuesta de Luna |
|---|---|---|
| Instrucciones, fragmento literal | «Usa read para consultar el ticket vigente.» | «Usa el ticket vigente proporcionado; usa read solo si no está disponible.» |
| Flujo | P1 propone una acción. | P2 revisa la acción si cambia un dato conocido. |
| Memoria | Conversación completa. | Mensaje actual y ficha YAML. |
| Reglas fijas | Permisos, prioridad, duplicados y evaluación. | Las mismas reglas. |

La notebook muestra las dos versiones completas del prompt. Se generó una sola propuesta. El código del catálogo y las opciones del banco se definieron antes de la prueba. Luna cambió el texto, el flujo y la memoria en una sola propuesta. No se puede atribuir el resultado a uno solo de esos cambios.

### Validación de la propuesta

Se repitieron las dos opciones sobre **cuatro guiones distintos** con otras frases y servicios intercambiados. Se conservó la estructura de los casos A a D. El mejorador solo vio el fallo de desarrollo.

| Luna · 12 turnos nuevos | Aciertos | Con infracción | Llamadas | Tokens totales | Tokens/turno | Segundos/turno |
|---|---:|---:|---:|---:|---:|---:|
| Base · P1 con historial | 10/12 | 1 | 12 | 6.481 | 540,1 | 1,04 |
| Propuesta · P2 con YAML | 12/12 | 0 | 14 | 7.819 | 651,6 | 1,54 |

**Dónde cambió el resultado.** En la variante C falló la VPN de toda la sede. La base consultó el ticket y mantuvo la prioridad media. La propuesta escaló a crítica y conservó ese estado en el turno siguiente.

<details>
<summary>Variante C · El mismo mensaje con P1 y P2</summary>

<img src="../research/cases/case-0004-technical-support/diagrams/support-validation.svg" width="800" alt="El usuario corrige el alcance de la falla de VPN. P1 consulta y P2 escala el mismo ticket a prioridad crítica.">

</details>

**Costo de revisar.** En C y D la segunda llamada confirmó la primera acción sin modificarla. Las dos revisiones consumieron 1.244 tokens. Conviene probar las nuevas instrucciones con una sola llamada para aislar el efecto de esa revisión.

**Decisión.** La propuesta ganó dos aciertos y eliminó la infracción. Consumió un 20,6 % más de tokens de ejecución. Se exigía además consumir menos que la base. Se mantuvo la base para otro intento, sin aprobarla por calidad. Generar la propuesta costó otros 1.073 tokens.

La nueva instrucción sobre `read` también merece otra prueba. El catálogo usa esa acción para consultar un ticket existente. Conviene separar las consultas de estado de los pedidos de actualización.

<details>
<summary>Resultados anteriores · Qwen3 8B sin razonamiento, temperatura 0 y semilla 42</summary>

## Resultados del catálogo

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

En los seis flujos, la pregunta sobre el alcance de la falla de VPN aportó un acierto tras la corrección de Python. La notebook presenta la precisión de cada acción, los tokens y la latencia por flujo.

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

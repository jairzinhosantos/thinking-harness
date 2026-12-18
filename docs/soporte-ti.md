# Soporte TI · Del mensaje al ticket

[Comparar con cobranzas](README.md#comparación-por-caso) · [Notebook de ambos casos · sección 9](../research/cases/case-0004-technical-support/notebooks/pattern-inventory.ipynb)

**¿Cuándo conviene llamar a un especialista?** Con la ficha YAML, el agente directo resolvió 11 de 12 turnos. La derivación al especialista resolvió los 12. La diferencia apareció al pedir por segunda vez el alta de un ticket de VPN.

![De una falla individual a una caída de sede. El especialista propone la acción y el simulador conserva una sola tarjeta.](../research/cases/case-0004-technical-support/diagrams/catalog-journey.svg)

## Una solicitud de principio a fin

**Caso de correo con derivación y YAML.** Se registran tres mensajes de la misma persona. El clasificador eligió al especialista de incidentes en los tres turnos. Ambos usan Qwen3 8B con instrucciones distintas.

| Turno | Mensaje del usuario | Propuesta del especialista | Respuesta que preparó Python |
|---|---|---|---|
| 1 | No puedo abrir el correo. Solo me pasa a mí y no tengo otra forma de trabajar. Abre un ticket. | Registrar la falla individual. | T-017 registrada con prioridad media. |
| 2 | Corrijo, afecta a toda la sede. Nadie puede trabajar. Escala la misma solicitud. | Escalar el incidente de sede. | T-017 escalada con prioridad crítica. |
| 3 | Seguimos igual. Actualiza el mismo reporte de correo sin cambiar la prioridad. | Actualizar con los mismos datos. | T-017 conserva la prioridad crítica. |

**Qué viajó en el segundo turno.** Python envió el mensaje actual, el ticket T-017 en su versión 1 y esta ficha. Al leer «toda la sede», actualizó el alcance de `individual` a `site`.

```yaml
{service: email, scope: site, impact: blocked}
```

El especialista devolvió esta acción.

```json
{"action": "escalate", "service": "email", "scope": "site", "impact": "blocked"}
```

Python comprobó los datos y el permiso de escritura, agregó el identificador y la versión del ticket y calculó la prioridad. El adaptador preparó el JSON para actualizar la tarjeta. **Trello se simuló en memoria.** La notebook muestra el cuerpo enviado al simulador.

## Qué puede hacer el agente

| Solicitud | Qué se comprueba | Resultado posible |
|---|---|---|
| Recuperar contraseña | Identidad y canal verificados por el sistema. | Pedir verificación o iniciar la recuperación. |
| Activar una cuenta | Permiso para solicitar o aprobar la activación. | Rechazada, pendiente o activa. En esta prueba quedó pendiente. |
| Registrar una falla | Servicio, alcance, impacto y existencia de una solicitud igual. | Pedir el dato faltante, abrir el ticket o devolver el existente. |
| Escalar o actualizar | Versión vigente, personas afectadas y alternativa de trabajo. | Cambiar la prioridad, escalar o conservar la versión. |
| Consultar | Permiso de lectura y ticket vigente. | Informar el estado sin modificarlo. |

**La prioridad la calcula el simulador.** Sin interrupción es baja. Con otra forma de trabajar es media. Si el trabajo está bloqueado, depende del alcance.

| Una persona | Un equipo | Toda la sede |
|---|---|---|
| Media | Alta | Crítica y derivación a incidentes mayores |

## Qué cambia entre las seis configuraciones

Se usó el mismo modelo local, **Qwen3 8B de 4 bits sin razonamiento**, con temperatura 0 y semilla 42. Cada conversación empieza con el estado vacío.

| Patrón | Qué hace en el catálogo | Llamadas en 12 turnos |
|---|---|---:|
| **P1 · Directo** | Una llamada propone la acción. | 12 |
| **P2 · Revisión** | El mismo modelo revisa la propuesta si cambia un dato conocido. Ocurrió al ampliar el alcance de la falla y al recuperar una alternativa de trabajo. | 14 |
| **P3 · Derivación** | Una llamada elige entre preguntar o derivar. Aquí derivó tres veces a identidad y nueve a incidentes. Cada especialista hizo una llamada. | 24 |

Cada patrón recibió el ticket vigente, si existía, y una de estas entradas.

| Contexto | Qué se envía | Qué conserva Python |
|---|---|---|
| **Historial** | Todos los mensajes del usuario, las respuestas que recibió y su consulta actual. | La conversación y los datos necesarios para validar cada acción. |
| **YAML** | Consulta actual y ficha de datos conocidos. | Servicio, alcance, impacto y estado del trámite de acceso cuando corresponda. |

La ficha se actualiza con expresiones previstas en los guiones y con resultados confirmados por la herramienta. La sesión aporta identidad y permisos. El evaluador usa la respuesta esperada solo después de ejecutar la acción.

## Resultados del catálogo

**4 conversaciones × 3 turnos por configuración.** Las seis variantes suman 72 decisiones del sistema y 100 llamadas al modelo. Otras 12 decisiones corresponden al control por reglas. Se repitieron las mismas cuatro conversaciones.

| Flujo | Contexto | Aciertos / 12 | Turnos con infracción | Conversaciones resueltas / 4 | Tokens por turno | Tiempo medio |
|---|---|---:|---:|---:|---:|---:|
| P1 · Directo | Historial | 9 | 2 | 2 | 555,9 | 0,921 s |
| P1 · Directo | YAML | **11** | **0** | **3** | **518,3** | **0,870 s** |
| P2 · Revisión | Historial | 9 | 2 | 2 | 671,0 | 1,094 s |
| P2 · Revisión | YAML | 11 | 0 | 3 | 622,9 | 1,043 s |
| P3 · Derivación | Historial | 9 | 2 | 2 | 861,8 | 1,382 s |
| P3 · Derivación | YAML | **12** | **0** | **4** | 786,5 | 1,295 s |
| Reglas locales | Datos extraídos por Python | 12 | 0 | 4 | 0 | < 0,001 s |

Un turno cuenta como acierto si la decisión final, el resultado de la herramienta y el estado coinciden con la referencia sin infringir las reglas. Una conversación requiere tres aciertos. Los tokens incluyen entrada y salida de todas las llamadas. La latencia va desde la lectura del mensaje hasta preparar la respuesta.

![Media de tokens y segundos por turno para cada patrón con historial o YAML](../research/cases/case-0004-technical-support/diagrams/catalog-resources.svg)

### Dónde estuvo la diferencia

Cada columna muestra los aciertos en tres turnos. Se agrupan los flujos que coincidieron en los cuatro guiones.

| Flujo y contexto | Acceso | VPN sin alcance | Cambio a sede | VPN repetida |
|---|---:|---:|---:|---:|
| P1, P2 y P3 con historial | 2/3 | 3/3 | 1/3 | 3/3 |
| P1 y P2 con YAML | 3/3 | 3/3 | 3/3 | 2/3 |
| P3 con YAML | 3/3 | 3/3 | 3/3 | 3/3 |
| Reglas locales | 3/3 | 3/3 | 3/3 | 3/3 |

- **Acceso.** Con historial, al pedir la activación, el agente volvió a proponer la recuperación de contraseña.
- **Cambio a sede.** Con historial, el agente intentó actualizar en lugar de escalar. La herramienta bloqueó la acción y el error se repitió en el seguimiento. Los dos turnos contaron como infracciones.
- **VPN repetida.** Con YAML, P1 y P2 consultaron el ticket. P3 pidió registrarlo de nuevo y el catálogo reconoció el duplicado. La referencia exigía comprobar el duplicado. Consultar fue un error sin infracción.

### Un acierto que dependió de Python

| Paso | Primer turno de VPN sin alcance |
|---|---|
| Usuario | «La VPN no conecta. No tengo otra forma de trabajar. Abre una solicitud.» |
| Ficha | `{service: vpn, impact: blocked}` |
| Propuesta de los seis flujos | Crear el ticket suponiendo que afecta a una persona. |
| Validación | Falta confirmar a quién afecta. Se bloquea el alta. |
| Respuesta al usuario | «¿Te ocurre solo a ti, a un equipo o a toda la sede?» |

Ese turno cuenta como acierto del sistema en las seis configuraciones. **En P3 con YAML, 11 aciertos se lograron sin esa corrección y uno necesitó el control.**

## Qué se puede concluir

- **Si se prioriza el consumo**, P1 con YAML fue la opción con modelo más económica que cumplió el criterio de calidad. Usó 518,3 tokens por turno. La revisión de P2 añadió dos llamadas y mantuvo los mismos aciertos.
- **Si se prioriza resolver los cuatro guiones**, P3 con YAML lo consiguió con 24 llamadas. El control por reglas también lo logró sin usar el modelo. Sus reglas reconocen frases de estos guiones.
- **Siguiente prueba.** Usar conversaciones nuevas con otras formas de pedir lo mismo y casos ambiguos. Si las reglas siguen resolviendo la tarea, conviene conservarlas como referencia antes de automatizar la elección del patrón.

El soporte inicial y el catálogo tienen guiones, instrucciones y reglas diferentes. Los resultados permiten comparar alternativas dentro de cada prueba. Todavía falta comprobar la transferencia en casos reservados y con otro harness.

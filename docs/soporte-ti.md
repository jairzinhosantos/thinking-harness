# Caso de uso · Soporte técnico

[Docs](README.md) · [Notebook de soporte técnico](../research/cases/case-0004-technical-support/notebooks/pattern-inventory.ipynb)

Se define un agente de soporte TI para atender solicitudes de acceso y fallas de correo o VPN. El usuario describe el problema. El agente propone una acción y el sistema comprueba si puede ejecutarla antes de responder.

**Objetivo.** Resolver la solicitud con el menor consumo de tokens por turno, respetando los permisos y sin duplicar tickets.

## Flujo de atención

**Incidente de VPN.** El usuario reporta que no puede trabajar. El modelo asume que solo le afecta a él. Python detiene el registro y pide confirmar el alcance.

<img src="../research/cases/case-0004-technical-support/diagrams/support-turn.svg" width="770" alt="El usuario confirma que la falla solo le afecta a él. El catálogo autoriza el alta y se le comunica el número T-017 y la prioridad media.">

El diagrama resume dos turnos del flujo directo (P1). Una ficha YAML guarda los datos de la solicitud entre turnos.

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

## Ejemplo de actualización

El usuario reporta una falla de correo. En el segundo turno confirma que afecta a toda la sede. El especialista propone escalar T-017 y el catálogo actualiza la misma tarjeta. En el tercer turno no hay cambios.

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

## Diseño de la prueba

Se usó **Qwen3 8B de 4 bits**, sin razonamiento, con temperatura 0 y semilla 42. Cada llamada usa el mismo modelo con instrucciones específicas para su función.

| Flujo | Decisión | Llamadas en 12 turnos |
|---|---|---:|
| P1 · Directo | El agente propone la acción. | 12 |
| P2 · Revisión | Si cambia un dato conocido, otra llamada revisa la propuesta. | 14 |
| P3 · Derivación | El agente pide un dato o deriva a un especialista. En esta prueba derivó tres veces a identidad y nueve a incidentes. | 24 |

Cada flujo recibe el ticket vigente y una de dos entradas.

- **Historial.** Mensajes anteriores del usuario y respuestas entregadas, más la consulta actual.
- **YAML.** Consulta actual y ficha de datos que Python reconoce y actualiza entre turnos.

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

**P3 con YAML** resolvió las cuatro conversaciones con 786,5 tokens y 1,295 s por turno. Las reglas locales también resolvieron las cuatro. Falta probar mensajes que usen otras expresiones para comprobar cuándo aporta valor el modelo.

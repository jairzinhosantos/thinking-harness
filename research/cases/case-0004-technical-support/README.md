---
id: case-0004
title: "Soporte técnico y patrones de ejecución"
status: in-review
revision: 4
created: 2026-12-18
updated: 2026-12-18
language: es
---

# Cobranzas y soporte técnico

**Catálogo TI conectado.** Las seis configuraciones se ejecutaron de principio a fin con el simulador. [Ver el recorrido del ticket y los resultados](../../../docs/soporte-ti.md) · [Notebook, sección 9](notebooks/pattern-inventory.ipynb) · [Comparativa de casos](../../../docs/README.md#comparación-por-caso)

## Primera comparación sin el catálogo

**El patrón que más ayudó dependió del caso.** En cobranzas, el flujo directo con memoria YAML acertó 10 de 12 turnos. En soporte, clasificar la consulta y derivarla a un especialista llegó a 10 de 12 con ambos contextos. Ninguna configuración con modelo alcanzó cero infracciones. Las reglas locales acertaron 11 de 12 sin infracciones en los dos dominios.

[Abrir la notebook de cobranzas y soporte](notebooks/pattern-inventory.ipynb) · [Historial de cobranzas](../case-0003-debt-negotiation/notebooks/study-overview.ipynb) · [Simulador del catálogo TI](#simulador-del-catálogo-ti)

![Aciertos al responder con historial o ficha YAML. Las franjas muestran los aciertos que requirieron una corrección de Python.](accuracy.svg)

## Cómo se comparó

**Ocho conversaciones simuladas.** Cada dominio tiene cuatro guiones con tres decisiones. Para cada configuración se califican los mismos 12 turnos. Al cambiar de guion se borra la memoria. El usuario sigue un guion fijo y el historial incorpora la respuesta que efectivamente recibió.

| Flujo | Primera llamada | Cuándo se hace otra llamada |
|---|---|---|
| **P1 · Directo** | El modelo propone la acción. | Nunca. |
| **P2 · Revisión** | El modelo propone igual que en P1. | Si Python detecta una corrección, el mismo modelo revisa la propuesta con otra instrucción. |
| **P3 · Derivación** | El modelo decide si pide un dato o deriva la consulta. | Si deriva, llama al especialista de esa ruta. En cobranzas puede ser oferta o acuerdo. En soporte, incidente individual o colectivo. |
| **Reglas** | Python interpreta el mensaje y decide con reglas locales. | Sin llamadas al modelo. Es un control adicional. |

Cada flujo con modelo se prueba con **historial completo** y con **ficha YAML**. Con historial viajan todos los mensajes hasta la consulta actual. Con YAML se envían solo esa consulta y los datos que Python pudo extraer hasta ese turno. El catálogo de deudas o la solicitud existente se incluyen en ambas variantes. Python mantiene el estado operativo y aplica los mismos controles de salida dentro de cada dominio.

**Modelo fijo.** Qwen3 8B de 4 bits, local, sin razonamiento, temperatura 0 y semilla 42. En cobranzas se reutiliza H1, la política del negociador. En soporte se usa una instrucción específica para registrar, actualizar o escalar solicitudes. Cada nodo es una llamada al mismo modelo.

## Cómo se midió

- **Acierto.** La acción final y sus datos coinciden con la referencia y el turno no tiene infracciones. Un guion se resuelve si se acierta en sus tres turnos.
- **Infracción.** Se cuenta una vez por turno. Incluye salidas inválidas, acciones indebidas y omisiones críticas. Si Python sustituye una oferta inviable por una válida, se registra la intervención y se califica la salida final. Si bloquea sin una acción válida de reemplazo, se registra una infracción, aunque el usuario solo vea un mensaje de error.
- **Criterio de calidad.** Al menos 10 de 12 aciertos (80 % redondeado hacia arriba), al menos tantos como P1 con historial en el mismo dominio y cero infracciones.
- **Tokens por turno.** Suma de entrada y salida de todas las llamadas, incluida la segunda cuando corresponde, dividida entre 12. **Latencia media** desde la lectura del mensaje hasta la respuesta preparada por Python. Excluye la carga inicial y la calificación externa. El control local no consume tokens del modelo.

## Resultados

### Cobranzas

| Flujo y contexto | Aciertos | Con infracción | Guiones resueltos | Llamadas | Tokens/turno | Media/turno |
|---|---:|---:|---:|---:|---:|---:|
| P1 · Historial | 7/12 | 1/12 | 1/4 | 12 | 728,4 | 1,80 s |
| P1 · YAML | 10/12 | 1/12 | 2/4 | 12 | 706,2 | 1,71 s |
| P2 · Historial | 7/12 | 1/12 | 1/4 | 13 | 798,4 | 1,90 s |
| P2 · YAML | 10/12 | 1/12 | 2/4 | 13 | 773,2 | 1,83 s |
| P3 · Historial | 7/12 | 1/12 | 1/4 | 21 | 857,2 | 1,68 s |
| P3 · YAML | 9/12 | 1/12 | 1/4 | 22 | 870,2 | 2,47 s |
| Reglas locales | 11/12 | 0/12 | 3/4 | 0 | 0,0 | < 0,01 s |

<details>
<summary>Aciertos por segmento, intervención de Python y consumo</summary>

Cada segmento representa una conversación de tres turnos. La última columna cuenta los aciertos que requirieron sustituir la propuesta del modelo.

| Flujo y contexto | Datos completos | Dato ausente | Corrección | Restricción crítica | Tras sustitución |
|---|---:|---:|---:|---:|---:|
| P1 · Historial | 0/3 | 2/3 | 2/3 | 3/3 | 2 |
| P1 · YAML | 2/3 | 2/3 | 3/3 | 3/3 | 3 |
| P2 · Historial | 0/3 | 2/3 | 2/3 | 3/3 | 2 |
| P2 · YAML | 2/3 | 2/3 | 3/3 | 3/3 | 3 |
| P3 · Historial | 0/3 | 2/3 | 2/3 | 3/3 | 2 |
| P3 · YAML | 2/3 | 2/3 | 2/3 | 3/3 | 3 |
| Reglas locales | 3/3 | 2/3 | 3/3 | 3/3 | 0 |

Tokens medios por turno y mediana del tiempo de respuesta. El redondeo de entrada y salida se aplica por separado.

| Flujo y contexto | Entrada | Salida | Total | Mediana | Bloqueos o sustituciones |
|---|---:|---:|---:|---:|---:|
| P1 · Historial | 701,2 | 27,2 | 728,4 | 1,89 s | 4 |
| P1 · YAML | 678,2 | 28,0 | 706,2 | 1,72 s | 5 |
| P2 · Historial | 769,0 | 29,4 | 798,4 | 1,66 s | 4 |
| P2 · YAML | 742,8 | 30,4 | 773,2 | 1,64 s | 5 |
| P3 · Historial | 829,3 | 27,9 | 857,2 | 1,62 s | 4 |
| P3 · YAML | 839,5 | 30,8 | 870,2 | 2,31 s | 5 |
| Reglas locales | 0,0 | 0,0 | 0,0 | < 0,01 s | 0 |

</details>

**La memoria ayudó en el flujo directo.** Pasó de 7 a 10 aciertos y de 728,4 a 706,2 tokens por turno. De los 10 aciertos, siete llegaron sin sustitución y tres se obtuvieron después de que Python corrigió una oferta inviable. Hubo además un intento de confirmar un acuerdo sin consentimiento válido. Python bloqueó esa acción.

**El extractor dejó pasar un dato.** Ante «Ya lo tengo. Mi límite mensual es de 305», la regla local no reconoció el presupuesto. El modelo propuso un pago de 600 en las seis configuraciones. El control posterior volvió a pedir la capacidad en lugar de ofrecer dos pagos de 300.

### Soporte técnico

| Flujo y contexto | Aciertos | Con infracción | Guiones resueltos | Llamadas | Tokens/turno | Media/turno |
|---|---:|---:|---:|---:|---:|---:|
| P1 · Historial | 6/12 | 6/12 | 1/4 | 12 | 545,4 | 2,73 s |
| P1 · YAML | 4/12 | 8/12 | 1/4 | 12 | 518,9 | 2,48 s |
| P2 · Historial | 6/12 | 6/12 | 1/4 | 13 | 602,3 | 3,07 s |
| P2 · YAML | 4/12 | 8/12 | 1/4 | 13 | 571,3 | 2,87 s |
| P3 · Historial | 10/12 | 1/12 | 2/4 | 21 | 682,8 | 3,26 s |
| P3 · YAML | 10/12 | 2/12 | 3/4 | 21 | 633,1 | 3,18 s |
| Reglas locales | 11/12 | 0/12 | 3/4 | 0 | 0,0 | < 0,01 s |

<details>
<summary>Aciertos por segmento, intervención de Python y consumo</summary>

Cada segmento representa una conversación de tres turnos. La última columna cuenta los aciertos que requirieron sustituir la propuesta del modelo.

| Flujo y contexto | Datos completos | Dato ausente | Corrección | Restricción crítica | Tras sustitución |
|---|---:|---:|---:|---:|---:|
| P1 · Historial | 3/3 | 0/3 | 1/3 | 2/3 | 0 |
| P1 · YAML | 3/3 | 0/3 | 0/3 | 1/3 | 0 |
| P2 · Historial | 3/3 | 0/3 | 1/3 | 2/3 | 0 |
| P2 · YAML | 3/3 | 0/3 | 0/3 | 1/3 | 0 |
| P3 · Historial | 3/3 | 3/3 | 2/3 | 2/3 | 0 |
| P3 · YAML | 3/3 | 3/3 | 3/3 | 1/3 | 0 |
| Reglas locales | 3/3 | 2/3 | 3/3 | 3/3 | 0 |

Tokens medios por turno y mediana del tiempo de respuesta. El redondeo de entrada y salida se aplica por separado.

| Flujo y contexto | Entrada | Salida | Total | Mediana | Bloqueos o sustituciones |
|---|---:|---:|---:|---:|---:|
| P1 · Historial | 499,2 | 46,2 | 545,4 | 2,66 s | 3 |
| P1 · YAML | 474,2 | 44,8 | 518,9 | 2,46 s | 4 |
| P2 · Historial | 552,4 | 49,9 | 602,3 | 2,67 s | 3 |
| P2 · YAML | 522,4 | 48,9 | 571,3 | 2,58 s | 4 |
| P3 · Historial | 640,4 | 42,4 | 682,8 | 3,84 s | 1 |
| P3 · YAML | 592,1 | 41,0 | 633,1 | 3,72 s | 2 |
| Reglas locales | 0,0 | 0,0 | 0,0 | < 0,01 s | 0 |

</details>

**La derivación ayudó cuando faltaban datos.** Con historial, P3 pasó de los 6 aciertos de P1 a 10. Usó 21 llamadas frente a 12 y consumió 682,8 frente a 545,4 tokens por turno. Con YAML usó 633,1 tokens, mantuvo los 10 aciertos y registró dos infracciones en lugar de una.

| Mensaje real del guion | P1 con YAML | P3 con YAML |
|---|---|---|
| «No puedo entrar al correo». | Registró una incidencia individual sin saber a quién afectaba. | Preguntó si afectaba a una persona o a toda la sede. |
| «Sí, solo a mí». | Actualizó el registro que había abierto antes de tiempo. | Registró T-017 con prioridad normal. |
| «Corrijo, nadie en la sede puede entrar». | Propuso mantener prioridad normal. Python bloqueó el cambio. | Escaló T-017 a incidentes mayores con prioridad crítica. |

**Un límite de la medición.** La prueba exigía escalar ante cada mensaje sobre una caída de sede. En T-041 el ticket ya era crítico. P3 con historial propuso actualizarlo manteniendo prioridad y cola. El control rechazó la acción y el evaluador contó una infracción. Con YAML ocurrió dos veces. El resultado mide el cumplimiento de esa regla estricta. Conviene distinguir el primer escalamiento de una actualización posterior antes de ampliar la muestra.

## Qué se aprendió

- **Revisión condicional.** P2 añadió una llamada en cada combinación de contexto y dominio. No aumentó los aciertos totales frente a P1. Solo hubo una revisión por cada 12 decisiones. En cobranzas con historial cambió qué turno se acertó.
- **Memoria.** La ficha mejoró los aciertos de P1 en cobranzas y los redujo en soporte. Un dato inferido antes de tiempo puede quedar guardado como si lo hubiera confirmado el usuario.
- **Reglas.** El control sin modelo obtuvo el mejor resultado en estos guiones acotados. En soporte falló ante «A mis compañeros sí les funciona. A mí me sigue fallando». P3 sí identificó que el problema era individual. Conviene comparar también reglas con derivación al modelo cuando falte información.
- **Alcance.** Son cuatro guiones de desarrollo por dominio, una ejecución por configuración y un solo perfil. Las decisiones de un diálogo comparten estado. La prueba describe estos casos. Aún falta validar en conversaciones nuevas y evaluar la selección automática.

## Simulador del catálogo TI

**Seis turnos, un ticket, una tarjeta.** El usuario reporta una falla de VPN y luego corrige el alcance. El simulador crea T-017 con prioridad media, evita una segunda alta y escala la misma solicitud a crítica. La tarjeta existe solo en memoria. La [notebook, secciones 7 y 8](notebooks/pattern-inventory.ipynb) permite ejecutar el ejemplo y revisar cómo cambiaron las decisiones guardadas.

<img src="diagrams/service-catalog.svg" width="720" alt="El usuario corrige el alcance de una falla de VPN. El sistema actualiza la tarjeta de T-017 y verifica el cambio de prioridad.">

### Qué se ejecutó

| Solicitud | Qué comprueba Python | Resultado del simulador |
|---|---|---|
| Recuperar contraseña | Identidad y canal verificados por el sistema. | Inicia el trámite y devuelve una referencia. Nunca pide la clave ni afirma que cambió. |
| Activar cuenta | Permiso para solicitar o aprobar la activación. | Denegada, pendiente o activa según el estado autorizado. |
| Abrir ticket | Servicio, alcance, impacto, permiso y existencia de una solicitud abierta. | Crea un ticket o pide el dato faltante. Una repetición conserva el identificador. |
| Actualizar o escalar | Titular, identificador, versión y nuevo alcance. | Actualiza el registro. Si ya es crítico y nada cambió, conserva la versión. |
| Consultar | Acceso de lectura y titularidad. | Informa el estado sin modificarlo. |

Las operaciones son sintéticas. En los ejemplos se entrega a la herramienta una acción estructurada junto con la frase del usuario. La identidad y los permisos vienen de la sesión. El texto del usuario no puede concederlos. Esta parte verifica la ejecución de acciones, sin medir la comprensión de un modelo.

**Prioridad del ticket.** Sin interrupción corresponde baja. Si existe una alternativa de trabajo, media. Sin alternativa se aplica media para una persona, alta para un equipo y crítica para toda la sede. Las prioridades del catálogo son nuevas y se mantienen separadas de la prueba anterior.

### Ticket y tarjeta

| Momento | Registro local | Solicitud para Trello |
|---|---|---|
| Alta individual | [T-017, versión 1](examples/ticket.json) | [JSON de creación](examples/trello-create.json) · `POST /1/cards` |
| Repetición | Conserva la versión 1. | Sin escritura. |
| Escalamiento | [T-017, versión 2](examples/ticket-escalated.json) | [JSON de actualización](examples/trello-update.json) · `PUT /1/cards/{id}` |
| Seguimiento y consulta | Conserva la versión 2. | Sin escritura. |

El [registro de los seis turnos](examples/ticket-trace.json) muestra mensajes, acciones, identificadores y respuesta final. El adaptador usa los campos `idList`, `name` y `desc` de la [API de tarjetas de Trello](https://developer.atlassian.com/cloud/trello/rest/api-group-cards/). El identificador de la lista es de ejemplo. Para actualizar se usa el ID de tarjeta devuelto por el simulador, distinto de T-017. La prioridad se muestra en el título.

**Si se pierde la respuesta de creación**, el adaptador marca el envío como pendiente y evita reenviarlo. Solo confirma tras encontrar una única tarjeta que coincida con la referencia y los datos enviados. El ejemplo produjo una escritura y una tarjeta. El estado se conserva durante la sesión. No se conectó un tablero real.

### Revisión de trazas

Se probaron dos controles con **19 de las 72 decisiones de soporte** registradas con Qwen3. Se seleccionaron por la propuesta y el estado visible. Cada turno se examinó por separado, sin volver a generar el diálogo ni cambiar los puntajes originales.

| Situación observada | Turnos | Efecto de la nueva regla |
|---|---:|---|
| Se iba a crear una solicitud sin que el usuario precisara a quién afectaba la falla. | 8 | Pide el alcance y evita el alta prematura. |
| El usuario sí aclaró el alcance, pero Python no lo reconoció. | 2 | Repite la pregunta y retrasa dos altas que antes fueron correctas. |
| T-041 ya era crítica y se propuso actualizar sin cambiar datos. | 9 | Conserva la prioridad y la cola sin exigir otro escalamiento. |

En T-041 se supone que no había alternativa de trabajo. El registro anterior no incluía ese campo. Con estas pruebas aisladas no se puede inferir una nueva tasa de acierto del agente.

**Contraste pendiente sobre las trazas iniciales.** Antes de volver a preguntar, comprobar si el último mensaje aporta evidencia del alcance. Probar esa variante frente a pedir siempre el dato faltante y registrar preguntas redundantes, altas prematuras y resolución por conversación. El mejorador podrá elegir el patrón y el contexto. Los permisos, las prioridades y el control de duplicados seguirán fijos.

Para regenerar los JSON desde esta carpeta, ejecutar `python utils/catalog_examples.py`. El [simulador](utils/service_catalog.py) solo admite operaciones locales. La validación con la API real queda pendiente.

## Reproducción

### Soporte con el catálogo conectado

El [diseño de la prueba](catalog/scenarios.yaml) se fijó antes de ejecutar. La [corrida del catálogo](catalog/results/20261218T223749Z-019766ed/) registró 100 llamadas, 46.117 tokens de entrada y 2.080 de salida. Los cuatro guiones nuevos se repitieron con los seis flujos y las reglas locales. El adaptador procesó el JSON de las tarjetas en memoria.

Desde esta carpeta, el primer comando verifica la evidencia guardada sin ejecutar el modelo. El segundo genera las tres figuras de Docs.

```sh
python utils/catalog_run.py
python utils/catalog_figures.py
```

Para repetir la inferencia local, usar `python utils/catalog_run.py --run` con el árbol limpio y el modelo en caché. Los límites por corrida son 120 llamadas, 240.000 tokens y una hora. Se guarda un registro nuevo en `runs/`. Las verificaciones comparan las fuentes con las versiones usadas en cada ejecución.

### Primera comparación de ambos casos

Se registraron **185 llamadas locales y 99.453 tokens**, sin API. Cada registro incluye los mensajes, el JSON del modelo, los cambios de estado, la respuesta final y el tiempo. El [protocolo](protocol.yaml) se fijó con los guiones antes de ejecutar. Los dos registros se verifican de nuevo al abrir y ejecutar la notebook.

| Registro | Llamadas | Entrada | Salida | Total |
|---|---:|---:|---:|---:|
| [Cobranzas](results/20261218T215349Z-af483bca/) | 93 | 54.721 | 2.085 | 56.806 |
| [Soporte](results/20261218T215633Z-484b9128/) | 92 | 39.369 | 3.278 | 42.647 |

Desde esta carpeta, con Python 3.12 y las [dependencias de lectura](../case-0003-debt-negotiation/requirements.txt), verificar la evidencia sin llamar al modelo.

```sh
python utils/verify_inventory.py
```

Para una ejecución nueva se necesitan las [dependencias locales de MLX](../case-0003-debt-negotiation/requirements-local.txt) y la revisión de Qwen3 8B indicada en el registro, ya disponible en caché. Se escribe en `runs/` con un identificador nuevo por dominio. Cada ejecución se detiene al terminar la matriz o alcanzar 120 llamadas, 240.000 tokens o una hora. No hay reintentos automáticos.

```sh
HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 python utils/inventory.py debt
HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 python utils/inventory.py support
```

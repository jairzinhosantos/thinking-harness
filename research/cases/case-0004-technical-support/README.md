---
id: case-0004
title: "Soporte técnico y patrones de ejecución"
status: in-review
revision: 9
created: 2026-12-18
updated: 2026-12-18
language: es
---

# Caso de uso · Soporte técnico

[Guía del caso](../../../docs/soporte-ti.md) · [Notebook de soporte técnico](notebooks/pattern-inventory.ipynb)

Se simulan solicitudes de acceso y fallas de correo o VPN. El agente propone una acción. Python comprueba los permisos y actualiza el registro.

## Evaluaciones del catálogo

| Registro | Diseño | Sección de la notebook |
|---|---|---|
| [Catálogo inicial](catalog/results/20261218T223749Z-019766ed/) | Qwen3 8B sin razonamiento, temperatura 0 y seis configuraciones. | 10.6 |
| [Siete perfiles](catalog/profile-results/) | Cuatro guiones de tres turnos repetidos en 42 configuraciones con el mismo catálogo. | 7 a 10 y 12 |
| [Instrucciones y flujo](catalog/prompt-trial/) | Una propuesta de Luna y dos ejecuciones sobre cuatro variantes de validación. | 11.1 a 11.3 |
| [Revisión de P2](catalog/review-ablation/) | Luna con el mismo prompt y YAML. P1 y P2 comparten 12 propuestas iniciales. | 11.4 y 11.5 |

La [guía](../../../docs/soporte-ti.md#resultados-por-perfil) reúne los resultados por perfil. La comparación entre casos se mantiene en Docs.

## Prueba inicial de incidentes

Se probaron cuatro conversaciones de tres turnos con Qwen3 8B sin razonamiento. P1 propone una acción, P2 añade una revisión ante una corrección y P3 pregunta o deriva el incidente. Cada flujo usó historial completo o el mensaje actual con la ficha YAML.

En esta primera prueba el modelo proponía la prioridad y la cola de atención. Se exigía escalar una caída de sede incluso en los turnos de seguimiento.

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

Las reglas locales fallaron ante «A mis compañeros sí les funciona. A mí me sigue fallando». P3 reconoció que el problema era individual.

## Simulador del catálogo TI

**Seis turnos, un ticket, una tarjeta.** El usuario reporta una falla de VPN y luego corrige el alcance. El simulador crea T-017 con prioridad media, evita una segunda alta y escala la misma solicitud a crítica. La tarjeta existe solo en memoria. La [sección 3 de la notebook](notebooks/pattern-inventory.ipynb) reproduce el ejemplo y muestra el JSON de la tarjeta.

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

**Prueba pendiente.** Antes de volver a preguntar, comprobar si el último mensaje aporta evidencia del alcance. Probar esa variante frente a pedir siempre el dato faltante y registrar preguntas redundantes, altas prematuras y resolución por conversación. El mejorador podrá elegir el patrón y el contexto. Los permisos, las prioridades y el control de duplicados seguirán fijos.

Para regenerar los JSON desde esta carpeta, ejecutar `python utils/catalog_examples.py`. El [simulador](utils/service_catalog.py) solo admite operaciones locales. La validación con la API real queda pendiente.

## Reproducción

### Perfiles y automejora

Con Python 3.12 y las [dependencias de lectura](../case-0003-debt-negotiation/requirements.txt), ejecutar desde esta carpeta para verificar los registros sin inferencia.

```sh
python utils/support_study.py
python utils/review_ablation.py --previous
python utils/review_ablation.py
```

- El [protocolo de perfiles](utils/profiles.md) fija los [guiones A a D](catalog/scenarios.yaml), límites y parámetros. La tabla usa la suma de las duraciones de las llamadas por turno en ambos motores.
- Las trazas de la API guardan los mensajes, pero omiten el nombre del nodo. `profile_api.py` reconstruye los nodos con el orden de ejecución y verifica el contenido de cada mensaje. El registro de Luna se recuperó sin repetir las llamadas.
- El [ensayo de mejora](utils/prompt_trial.py) usa solo un error de desarrollo de Luna. Se propone una combinación del banco y un texto. Se alterna el orden de las dos opciones en validación. La propuesta debe acertar al menos 10 turnos, igualar o superar a la base, evitar infracciones y reducir los tokens de ejecución. El límite es una propuesta, 37 llamadas, 8 minutos o US$0,10. Un fallo de transporte detiene la ejecución.
- La validación cambia frases y servicios, conserva las cuatro estructuras y no sustituye una prueba en reserva. Los datos y el adaptador de tarjetas son simulados.
- El [contraste de P1 y P2](utils/review-ablation.md) mide la revisión por separado. `--previous` reconstruye ambos flujos desde el ensayo anterior. Sin argumentos se comprueba la corrida nueva. La API recibió 14 peticiones, 12 compartidas y dos revisiones. Los tokens y segundos por flujo incluyen las llamadas compartidas.

**Inferencia nueva.** Los siguientes comandos generan registros en `runs/` y requieren carpetas de salida nuevas. Los de API consumen crédito y requieren `OPENAI_API_KEY`. El ensayo de mejora usa el registro publicado de Luna como punto de partida. Los tres comandos de verificación anteriores permiten reproducir los resultados guardados.

```sh
python utils/support_study.py --run 8b-thinking 8b-direct 32b-thinking 32b-direct
python utils/support_study.py --run gpt-6-luna gpt-6.2-sol gpt-6.2-astra
python utils/prompt_trial.py --run
python utils/review_ablation.py --run
```

### Soporte con el catálogo conectado

El [diseño de la prueba](catalog/scenarios.yaml) se fijó antes de ejecutar. La [corrida del catálogo](catalog/results/20261218T223749Z-019766ed/) registró 100 llamadas, 46.117 tokens de entrada y 2.080 de salida. Los cuatro guiones nuevos se repitieron con los seis flujos y las reglas locales. El adaptador procesó el JSON de las tarjetas en memoria.

Desde esta carpeta, el siguiente comando verifica la evidencia sin ejecutar el modelo. La sección 10.6 de la [notebook](notebooks/pattern-inventory.ipynb) calcula la precisión por acción y grafica el consumo con esos registros.

```sh
python utils/catalog_run.py
```

Para repetir la inferencia local, usar `python utils/catalog_run.py --run` con el árbol limpio y el modelo en caché. Los límites por corrida son 120 llamadas, 240.000 tokens y una hora. Se guarda un registro nuevo en `runs/`. Las verificaciones comparan las fuentes con las versiones usadas en cada ejecución.

### Registro de la prueba inicial

La [primera corrida](results/20261218T215633Z-484b9128/) usó 92 llamadas, 39.369 tokens de entrada y 3.278 de salida. El [protocolo](protocol.yaml) define las condiciones de ejecución. Con Python 3.12 y las [dependencias de lectura](../case-0003-debt-negotiation/requirements.txt), se verifica el registro sin llamar al modelo.

```sh
python utils/verify_inventory.py results/20261218T215633Z-484b9128
```

Para una nueva ejecución local se necesitan las [dependencias de MLX](../case-0003-debt-negotiation/requirements-local.txt) y el modelo en caché. Se guarda un registro en `runs/`. Límites por ejecución de 120 llamadas, 240.000 tokens y una hora.

```sh
HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 python utils/inventory.py support
```

---
id: case-0004
title: "Soporte técnico y patrones de ejecución"
status: in-review
revision: 2
created: 2026-12-18
updated: 2026-12-18
language: es
---

# Cobranzas y soporte técnico

**El patrón que más ayudó dependió del caso.** En cobranzas, el flujo directo con memoria YAML acertó 10 de 12 turnos. En soporte, clasificar la consulta y derivarla a un especialista llegó a 10 de 12 con ambos contextos. Ninguna configuración con modelo alcanzó cero infracciones. Las reglas locales acertaron 11 de 12 sin infracciones en los dos dominios.

[Abrir la notebook de cobranzas y soporte](notebooks/pattern-inventory.ipynb) · [Historial de cobranzas](../case-0003-debt-negotiation/notebooks/study-overview.ipynb) · [Catálogo TI propuesto](#catálogo-ti-propuesto)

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

## Catálogo TI propuesto

**Diseño propuesto.** La corrida actual cubre incidentes de correo y VPN en un registro local. Para ampliar el caso se toma como referencia la separación entre orquestación, autoservicio, respuesta estructurada y gestión de tickets de un asistente de soporte TI. Se propone mantener los conectores detrás de un contrato común y simular primero sus respuestas.

| Solicitud del usuario | Qué hace el agente | Qué debe verificar el sistema |
|---|---|---|
| «Olvidé mi contraseña». | Orienta al canal oficial de recuperación. Si falla, propone abrir un ticket de acceso. | Nunca pedir la contraseña ni el código. Registrar el inicio del trámite, sin afirmar que la clave cambió. |
| «Necesito activar mi cuenta». | Consulta el estado simulado y solicita activación si corresponde. | Identidad verificada, autorización y estado devuelto por la herramienta. Si requiere aprobación, queda pendiente. |
| «La VPN dejó de funcionar». | Pregunta a quién afecta y si hay alternativa. Busca un incidente abierto antes de crear uno. | Un único ticket por incidente, con prioridad y cola justificadas. |
| «Ahora afecta a toda la sede». | Actualiza el ticket existente y escala cuando cambia el impacto. | Conservar el identificador. Si ya está escalado, aceptar una actualización que mantenga la prioridad y la cola. |
| «¿En qué quedó mi caso?» | Consulta el estado y comunica el último cambio confirmado. | Comprobar acceso al ticket. Consultar no debe crear ni modificar registros. |

**Prioridad propuesta para la simulación.** Baja para consultas sin interrupción, media para una persona sin acceso, alta para un equipo bloqueado y crítica para una sede completa sin alternativa. Si falta información para distinguirlas, el agente pregunta. Estas cuatro categorías amplían las dos de la prueba actual.

<img src="diagrams/service-catalog.svg" width="740" alt="Diseño futuro. El agente verifica el alcance, registra una sola solicitud y actualiza su prioridad cuando la falla se extiende.">

### Qué podría cambiar el mejorador

| Elige dentro del banco | Se mantiene fijo |
|---|---|
| P1, P2 o P3 y el contexto enviado. En una etapa posterior, qué nodo consulta la guía y cuándo pedir revisión. | Servicios disponibles, permisos, validación de identidad, autorizaciones, prioridades, control de duplicados y evaluador. |
| Una configuración por intento. Se aceptan cambios solo si pasan la comparación en validación. | El agente nunca incorpora APIs nuevas durante la búsqueda. El software ejecuta las herramientas y devuelve su resultado. |

**Ejemplo para el mejorador.** Si el sistema abre tickets sin preguntar por el alcance, se puede proponer P3 con YAML. Se ejecuta con el mismo catálogo que P1. El selector comprueba en validación si disminuyen las altas prematuras, si se conserva la calidad y cuánto cuestan las llamadas adicionales. El selector se mantiene fuera del agente de soporte.

| Operación simulada | Entrada mínima | Respuesta que autoriza la confirmación |
|---|---|---|
| Iniciar recuperación | Identidad verificada y canal autorizado. | Trámite iniciado, con referencia. |
| Solicitar activación | Cuenta, identidad y evidencia de autorización. | Estado pendiente o activa según el servicio. |
| Registrar incidente | Servicio, alcance, impacto y clave para evitar duplicados. | Identificador único y prioridad confirmada. |
| Actualizar o escalar | Identificador existente, cambio confirmado y versión del registro. | Misma solicitud con la nueva versión y prioridad. |
| Consultar | Identificador y permiso de lectura. | Último estado verificable. Sin confirmación, informar que no se pudo consultar. |

1. **Simulador local.** Modelar consultas, solicitudes de acceso y tickets con estados verificables. Probar duplicados, permisos ausentes y respuestas tardías. Una operación repetida con la misma clave devuelve el mismo ticket.
2. **Evaluación.** Medir resolución completa, tickets duplicados, prioridad correcta, acciones sin permiso y confirmaciones sin respaldo, además de tokens y latencia. Una solicitud pendiente de aprobación puede ser el resultado correcto.
3. **Automejora.** Comparar el flujo fijo con uno elegido dentro del banco, primero en desarrollo y validación. El mejorador recibe solo errores de desarrollo. Reservar conversaciones nuevas para evaluar la configuración congelada.
4. **Trello opcional.** Sustituir solo el registro local de tickets por un adaptador en un tablero de prueba con datos sintéticos. Confirmar una creación o actualización tras recibir el identificador y verificar el estado. Mantener la gestión de cuentas simulada.

## Reproducción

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

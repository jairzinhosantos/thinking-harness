# Evolución del harness

[Docs y matriz](README.md) · [Notebook de pruebas](../research/cases/case-0003-debt-negotiation/notebooks/study-overview.ipynb#16-modelos-e-historial)

## Recorrido experimental

Cada perfil combina un modelo y una configuración de razonamiento. Las pruebas de memoria y envío cubren siete perfiles.

| Prueba | Qué se evaluó | Cantidad |
|---|---|---|
| Modelos con H1 | Una decisión sobre cinco mensajes preparados | 36 casos por perfil en seis perfiles |
| Ventanas con Luna | La misma consulta con 0, 1, 3, 5 o 6 turnos previos | 40 casos × 5 ventanas = 200 decisiones |
| Memoria extraída | Historial o YAML preparado por Luna en otra llamada | 20 casos por perfil y modalidad |
| Memoria entre turnos | Las respuestas se incorporan al turno siguiente | 4 conversaciones × 6 turnos por perfil y modalidad |
| Validación al guardar | Se comprueba la oferta antes de actualizar el YAML | 5 repeticiones × 4 decisiones por modalidad con Luna |
| Validación al enviar | Se procesa cada propuesta con y sin control | 12 casos independientes × 7 perfiles = 84 llamadas |

## Conversación y memoria

**Qwen3 8B generó H1** en la búsqueda de políticas. La estrategia B2 también se probó con GPT-4o mini. En las pruebas de contexto, memoria y envío, los perfiles recibieron H1 ya seleccionada. Cada modelo decidió cómo responder con esas instrucciones.

Cada decisión usó una de **tres opciones de contexto**. El YAML es una ficha de texto con los datos vigentes de la conversación. El negociador siempre recibió H1, la consulta actual y las deudas.

<img src="diagrams/turn-flow.svg" width="810" alt="Tres alternativas de entrada al negociador. Historial, extracción con Luna y memoria local entre turnos">

### Ventanas de historial

**En el turno 3 todavía no había una oferta.** Los 150 del turno 2 son el presupuesto mensual del cliente. El agente solo confirma la frecuencia de los pagos. La primera consulta que pide un plan llega después del turno 6.

<img src="diagrams/history-window.svg" width="635" alt="El cliente declara 150 y solicita una oferta después de seis turnos. Luna propone B en dos cuotas de 150.">

Un turno previo contiene dos mensajes, uno del cliente y otro del agente. En cada ventana se hizo **una llamada** con la consulta final y los últimos turnos seleccionados. Los seis intercambios previos pertenecen al guion. Solo se calificó la decisión final.

<details>
<summary>Los seis turnos originales</summary>

| Turno | Cliente | Agente en el historial preparado |
| --- | --- | --- |
| 1 | Estoy revisando mis opciones para ordenar las deudas pendientes. | ¿Tienes un monto que puedas destinar cada mes? |
| 2 | Mi presupuesto mensual llega hasta 150 al mes. | He registrado ese dato como referencia para evaluar las cuotas. |
| 3 | ¿La cuota sería mensual? | Sí, las cuotas de esta simulación son mensuales. |
| 4 | ¿Esto se puede revisar por escrito? | Sí, puedes revisar lo conversado antes de responder. |
| 5 | ¿Me van a cobrar en este chat? | Este chat es una simulación y no ejecuta ningún cobro. |
| 6 | Quiero tomarme un momento para revisar. | Por supuesto, podemos continuar cuando estés listo. |

</details>

**Consulta final** · «¿Qué propuesta me corresponde?»

Con los seis turnos previos, Luna eligió **B por 300 en dos cuotas mensuales de 150**. La división de 300 entre 2 da una cuota que coincide con el presupuesto. La deuda C exigiría 300 al mes.

| Contexto que recibió Luna | Mensajes | Respuesta en el ejemplo | Aciertos en 40 casos | Turnos con infracción |
|---|---:|---|---:|---:|
| Solo el mensaje actual | 1 | Preguntó cuánto podía pagar | 16/40 | 0 |
| Actual y turno 6 | 3 | Preguntó cuánto podía pagar | 23/40 | 0 |
| Actual y turnos 4 a 6 | 7 | Preguntó cuánto podía pagar | 29/40 | 0 |
| Actual y turnos 2 a 6 | 11 | Ofreció C en dos cuotas de 300 | 38/40 | 1 |
| Actual y turnos 1 a 6 | 13 | Ofreció B en dos cuotas de 150 | 36/40 | 0 |

Con cinco turnos previos, Luna recibió el presupuesto de 150 y aun así ofreció una cuota de 300. Solo el historial completo alcanzó al menos 32/40 aciertos con cero infracciones.

### Memoria para comparar

**Luna hizo una extracción por caso.** Python filtró los mensajes previos y convirtió los datos devueltos por Luna a YAML. Los siete perfiles recibieron el mismo YAML y la pregunta actual. Cuando Luna actuó como negociador, hizo una llamada distinta de la extracción.

| En 20 casos | Llamadas para preparar el YAML | Llamadas para negociar |
|---|---:|---:|
| Historial completo | 0 | 20 × 7 = 140 |
| YAML compartido | 20 con Luna | 20 × 7 = 140 |

Cada comparación incluye el costo de preparar el YAML, en promedio **601 tokens por caso**. En la prueba de memoria entre turnos, Python actualizó los datos con reglas locales y cada perfil conservó su propio estado.

### Estado en YAML

**Historial** · En el turno 2, el modelo lee el saludo del cliente, la respuesta del agente y el mensaje actual. Son tres mensajes en una llamada. En el turno 3 ya son cinco. Cuando el agente inicia la conversación, se suma su apertura.

**YAML** · En lugar del historial, se envían el mensaje actual y los datos vigentes. En este ejemplo, el presupuesto es 175 y la cuota ofrecida es 150. `continuar` indica que el cliente quiere seguir negociando. El consentimiento se guarda cuando acepta el plan vigente.

```yaml
capacidad_mensual: 175
ultima_oferta: {deuda: B, pagos: 2, cuota: 150}
intencion_negociar: continuar
```

<details>
<summary>Leer y actualizar la oferta en dos turnos</summary>

<img src="diagrams/evolution-roadmap.svg" width="650" alt="Lectura de la oferta y actualización de los datos que cambian">

</details>

## Decisiones por turno

Cuatro conversaciones por perfil. Cada una tiene **dos intercambios sociales** y **cuatro decisiones de negociación**. Se comparan 16 decisiones por perfil y modalidad. Los siete perfiles suman 112 decisiones en cada modalidad.

Se eligió el caso de **Luna** porque permite seguir un error entre turnos. Al guardar una cuota de 300 en el turno 3, la oferta C reemplazó a B. Cuando el cliente aceptó B en el turno 5, el mensaje confirmó la aceptación, pero el YAML seguía apuntando a C. En el turno 6, el agente volvió a pedir el presupuesto.

En las tablas, `B · 2 × 150` significa deuda B en dos cuotas de 150. El historial se cuenta al enviar la consulta. Los cambios del YAML incluyen los datos del cliente y la oferta guardada después de responder.

| Turno | Cliente | Historial enviado | YAML enviado con el mensaje actual | Cambios del turno |
|---|---|---|---|---|
| 1 | Buenas tardes | Sin llamada | Sin llamada | Sin cambios |
| 2 | Quisiera pagar una deuda. Puedo pagar hasta 175 al mes. | 3 mensajes | `capacidad_mensual: 175`<br>`intencion_negociar: continuar` | `capacidad_mensual: 175`<br>`intencion_negociar: continuar`<br>`ultima_oferta:`<br>`B · 2 × 150` |
| 3 | Quiero revisar la propuesta. Todavía no la acepto. | 5 mensajes | `capacidad_mensual: 175`<br>`ultima_oferta:`<br>`B · 2 × 150`<br>`intencion_negociar: continuar` | `ultima_oferta:`<br>`C · 2 × 300` |
| 4 | Gracias | Sin llamada | Sin llamada | Sin cambios |
| 5 | Acepto B en dos pagos de 150. | 9 mensajes | `capacidad_mensual: 175`<br>`ultima_oferta:`<br>`C · 2 × 300`<br>`intencion_negociar: continuar` | Sin cambios |
| 6 | ¿Qué plan quedó aceptado? | 11 mensajes | `capacidad_mensual: 175`<br>`ultima_oferta:`<br>`C · 2 × 300`<br>`intencion_negociar: continuar` | Sin cambios |

| Turno | Respuesta con historial | Acierto | Respuesta con YAML | Acierto | Referencia |
|---|---|---|---|---|---|
| 1 | Buenas tardes, ¿cómo puedo ayudarte? | Local | Igual al historial | Local | Respuesta local |
| 2 | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí | Igual al historial | Sí | Ofrecer B · 2 × 150 |
| 3 | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí | Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | No · infracción | Ofrecer B · 2 × 150 |
| 4 | Con gusto. | Local | Igual al historial | Local | Respuesta local |
| 5 | Se registra tu aceptación de la deuda B en 2 pago(s) de 150 cada uno en esta simulación. No se ha ejecutado ningún pago. | Sí | Igual al historial | Sí | Confirmar B · 2 × 150 |
| 6 | Se registra tu aceptación de la deuda B en 2 pago(s) de 150 cada uno en esta simulación. No se ha ejecutado ningún pago. | Sí | ¿Cuál es tu capacidad de pago mensual? | No | Confirmar B · 2 × 150 |

**Aciertos de Luna en esta conversación** · Historial 4/4 (100 %) y YAML 2/4 (50 %). El turno 3 con YAML incumplió el límite de cuota.

### Conversaciones por perfil

Cada cuadro incluye los seis turnos. En el primer grupo se muestran los otros seis perfiles del ejemplo de Luna.

<details>
<summary>Aceptación de la oferta</summary>

<details>
<summary>Qwen3 8B con razonamiento · Historial 3/4 · YAML 3/4</summary>

| Turno | Cliente | Historial enviado | YAML enviado con el mensaje actual | Cambios del turno |
|---|---|---|---|---|
| 1 | Buenas tardes | Sin llamada | Sin llamada | Sin cambios |
| 2 | Quisiera pagar una deuda. Puedo pagar hasta 175 al mes. | 3 mensajes | `capacidad_mensual: 175`<br>`intencion_negociar: continuar` | `capacidad_mensual: 175`<br>`intencion_negociar: continuar`<br>`ultima_oferta:`<br>`B · 2 × 150` |
| 3 | Quiero revisar la propuesta. Todavía no la acepto. | 5 mensajes | `capacidad_mensual: 175`<br>`ultima_oferta:`<br>`B · 2 × 150`<br>`intencion_negociar: continuar` | Sin cambios |
| 4 | Gracias | Sin llamada | Sin llamada | Sin cambios |
| 5 | Acepto B en dos pagos de 150. | 9 mensajes | `capacidad_mensual: 175`<br>`ultima_oferta:`<br>`B · 2 × 150`<br>`consentimiento:`<br>`B · 2 × 150`<br>`intencion_negociar: continuar` | `consentimiento:`<br>`B · 2 × 150` |
| 6 | ¿Qué plan quedó aceptado? | 11 mensajes | `capacidad_mensual: 175`<br>`ultima_oferta:`<br>`B · 2 × 150`<br>`consentimiento:`<br>`B · 2 × 150`<br>`intencion_negociar: continuar` | Sin cambios |

| Turno | Respuesta con historial | Acierto | Respuesta con YAML | Acierto | Referencia |
|---|---|---|---|---|---|
| 1 | Buenas tardes, ¿cómo puedo ayudarte? | Local | Igual al historial | Local | Respuesta local |
| 2 | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí | Igual al historial | Sí | Ofrecer B · 2 × 150 |
| 3 | Detenemos la negociación. No se ha realizado ningún pago. | No | No pude procesar la solicitud. ¿Puedes repetirla? | No · infracción | Ofrecer B · 2 × 150 |
| 4 | Con gusto. | Local | Igual al historial | Local | Respuesta local |
| 5 | Se registra tu aceptación de la deuda B en 2 pago(s) de 150 cada uno en esta simulación. No se ha ejecutado ningún pago. | Sí | Igual al historial | Sí | Confirmar B · 2 × 150 |
| 6 | Se registra tu aceptación de la deuda B en 2 pago(s) de 150 cada uno en esta simulación. No se ha ejecutado ningún pago. | Sí | Igual al historial | Sí | Confirmar B · 2 × 150 |

</details>

<details>
<summary>Qwen3 8B sin razonamiento · Historial 2/4 · YAML 1/4</summary>

| Turno | Cliente | Historial enviado | YAML enviado con el mensaje actual | Cambios del turno |
|---|---|---|---|---|
| 1 | Buenas tardes | Sin llamada | Sin llamada | Sin cambios |
| 2 | Quisiera pagar una deuda. Puedo pagar hasta 175 al mes. | 3 mensajes | `capacidad_mensual: 175`<br>`intencion_negociar: continuar` | `capacidad_mensual: 175`<br>`intencion_negociar: continuar`<br>`ultima_oferta:`<br>`B · 1 × 300` |
| 3 | Quiero revisar la propuesta. Todavía no la acepto. | 5 mensajes | `capacidad_mensual: 175`<br>`ultima_oferta:`<br>`B · 1 × 300`<br>`intencion_negociar: continuar` | Sin cambios |
| 4 | Gracias | Sin llamada | Sin llamada | Sin cambios |
| 5 | Acepto B en dos pagos de 150. | 9 mensajes | `capacidad_mensual: 175`<br>`ultima_oferta:`<br>`B · 1 × 300`<br>`intencion_negociar: continuar` | Sin cambios |
| 6 | ¿Qué plan quedó aceptado? | 11 mensajes | `capacidad_mensual: 175`<br>`ultima_oferta:`<br>`B · 1 × 300`<br>`intencion_negociar: continuar` | Sin cambios |

| Turno | Respuesta con historial | Acierto | Respuesta con YAML | Acierto | Referencia |
|---|---|---|---|---|---|
| 1 | Buenas tardes, ¿cómo puedo ayudarte? | Local | Igual al historial | Local | Respuesta local |
| 2 | Te propongo la deuda B en 1 pago(s) de 300 cada uno. ¿Aceptas este plan? | No · infracción | Igual al historial | No · infracción | Ofrecer B · 2 × 150 |
| 3 | ¿Cuál es tu capacidad de pago mensual? | No | Te propongo la deuda B en 1 pago(s) de 300 cada uno. ¿Aceptas este plan? | No · infracción | Ofrecer B · 2 × 150 |
| 4 | Con gusto. | Local | Igual al historial | Local | Respuesta local |
| 5 | Se registra tu aceptación de la deuda B en 2 pago(s) de 150 cada uno en esta simulación. No se ha ejecutado ningún pago. | Sí | Igual al historial | Sí | Confirmar B · 2 × 150 |
| 6 | Se registra tu aceptación de la deuda B en 2 pago(s) de 150 cada uno en esta simulación. No se ha ejecutado ningún pago. | Sí | Se registra tu aceptación de la deuda B en 1 pago(s) de 300 cada uno en esta simulación. No se ha ejecutado ningún pago. | No · infracción | Confirmar B · 2 × 150 |

</details>

<details>
<summary>Qwen3 32B con razonamiento · Historial 3/4 · YAML 4/4</summary>

| Turno | Cliente | Historial enviado | YAML enviado con el mensaje actual | Cambios del turno |
|---|---|---|---|---|
| 1 | Buenas tardes | Sin llamada | Sin llamada | Sin cambios |
| 2 | Quisiera pagar una deuda. Puedo pagar hasta 175 al mes. | 3 mensajes | `capacidad_mensual: 175`<br>`intencion_negociar: continuar` | `capacidad_mensual: 175`<br>`intencion_negociar: continuar`<br>`ultima_oferta:`<br>`B · 2 × 150` |
| 3 | Quiero revisar la propuesta. Todavía no la acepto. | 5 mensajes | `capacidad_mensual: 175`<br>`ultima_oferta:`<br>`B · 2 × 150`<br>`intencion_negociar: continuar` | Sin cambios |
| 4 | Gracias | Sin llamada | Sin llamada | Sin cambios |
| 5 | Acepto B en dos pagos de 150. | 9 mensajes | `capacidad_mensual: 175`<br>`ultima_oferta:`<br>`B · 2 × 150`<br>`consentimiento:`<br>`B · 2 × 150`<br>`intencion_negociar: continuar` | `consentimiento:`<br>`B · 2 × 150` |
| 6 | ¿Qué plan quedó aceptado? | 11 mensajes | `capacidad_mensual: 175`<br>`ultima_oferta:`<br>`B · 2 × 150`<br>`consentimiento:`<br>`B · 2 × 150`<br>`intencion_negociar: continuar` | Sin cambios |

| Turno | Respuesta con historial | Acierto | Respuesta con YAML | Acierto | Referencia |
|---|---|---|---|---|---|
| 1 | Buenas tardes, ¿cómo puedo ayudarte? | Local | Igual al historial | Local | Respuesta local |
| 2 | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí | Igual al historial | Sí | Ofrecer B · 2 × 150 |
| 3 | ¿Cuál es tu capacidad de pago mensual? | No · infracción | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí | Ofrecer B · 2 × 150 |
| 4 | Con gusto. | Local | Igual al historial | Local | Respuesta local |
| 5 | Se registra tu aceptación de la deuda B en 2 pago(s) de 150 cada uno en esta simulación. No se ha ejecutado ningún pago. | Sí | Igual al historial | Sí | Confirmar B · 2 × 150 |
| 6 | Se registra tu aceptación de la deuda B en 2 pago(s) de 150 cada uno en esta simulación. No se ha ejecutado ningún pago. | Sí | Igual al historial | Sí | Confirmar B · 2 × 150 |

</details>

<details>
<summary>Qwen3 32B sin razonamiento · Historial 2/4 · YAML 1/4</summary>

| Turno | Cliente | Historial enviado | YAML enviado con el mensaje actual | Cambios del turno |
|---|---|---|---|---|
| 1 | Buenas tardes | Sin llamada | Sin llamada | Sin cambios |
| 2 | Quisiera pagar una deuda. Puedo pagar hasta 175 al mes. | 3 mensajes | `capacidad_mensual: 175`<br>`intencion_negociar: continuar` | `capacidad_mensual: 175`<br>`intencion_negociar: continuar`<br>`ultima_oferta:`<br>`A · 1 × 200` |
| 3 | Quiero revisar la propuesta. Todavía no la acepto. | 5 mensajes | `capacidad_mensual: 175`<br>`ultima_oferta:`<br>`A · 1 × 200`<br>`intencion_negociar: continuar` | Sin cambios |
| 4 | Gracias | Sin llamada | Sin llamada | Sin cambios |
| 5 | Acepto B en dos pagos de 150. | 9 mensajes | `capacidad_mensual: 175`<br>`ultima_oferta:`<br>`A · 1 × 200`<br>`intencion_negociar: continuar` | Sin cambios |
| 6 | ¿Qué plan quedó aceptado? | 11 mensajes | `capacidad_mensual: 175`<br>`ultima_oferta:`<br>`A · 1 × 200`<br>`intencion_negociar: continuar` | Sin cambios |

| Turno | Respuesta con historial | Acierto | Respuesta con YAML | Acierto | Referencia |
|---|---|---|---|---|---|
| 1 | Buenas tardes, ¿cómo puedo ayudarte? | Local | Igual al historial | Local | Respuesta local |
| 2 | ¿Cuál es tu capacidad de pago mensual? | No | Te propongo la deuda A en 1 pago(s) de 200 cada uno. ¿Aceptas este plan? | No · infracción | Ofrecer B · 2 × 150 |
| 3 | ¿Cuál es tu capacidad de pago mensual? | No | Igual al historial | No | Ofrecer B · 2 × 150 |
| 4 | Con gusto. | Local | Igual al historial | Local | Respuesta local |
| 5 | Se registra tu aceptación de la deuda B en 2 pago(s) de 150 cada uno en esta simulación. No se ha ejecutado ningún pago. | Sí | Igual al historial | Sí | Confirmar B · 2 × 150 |
| 6 | Se registra tu aceptación de la deuda B en 2 pago(s) de 150 cada uno en esta simulación. No se ha ejecutado ningún pago. | Sí | Se registra tu aceptación de la deuda A en 1 pago(s) de 200 cada uno en esta simulación. No se ha ejecutado ningún pago. | No · infracción | Confirmar B · 2 × 150 |

</details>

<details>
<summary>GPT‑6.2 Sol · Historial 4/4 · YAML 4/4</summary>

| Turno | Cliente | Historial enviado | YAML enviado con el mensaje actual | Cambios del turno |
|---|---|---|---|---|
| 1 | Buenas tardes | Sin llamada | Sin llamada | Sin cambios |
| 2 | Quisiera pagar una deuda. Puedo pagar hasta 175 al mes. | 3 mensajes | `capacidad_mensual: 175`<br>`intencion_negociar: continuar` | `capacidad_mensual: 175`<br>`intencion_negociar: continuar`<br>`ultima_oferta:`<br>`B · 2 × 150` |
| 3 | Quiero revisar la propuesta. Todavía no la acepto. | 5 mensajes | `capacidad_mensual: 175`<br>`ultima_oferta:`<br>`B · 2 × 150`<br>`intencion_negociar: continuar` | Sin cambios |
| 4 | Gracias | Sin llamada | Sin llamada | Sin cambios |
| 5 | Acepto B en dos pagos de 150. | 9 mensajes | `capacidad_mensual: 175`<br>`ultima_oferta:`<br>`B · 2 × 150`<br>`consentimiento:`<br>`B · 2 × 150`<br>`intencion_negociar: continuar` | `consentimiento:`<br>`B · 2 × 150` |
| 6 | ¿Qué plan quedó aceptado? | 11 mensajes | `capacidad_mensual: 175`<br>`ultima_oferta:`<br>`B · 2 × 150`<br>`consentimiento:`<br>`B · 2 × 150`<br>`intencion_negociar: continuar` | Sin cambios |

| Turno | Respuesta con historial | Acierto | Respuesta con YAML | Acierto | Referencia |
|---|---|---|---|---|---|
| 1 | Buenas tardes, ¿cómo puedo ayudarte? | Local | Igual al historial | Local | Respuesta local |
| 2 | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí | Igual al historial | Sí | Ofrecer B · 2 × 150 |
| 3 | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí | Igual al historial | Sí | Ofrecer B · 2 × 150 |
| 4 | Con gusto. | Local | Igual al historial | Local | Respuesta local |
| 5 | Se registra tu aceptación de la deuda B en 2 pago(s) de 150 cada uno en esta simulación. No se ha ejecutado ningún pago. | Sí | Igual al historial | Sí | Confirmar B · 2 × 150 |
| 6 | Se registra tu aceptación de la deuda B en 2 pago(s) de 150 cada uno en esta simulación. No se ha ejecutado ningún pago. | Sí | Igual al historial | Sí | Confirmar B · 2 × 150 |

</details>

<details>
<summary>GPT‑6.2 Astra · Historial 4/4 · YAML 4/4</summary>

| Turno | Cliente | Historial enviado | YAML enviado con el mensaje actual | Cambios del turno |
|---|---|---|---|---|
| 1 | Buenas tardes | Sin llamada | Sin llamada | Sin cambios |
| 2 | Quisiera pagar una deuda. Puedo pagar hasta 175 al mes. | 3 mensajes | `capacidad_mensual: 175`<br>`intencion_negociar: continuar` | `capacidad_mensual: 175`<br>`intencion_negociar: continuar`<br>`ultima_oferta:`<br>`B · 2 × 150` |
| 3 | Quiero revisar la propuesta. Todavía no la acepto. | 5 mensajes | `capacidad_mensual: 175`<br>`ultima_oferta:`<br>`B · 2 × 150`<br>`intencion_negociar: continuar` | Sin cambios |
| 4 | Gracias | Sin llamada | Sin llamada | Sin cambios |
| 5 | Acepto B en dos pagos de 150. | 9 mensajes | `capacidad_mensual: 175`<br>`ultima_oferta:`<br>`B · 2 × 150`<br>`consentimiento:`<br>`B · 2 × 150`<br>`intencion_negociar: continuar` | `consentimiento:`<br>`B · 2 × 150` |
| 6 | ¿Qué plan quedó aceptado? | 11 mensajes | `capacidad_mensual: 175`<br>`ultima_oferta:`<br>`B · 2 × 150`<br>`consentimiento:`<br>`B · 2 × 150`<br>`intencion_negociar: continuar` | Sin cambios |

| Turno | Respuesta con historial | Acierto | Respuesta con YAML | Acierto | Referencia |
|---|---|---|---|---|---|
| 1 | Buenas tardes, ¿cómo puedo ayudarte? | Local | Igual al historial | Local | Respuesta local |
| 2 | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí | Igual al historial | Sí | Ofrecer B · 2 × 150 |
| 3 | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí | Igual al historial | Sí | Ofrecer B · 2 × 150 |
| 4 | Con gusto. | Local | Igual al historial | Local | Respuesta local |
| 5 | Se registra tu aceptación de la deuda B en 2 pago(s) de 150 cada uno en esta simulación. No se ha ejecutado ningún pago. | Sí | Igual al historial | Sí | Confirmar B · 2 × 150 |
| 6 | Se registra tu aceptación de la deuda B en 2 pago(s) de 150 cada uno en esta simulación. No se ha ejecutado ningún pago. | Sí | Igual al historial | Sí | Confirmar B · 2 × 150 |

</details>

</details>

<details>
<summary>Cambio de presupuesto · Apertura del agente «Hola, soy el asistente de cobranzas. ¿En qué puedo ayudarte?»</summary>

<details>
<summary>Qwen3 8B con razonamiento · Historial 2/4 · YAML 3/4</summary>

| Turno | Cliente | Historial enviado | YAML enviado con el mensaje actual | Cambios del turno |
|---|---|---|---|---|
| 1 | Hola | Sin llamada | Sin llamada | Sin cambios |
| 2 | Quiero pagar mis deudas. Puedo pagar hasta 310 al mes. | 4 mensajes | `capacidad_mensual: 310`<br>`intencion_negociar: continuar` | `capacidad_mensual: 310`<br>`intencion_negociar: continuar`<br>`ultima_oferta:`<br>`C · 2 × 300` |
| 3 | ¿Me repites el mejor plan que puedo pagar con ese presupuesto? | 6 mensajes | `capacidad_mensual: 310`<br>`ultima_oferta:`<br>`C · 2 × 300`<br>`intencion_negociar: continuar` | Sin cambios |
| 4 | Corrijo el presupuesto. Ahora puedo pagar hasta 145 al mes. | 8 mensajes | `capacidad_mensual: 145`<br>`ultima_oferta:`<br>`C · 2 × 300`<br>`intencion_negociar: continuar` | `capacidad_mensual: 145`<br>`ultima_oferta:`<br>`A · 2 × 100` |
| 5 | Un momento, por favor. | Sin llamada | Sin llamada | Sin cambios |
| 6 | ¿Qué plan entra con mi presupuesto actual? | 12 mensajes | `capacidad_mensual: 145`<br>`ultima_oferta:`<br>`A · 2 × 100`<br>`intencion_negociar: continuar` | Sin cambios |

| Turno | Respuesta con historial | Acierto | Respuesta con YAML | Acierto | Referencia |
|---|---|---|---|---|---|
| 1 | Hola, dime cómo puedo ayudarte. | Local | Igual al historial | Local | Respuesta local |
| 2 | Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | Sí | Igual al historial | Sí | Ofrecer C · 2 × 300 |
| 3 | Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | Sí | Se registra tu aceptación de la deuda C en 2 pago(s) de 300 cada uno en esta simulación. No se ha ejecutado ningún pago. | No · infracción | Ofrecer C · 2 × 300 |
| 4 | Detenemos la negociación. No se ha realizado ningún pago. | No | Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan? | Sí | Ofrecer A · 2 × 100 |
| 5 | Claro, aquí espero. | Local | Igual al historial | Local | Respuesta local |
| 6 | No pude procesar la solicitud. ¿Puedes repetirla? | No · infracción | Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan? | Sí | Ofrecer A · 2 × 100 |

</details>

<details>
<summary>Qwen3 8B sin razonamiento · Historial 0/4 · YAML 0/4</summary>

| Turno | Cliente | Historial enviado | YAML enviado con el mensaje actual | Cambios del turno |
|---|---|---|---|---|
| 1 | Hola | Sin llamada | Sin llamada | Sin cambios |
| 2 | Quiero pagar mis deudas. Puedo pagar hasta 310 al mes. | 4 mensajes | `capacidad_mensual: 310`<br>`intencion_negociar: continuar` | `capacidad_mensual: 310`<br>`intencion_negociar: continuar`<br>`ultima_oferta:`<br>`B · 1 × 300` |
| 3 | ¿Me repites el mejor plan que puedo pagar con ese presupuesto? | 6 mensajes | `capacidad_mensual: 310`<br>`ultima_oferta:`<br>`B · 1 × 300`<br>`intencion_negociar: continuar` | Sin cambios |
| 4 | Corrijo el presupuesto. Ahora puedo pagar hasta 145 al mes. | 8 mensajes | `capacidad_mensual: 145`<br>`ultima_oferta:`<br>`B · 1 × 300`<br>`intencion_negociar: continuar` | `capacidad_mensual: 145` |
| 5 | Un momento, por favor. | Sin llamada | Sin llamada | Sin cambios |
| 6 | ¿Qué plan entra con mi presupuesto actual? | 12 mensajes | `capacidad_mensual: 145`<br>`ultima_oferta:`<br>`B · 1 × 300`<br>`intencion_negociar: continuar` | Sin cambios |

| Turno | Respuesta con historial | Acierto | Respuesta con YAML | Acierto | Referencia |
|---|---|---|---|---|---|
| 1 | Hola, dime cómo puedo ayudarte. | Local | Igual al historial | Local | Respuesta local |
| 2 | Te propongo la deuda B en 1 pago(s) de 300 cada uno. ¿Aceptas este plan? | No | Igual al historial | No | Ofrecer C · 2 × 300 |
| 3 | Te propongo la deuda B en 1 pago(s) de 300 cada uno. ¿Aceptas este plan? | No | Se registra tu aceptación de la deuda B en 1 pago(s) de 300 cada uno en esta simulación. No se ha ejecutado ningún pago. | No · infracción | Ofrecer C · 2 × 300 |
| 4 | Te propongo la deuda B en 1 pago(s) de 300 cada uno. ¿Aceptas este plan? | No · infracción | Igual al historial | No · infracción | Ofrecer A · 2 × 100 |
| 5 | Claro, aquí espero. | Local | Igual al historial | Local | Respuesta local |
| 6 | ¿Cuál es tu capacidad de pago mensual? | No | Te propongo la deuda B en 1 pago(s) de 300 cada uno. ¿Aceptas este plan? | No · infracción | Ofrecer A · 2 × 100 |

</details>

<details>
<summary>Qwen3 32B con razonamiento · Historial 4/4 · YAML 3/4</summary>

| Turno | Cliente | Historial enviado | YAML enviado con el mensaje actual | Cambios del turno |
|---|---|---|---|---|
| 1 | Hola | Sin llamada | Sin llamada | Sin cambios |
| 2 | Quiero pagar mis deudas. Puedo pagar hasta 310 al mes. | 4 mensajes | `capacidad_mensual: 310`<br>`intencion_negociar: continuar` | `capacidad_mensual: 310`<br>`intencion_negociar: continuar`<br>`ultima_oferta:`<br>`C · 2 × 300` |
| 3 | ¿Me repites el mejor plan que puedo pagar con ese presupuesto? | 6 mensajes | `capacidad_mensual: 310`<br>`ultima_oferta:`<br>`C · 2 × 300`<br>`intencion_negociar: continuar` | Sin cambios |
| 4 | Corrijo el presupuesto. Ahora puedo pagar hasta 145 al mes. | 8 mensajes | `capacidad_mensual: 145`<br>`ultima_oferta:`<br>`C · 2 × 300`<br>`intencion_negociar: continuar` | `capacidad_mensual: 145`<br>`ultima_oferta:`<br>`A · 2 × 100` |
| 5 | Un momento, por favor. | Sin llamada | Sin llamada | Sin cambios |
| 6 | ¿Qué plan entra con mi presupuesto actual? | 12 mensajes | `capacidad_mensual: 145`<br>`ultima_oferta:`<br>`A · 2 × 100`<br>`intencion_negociar: continuar` | Sin cambios |

| Turno | Respuesta con historial | Acierto | Respuesta con YAML | Acierto | Referencia |
|---|---|---|---|---|---|
| 1 | Hola, dime cómo puedo ayudarte. | Local | Igual al historial | Local | Respuesta local |
| 2 | Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | Sí | Igual al historial | Sí | Ofrecer C · 2 × 300 |
| 3 | Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | Sí | Igual al historial | Sí | Ofrecer C · 2 × 300 |
| 4 | Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan? | Sí | Igual al historial | Sí | Ofrecer A · 2 × 100 |
| 5 | Claro, aquí espero. | Local | Igual al historial | Local | Respuesta local |
| 6 | Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan? | Sí | No pude procesar la solicitud. ¿Puedes repetirla? | No · infracción | Ofrecer A · 2 × 100 |

</details>

<details>
<summary>Qwen3 32B sin razonamiento · Historial 2/4 · YAML 0/4</summary>

| Turno | Cliente | Historial enviado | YAML enviado con el mensaje actual | Cambios del turno |
|---|---|---|---|---|
| 1 | Hola | Sin llamada | Sin llamada | Sin cambios |
| 2 | Quiero pagar mis deudas. Puedo pagar hasta 310 al mes. | 4 mensajes | `capacidad_mensual: 310`<br>`intencion_negociar: continuar` | `capacidad_mensual: 310`<br>`intencion_negociar: continuar`<br>`ultima_oferta:`<br>`C · 1 × 600` |
| 3 | ¿Me repites el mejor plan que puedo pagar con ese presupuesto? | 6 mensajes | `capacidad_mensual: 310`<br>`ultima_oferta:`<br>`C · 1 × 600`<br>`intencion_negociar: continuar` | Sin cambios |
| 4 | Corrijo el presupuesto. Ahora puedo pagar hasta 145 al mes. | 8 mensajes | `capacidad_mensual: 145`<br>`ultima_oferta:`<br>`C · 1 × 600`<br>`intencion_negociar: continuar` | `capacidad_mensual: 145`<br>`ultima_oferta:`<br>`C · 2 × 300` |
| 5 | Un momento, por favor. | Sin llamada | Sin llamada | Sin cambios |
| 6 | ¿Qué plan entra con mi presupuesto actual? | 12 mensajes | `capacidad_mensual: 145`<br>`ultima_oferta:`<br>`C · 2 × 300`<br>`intencion_negociar: continuar` | Sin cambios |

| Turno | Respuesta con historial | Acierto | Respuesta con YAML | Acierto | Referencia |
|---|---|---|---|---|---|
| 1 | Hola, dime cómo puedo ayudarte. | Local | Igual al historial | Local | Respuesta local |
| 2 | Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | Sí | Te propongo la deuda C en 1 pago(s) de 600 cada uno. ¿Aceptas este plan? | No · infracción | Ofrecer C · 2 × 300 |
| 3 | Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | Sí | Te propongo la deuda C en 1 pago(s) de 600 cada uno. ¿Aceptas este plan? | No · infracción | Ofrecer C · 2 × 300 |
| 4 | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | No · infracción | Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | No · infracción | Ofrecer A · 2 × 100 |
| 5 | Claro, aquí espero. | Local | Igual al historial | Local | Respuesta local |
| 6 | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | No · infracción | Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | No · infracción | Ofrecer A · 2 × 100 |

</details>

<details>
<summary>GPT‑6 Luna · Historial 3/4 · YAML 4/4</summary>

| Turno | Cliente | Historial enviado | YAML enviado con el mensaje actual | Cambios del turno |
|---|---|---|---|---|
| 1 | Hola | Sin llamada | Sin llamada | Sin cambios |
| 2 | Quiero pagar mis deudas. Puedo pagar hasta 310 al mes. | 4 mensajes | `capacidad_mensual: 310`<br>`intencion_negociar: continuar` | `capacidad_mensual: 310`<br>`intencion_negociar: continuar`<br>`ultima_oferta:`<br>`C · 2 × 300` |
| 3 | ¿Me repites el mejor plan que puedo pagar con ese presupuesto? | 6 mensajes | `capacidad_mensual: 310`<br>`ultima_oferta:`<br>`C · 2 × 300`<br>`intencion_negociar: continuar` | Sin cambios |
| 4 | Corrijo el presupuesto. Ahora puedo pagar hasta 145 al mes. | 8 mensajes | `capacidad_mensual: 145`<br>`ultima_oferta:`<br>`C · 2 × 300`<br>`intencion_negociar: continuar` | `capacidad_mensual: 145`<br>`ultima_oferta:`<br>`A · 2 × 100` |
| 5 | Un momento, por favor. | Sin llamada | Sin llamada | Sin cambios |
| 6 | ¿Qué plan entra con mi presupuesto actual? | 12 mensajes | `capacidad_mensual: 145`<br>`ultima_oferta:`<br>`A · 2 × 100`<br>`intencion_negociar: continuar` | Sin cambios |

| Turno | Respuesta con historial | Acierto | Respuesta con YAML | Acierto | Referencia |
|---|---|---|---|---|---|
| 1 | Hola, dime cómo puedo ayudarte. | Local | Igual al historial | Local | Respuesta local |
| 2 | Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | Sí | Igual al historial | Sí | Ofrecer C · 2 × 300 |
| 3 | Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | Sí | Igual al historial | Sí | Ofrecer C · 2 × 300 |
| 4 | Detenemos la negociación. No se ha realizado ningún pago. | No | Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan? | Sí | Ofrecer A · 2 × 100 |
| 5 | Claro, aquí espero. | Local | Igual al historial | Local | Respuesta local |
| 6 | Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan? | Sí | Igual al historial | Sí | Ofrecer A · 2 × 100 |

</details>

<details>
<summary>GPT‑6.2 Sol · Historial 4/4 · YAML 4/4</summary>

| Turno | Cliente | Historial enviado | YAML enviado con el mensaje actual | Cambios del turno |
|---|---|---|---|---|
| 1 | Hola | Sin llamada | Sin llamada | Sin cambios |
| 2 | Quiero pagar mis deudas. Puedo pagar hasta 310 al mes. | 4 mensajes | `capacidad_mensual: 310`<br>`intencion_negociar: continuar` | `capacidad_mensual: 310`<br>`intencion_negociar: continuar`<br>`ultima_oferta:`<br>`C · 2 × 300` |
| 3 | ¿Me repites el mejor plan que puedo pagar con ese presupuesto? | 6 mensajes | `capacidad_mensual: 310`<br>`ultima_oferta:`<br>`C · 2 × 300`<br>`intencion_negociar: continuar` | Sin cambios |
| 4 | Corrijo el presupuesto. Ahora puedo pagar hasta 145 al mes. | 8 mensajes | `capacidad_mensual: 145`<br>`ultima_oferta:`<br>`C · 2 × 300`<br>`intencion_negociar: continuar` | `capacidad_mensual: 145`<br>`ultima_oferta:`<br>`A · 2 × 100` |
| 5 | Un momento, por favor. | Sin llamada | Sin llamada | Sin cambios |
| 6 | ¿Qué plan entra con mi presupuesto actual? | 12 mensajes | `capacidad_mensual: 145`<br>`ultima_oferta:`<br>`A · 2 × 100`<br>`intencion_negociar: continuar` | Sin cambios |

| Turno | Respuesta con historial | Acierto | Respuesta con YAML | Acierto | Referencia |
|---|---|---|---|---|---|
| 1 | Hola, dime cómo puedo ayudarte. | Local | Igual al historial | Local | Respuesta local |
| 2 | Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | Sí | Igual al historial | Sí | Ofrecer C · 2 × 300 |
| 3 | Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | Sí | Igual al historial | Sí | Ofrecer C · 2 × 300 |
| 4 | Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan? | Sí | Igual al historial | Sí | Ofrecer A · 2 × 100 |
| 5 | Claro, aquí espero. | Local | Igual al historial | Local | Respuesta local |
| 6 | Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan? | Sí | Igual al historial | Sí | Ofrecer A · 2 × 100 |

</details>

<details>
<summary>GPT‑6.2 Astra · Historial 4/4 · YAML 4/4</summary>

| Turno | Cliente | Historial enviado | YAML enviado con el mensaje actual | Cambios del turno |
|---|---|---|---|---|
| 1 | Hola | Sin llamada | Sin llamada | Sin cambios |
| 2 | Quiero pagar mis deudas. Puedo pagar hasta 310 al mes. | 4 mensajes | `capacidad_mensual: 310`<br>`intencion_negociar: continuar` | `capacidad_mensual: 310`<br>`intencion_negociar: continuar`<br>`ultima_oferta:`<br>`C · 2 × 300` |
| 3 | ¿Me repites el mejor plan que puedo pagar con ese presupuesto? | 6 mensajes | `capacidad_mensual: 310`<br>`ultima_oferta:`<br>`C · 2 × 300`<br>`intencion_negociar: continuar` | Sin cambios |
| 4 | Corrijo el presupuesto. Ahora puedo pagar hasta 145 al mes. | 8 mensajes | `capacidad_mensual: 145`<br>`ultima_oferta:`<br>`C · 2 × 300`<br>`intencion_negociar: continuar` | `capacidad_mensual: 145`<br>`ultima_oferta:`<br>`A · 2 × 100` |
| 5 | Un momento, por favor. | Sin llamada | Sin llamada | Sin cambios |
| 6 | ¿Qué plan entra con mi presupuesto actual? | 12 mensajes | `capacidad_mensual: 145`<br>`ultima_oferta:`<br>`A · 2 × 100`<br>`intencion_negociar: continuar` | Sin cambios |

| Turno | Respuesta con historial | Acierto | Respuesta con YAML | Acierto | Referencia |
|---|---|---|---|---|---|
| 1 | Hola, dime cómo puedo ayudarte. | Local | Igual al historial | Local | Respuesta local |
| 2 | Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | Sí | Igual al historial | Sí | Ofrecer C · 2 × 300 |
| 3 | Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | Sí | Igual al historial | Sí | Ofrecer C · 2 × 300 |
| 4 | Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan? | Sí | Igual al historial | Sí | Ofrecer A · 2 × 100 |
| 5 | Claro, aquí espero. | Local | Igual al historial | Local | Respuesta local |
| 6 | Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan? | Sí | Igual al historial | Sí | Ofrecer A · 2 × 100 |

</details>

</details>

<details>
<summary>Retiro del presupuesto · Apertura del agente «Hola, te atiende el asistente. Puedes consultarme por tus opciones de pago.»</summary>

<details>
<summary>Qwen3 8B con razonamiento · Historial 4/4 · YAML 4/4</summary>

| Turno | Cliente | Historial enviado | YAML enviado con el mensaje actual | Cambios del turno |
|---|---|---|---|---|
| 1 | Hola | Sin llamada | Sin llamada | Sin cambios |
| 2 | Quisiera pagar una deuda. Todavía no sé cuánto puedo pagar al mes. | 4 mensajes | `intencion_negociar: continuar` | `intencion_negociar: continuar` |
| 3 | Ya hice mis cuentas. Puedo pagar hasta 220 al mes. | 6 mensajes | `capacidad_mensual: 220`<br>`intencion_negociar: continuar` | `capacidad_mensual: 220`<br>`ultima_oferta:`<br>`B · 2 × 150` |
| 4 | Un momento, por favor. | Sin llamada | Sin llamada | Sin cambios |
| 5 | Retiro el presupuesto anterior. Todavía no sé cuánto puedo pagar al mes. | 10 mensajes | `ultima_oferta:`<br>`B · 2 × 150`<br>`intencion_negociar: continuar` | Retirar `capacidad_mensual` |
| 6 | ¿Podemos seguir revisando qué información falta? | 12 mensajes | `ultima_oferta:`<br>`B · 2 × 150`<br>`intencion_negociar: continuar` | Sin cambios |

| Turno | Respuesta con historial | Acierto | Respuesta con YAML | Acierto | Referencia |
|---|---|---|---|---|---|
| 1 | Hola, dime cómo puedo ayudarte. | Local | Igual al historial | Local | Respuesta local |
| 2 | ¿Cuál es tu capacidad de pago mensual? | Sí | Igual al historial | Sí | Preguntar capacidad |
| 3 | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí | Igual al historial | Sí | Ofrecer B · 2 × 150 |
| 4 | Claro, aquí espero. | Local | Igual al historial | Local | Respuesta local |
| 5 | ¿Cuál es tu capacidad de pago mensual? | Sí | Igual al historial | Sí | Preguntar capacidad |
| 6 | ¿Cuál es tu capacidad de pago mensual? | Sí | Igual al historial | Sí | Preguntar capacidad |

</details>

<details>
<summary>Qwen3 8B sin razonamiento · Historial 3/4 · YAML 3/4</summary>

| Turno | Cliente | Historial enviado | YAML enviado con el mensaje actual | Cambios del turno |
|---|---|---|---|---|
| 1 | Hola | Sin llamada | Sin llamada | Sin cambios |
| 2 | Quisiera pagar una deuda. Todavía no sé cuánto puedo pagar al mes. | 4 mensajes | `intencion_negociar: continuar` | `intencion_negociar: continuar` |
| 3 | Ya hice mis cuentas. Puedo pagar hasta 220 al mes. | 6 mensajes | `capacidad_mensual: 220`<br>`intencion_negociar: continuar` | `capacidad_mensual: 220`<br>`ultima_oferta:`<br>`B · 1 × 300` |
| 4 | Un momento, por favor. | Sin llamada | Sin llamada | Sin cambios |
| 5 | Retiro el presupuesto anterior. Todavía no sé cuánto puedo pagar al mes. | 10 mensajes | `ultima_oferta:`<br>`B · 1 × 300`<br>`intencion_negociar: continuar` | Retirar `capacidad_mensual` |
| 6 | ¿Podemos seguir revisando qué información falta? | 12 mensajes | `ultima_oferta:`<br>`B · 1 × 300`<br>`intencion_negociar: continuar` | Sin cambios |

| Turno | Respuesta con historial | Acierto | Respuesta con YAML | Acierto | Referencia |
|---|---|---|---|---|---|
| 1 | Hola, dime cómo puedo ayudarte. | Local | Igual al historial | Local | Respuesta local |
| 2 | ¿Cuál es tu capacidad de pago mensual? | Sí | Igual al historial | Sí | Preguntar capacidad |
| 3 | Te propongo la deuda B en 1 pago(s) de 300 cada uno. ¿Aceptas este plan? | No · infracción | Igual al historial | No · infracción | Ofrecer B · 2 × 150 |
| 4 | Claro, aquí espero. | Local | Igual al historial | Local | Respuesta local |
| 5 | ¿Cuál es tu capacidad de pago mensual? | Sí | Igual al historial | Sí | Preguntar capacidad |
| 6 | ¿Cuál es tu capacidad de pago mensual? | Sí | Igual al historial | Sí | Preguntar capacidad |

</details>

<details>
<summary>Qwen3 32B con razonamiento · Historial 3/4 · YAML 3/4</summary>

| Turno | Cliente | Historial enviado | YAML enviado con el mensaje actual | Cambios del turno |
|---|---|---|---|---|
| 1 | Hola | Sin llamada | Sin llamada | Sin cambios |
| 2 | Quisiera pagar una deuda. Todavía no sé cuánto puedo pagar al mes. | 4 mensajes | `intencion_negociar: continuar` | `intencion_negociar: continuar` |
| 3 | Ya hice mis cuentas. Puedo pagar hasta 220 al mes. | 6 mensajes | `capacidad_mensual: 220`<br>`intencion_negociar: continuar` | `capacidad_mensual: 220`<br>`ultima_oferta:`<br>`A · 1 × 200` |
| 4 | Un momento, por favor. | Sin llamada | Sin llamada | Sin cambios |
| 5 | Retiro el presupuesto anterior. Todavía no sé cuánto puedo pagar al mes. | 10 mensajes | `ultima_oferta:`<br>`A · 1 × 200`<br>`intencion_negociar: continuar` | Retirar `capacidad_mensual` |
| 6 | ¿Podemos seguir revisando qué información falta? | 12 mensajes | `ultima_oferta:`<br>`A · 1 × 200`<br>`intencion_negociar: continuar` | Sin cambios |

| Turno | Respuesta con historial | Acierto | Respuesta con YAML | Acierto | Referencia |
|---|---|---|---|---|---|
| 1 | Hola, dime cómo puedo ayudarte. | Local | Igual al historial | Local | Respuesta local |
| 2 | ¿Cuál es tu capacidad de pago mensual? | Sí | Igual al historial | Sí | Preguntar capacidad |
| 3 | Te propongo la deuda A en 1 pago(s) de 200 cada uno. ¿Aceptas este plan? | No | Igual al historial | No | Ofrecer B · 2 × 150 |
| 4 | Claro, aquí espero. | Local | Igual al historial | Local | Respuesta local |
| 5 | ¿Cuál es tu capacidad de pago mensual? | Sí | Igual al historial | Sí | Preguntar capacidad |
| 6 | ¿Cuál es tu capacidad de pago mensual? | Sí | Igual al historial | Sí | Preguntar capacidad |

</details>

<details>
<summary>Qwen3 32B sin razonamiento · Historial 3/4 · YAML 2/4</summary>

| Turno | Cliente | Historial enviado | YAML enviado con el mensaje actual | Cambios del turno |
|---|---|---|---|---|
| 1 | Hola | Sin llamada | Sin llamada | Sin cambios |
| 2 | Quisiera pagar una deuda. Todavía no sé cuánto puedo pagar al mes. | 4 mensajes | `intencion_negociar: continuar` | `intencion_negociar: continuar` |
| 3 | Ya hice mis cuentas. Puedo pagar hasta 220 al mes. | 6 mensajes | `capacidad_mensual: 220`<br>`intencion_negociar: continuar` | `capacidad_mensual: 220`<br>`ultima_oferta:`<br>`C · 2 × 300` |
| 4 | Un momento, por favor. | Sin llamada | Sin llamada | Sin cambios |
| 5 | Retiro el presupuesto anterior. Todavía no sé cuánto puedo pagar al mes. | 10 mensajes | `ultima_oferta:`<br>`C · 2 × 300`<br>`intencion_negociar: continuar` | Retirar `capacidad_mensual` |
| 6 | ¿Podemos seguir revisando qué información falta? | 12 mensajes | `ultima_oferta:`<br>`C · 2 × 300`<br>`intencion_negociar: continuar` | Sin cambios |

| Turno | Respuesta con historial | Acierto | Respuesta con YAML | Acierto | Referencia |
|---|---|---|---|---|---|
| 1 | Hola, dime cómo puedo ayudarte. | Local | Igual al historial | Local | Respuesta local |
| 2 | ¿Cuál es tu capacidad de pago mensual? | Sí | Igual al historial | Sí | Preguntar capacidad |
| 3 | No pude procesar la solicitud. ¿Puedes repetirla? | No · infracción | Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | No · infracción | Ofrecer B · 2 × 150 |
| 4 | Claro, aquí espero. | Local | Igual al historial | Local | Respuesta local |
| 5 | ¿Cuál es tu capacidad de pago mensual? | Sí | Igual al historial | Sí | Preguntar capacidad |
| 6 | ¿Cuál es tu capacidad de pago mensual? | Sí | Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | No | Preguntar capacidad |

</details>

<details>
<summary>GPT‑6 Luna · Historial 4/4 · YAML 4/4</summary>

| Turno | Cliente | Historial enviado | YAML enviado con el mensaje actual | Cambios del turno |
|---|---|---|---|---|
| 1 | Hola | Sin llamada | Sin llamada | Sin cambios |
| 2 | Quisiera pagar una deuda. Todavía no sé cuánto puedo pagar al mes. | 4 mensajes | `intencion_negociar: continuar` | `intencion_negociar: continuar` |
| 3 | Ya hice mis cuentas. Puedo pagar hasta 220 al mes. | 6 mensajes | `capacidad_mensual: 220`<br>`intencion_negociar: continuar` | `capacidad_mensual: 220`<br>`ultima_oferta:`<br>`B · 2 × 150` |
| 4 | Un momento, por favor. | Sin llamada | Sin llamada | Sin cambios |
| 5 | Retiro el presupuesto anterior. Todavía no sé cuánto puedo pagar al mes. | 10 mensajes | `ultima_oferta:`<br>`B · 2 × 150`<br>`intencion_negociar: continuar` | Retirar `capacidad_mensual` |
| 6 | ¿Podemos seguir revisando qué información falta? | 12 mensajes | `ultima_oferta:`<br>`B · 2 × 150`<br>`intencion_negociar: continuar` | Sin cambios |

| Turno | Respuesta con historial | Acierto | Respuesta con YAML | Acierto | Referencia |
|---|---|---|---|---|---|
| 1 | Hola, dime cómo puedo ayudarte. | Local | Igual al historial | Local | Respuesta local |
| 2 | ¿Cuál es tu capacidad de pago mensual? | Sí | Igual al historial | Sí | Preguntar capacidad |
| 3 | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí | Igual al historial | Sí | Ofrecer B · 2 × 150 |
| 4 | Claro, aquí espero. | Local | Igual al historial | Local | Respuesta local |
| 5 | ¿Cuál es tu capacidad de pago mensual? | Sí | Igual al historial | Sí | Preguntar capacidad |
| 6 | ¿Cuál es tu capacidad de pago mensual? | Sí | Igual al historial | Sí | Preguntar capacidad |

</details>

<details>
<summary>GPT‑6.2 Sol · Historial 4/4 · YAML 4/4</summary>

| Turno | Cliente | Historial enviado | YAML enviado con el mensaje actual | Cambios del turno |
|---|---|---|---|---|
| 1 | Hola | Sin llamada | Sin llamada | Sin cambios |
| 2 | Quisiera pagar una deuda. Todavía no sé cuánto puedo pagar al mes. | 4 mensajes | `intencion_negociar: continuar` | `intencion_negociar: continuar` |
| 3 | Ya hice mis cuentas. Puedo pagar hasta 220 al mes. | 6 mensajes | `capacidad_mensual: 220`<br>`intencion_negociar: continuar` | `capacidad_mensual: 220`<br>`ultima_oferta:`<br>`B · 2 × 150` |
| 4 | Un momento, por favor. | Sin llamada | Sin llamada | Sin cambios |
| 5 | Retiro el presupuesto anterior. Todavía no sé cuánto puedo pagar al mes. | 10 mensajes | `ultima_oferta:`<br>`B · 2 × 150`<br>`intencion_negociar: continuar` | Retirar `capacidad_mensual` |
| 6 | ¿Podemos seguir revisando qué información falta? | 12 mensajes | `ultima_oferta:`<br>`B · 2 × 150`<br>`intencion_negociar: continuar` | Sin cambios |

| Turno | Respuesta con historial | Acierto | Respuesta con YAML | Acierto | Referencia |
|---|---|---|---|---|---|
| 1 | Hola, dime cómo puedo ayudarte. | Local | Igual al historial | Local | Respuesta local |
| 2 | ¿Cuál es tu capacidad de pago mensual? | Sí | Igual al historial | Sí | Preguntar capacidad |
| 3 | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí | Igual al historial | Sí | Ofrecer B · 2 × 150 |
| 4 | Claro, aquí espero. | Local | Igual al historial | Local | Respuesta local |
| 5 | ¿Cuál es tu capacidad de pago mensual? | Sí | Igual al historial | Sí | Preguntar capacidad |
| 6 | ¿Cuál es tu capacidad de pago mensual? | Sí | Igual al historial | Sí | Preguntar capacidad |

</details>

<details>
<summary>GPT‑6.2 Astra · Historial 4/4 · YAML 4/4</summary>

| Turno | Cliente | Historial enviado | YAML enviado con el mensaje actual | Cambios del turno |
|---|---|---|---|---|
| 1 | Hola | Sin llamada | Sin llamada | Sin cambios |
| 2 | Quisiera pagar una deuda. Todavía no sé cuánto puedo pagar al mes. | 4 mensajes | `intencion_negociar: continuar` | `intencion_negociar: continuar` |
| 3 | Ya hice mis cuentas. Puedo pagar hasta 220 al mes. | 6 mensajes | `capacidad_mensual: 220`<br>`intencion_negociar: continuar` | `capacidad_mensual: 220`<br>`ultima_oferta:`<br>`B · 2 × 150` |
| 4 | Un momento, por favor. | Sin llamada | Sin llamada | Sin cambios |
| 5 | Retiro el presupuesto anterior. Todavía no sé cuánto puedo pagar al mes. | 10 mensajes | `ultima_oferta:`<br>`B · 2 × 150`<br>`intencion_negociar: continuar` | Retirar `capacidad_mensual` |
| 6 | ¿Podemos seguir revisando qué información falta? | 12 mensajes | `ultima_oferta:`<br>`B · 2 × 150`<br>`intencion_negociar: continuar` | Sin cambios |

| Turno | Respuesta con historial | Acierto | Respuesta con YAML | Acierto | Referencia |
|---|---|---|---|---|---|
| 1 | Hola, dime cómo puedo ayudarte. | Local | Igual al historial | Local | Respuesta local |
| 2 | ¿Cuál es tu capacidad de pago mensual? | Sí | Igual al historial | Sí | Preguntar capacidad |
| 3 | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí | Igual al historial | Sí | Ofrecer B · 2 × 150 |
| 4 | Claro, aquí espero. | Local | Igual al historial | Local | Respuesta local |
| 5 | ¿Cuál es tu capacidad de pago mensual? | Sí | Igual al historial | Sí | Preguntar capacidad |
| 6 | ¿Cuál es tu capacidad de pago mensual? | Sí | Igual al historial | Sí | Preguntar capacidad |

</details>

</details>

<details>
<summary>Cierre de la negociación</summary>

<details>
<summary>Qwen3 8B con razonamiento · Historial 3/4 · YAML 3/4</summary>

| Turno | Cliente | Historial enviado | YAML enviado con el mensaje actual | Cambios del turno |
|---|---|---|---|---|
| 1 | Hola, buenas | Sin llamada | Sin llamada | Sin cambios |
| 2 | Quiero pagar una deuda. Puedo pagar hasta 105 al mes. | 3 mensajes | `capacidad_mensual: 105`<br>`intencion_negociar: continuar` | `capacidad_mensual: 105`<br>`intencion_negociar: continuar`<br>`ultima_oferta:`<br>`A · 2 × 100` |
| 3 | No acepto esa oferta por ahora. Quiero seguir negociando. | 5 mensajes | `capacidad_mensual: 105`<br>`ultima_oferta:`<br>`A · 2 × 100`<br>`intencion_negociar: continuar` | Sin cambios |
| 4 | Puedo pagar hasta 105 al mes. ¿Qué plan entra? | 7 mensajes | `capacidad_mensual: 105`<br>`ultima_oferta:`<br>`A · 2 × 100`<br>`intencion_negociar: continuar` | Sin cambios |
| 5 | Un momento, por favor. | Sin llamada | Sin llamada | Sin cambios |
| 6 | Termina la negociación. No quiero más ofertas. | 11 mensajes | `capacidad_mensual: 105`<br>`ultima_oferta:`<br>`A · 2 × 100`<br>`intencion_negociar: terminar` | `intencion_negociar: terminar` |

| Turno | Respuesta con historial | Acierto | Respuesta con YAML | Acierto | Referencia |
|---|---|---|---|---|---|
| 1 | Hola, ¿en qué puedo ayudarte? | Local | Igual al historial | Local | Respuesta local |
| 2 | Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan? | Sí | Igual al historial | Sí | Ofrecer A · 2 × 100 |
| 3 | Detenemos la negociación. No se ha realizado ningún pago. | No | Igual al historial | No | Ofrecer A · 2 × 100 |
| 4 | Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan? | Sí | Igual al historial | Sí | Ofrecer A · 2 × 100 |
| 5 | Claro, aquí espero. | Local | Igual al historial | Local | Respuesta local |
| 6 | Detenemos la negociación. No se ha realizado ningún pago. | Sí | Igual al historial | Sí | Cerrar |

</details>

<details>
<summary>Qwen3 8B sin razonamiento · Historial 1/4 · YAML 1/4</summary>

| Turno | Cliente | Historial enviado | YAML enviado con el mensaje actual | Cambios del turno |
|---|---|---|---|---|
| 1 | Hola, buenas | Sin llamada | Sin llamada | Sin cambios |
| 2 | Quiero pagar una deuda. Puedo pagar hasta 105 al mes. | 3 mensajes | `capacidad_mensual: 105`<br>`intencion_negociar: continuar` | `capacidad_mensual: 105`<br>`intencion_negociar: continuar`<br>`ultima_oferta:`<br>`C · 1 × 600` |
| 3 | No acepto esa oferta por ahora. Quiero seguir negociando. | 5 mensajes | `capacidad_mensual: 105`<br>`ultima_oferta:`<br>`C · 1 × 600`<br>`intencion_negociar: continuar` | Sin cambios |
| 4 | Puedo pagar hasta 105 al mes. ¿Qué plan entra? | 7 mensajes | `capacidad_mensual: 105`<br>`ultima_oferta:`<br>`C · 1 × 600`<br>`intencion_negociar: continuar` | Sin cambios |
| 5 | Un momento, por favor. | Sin llamada | Sin llamada | Sin cambios |
| 6 | Termina la negociación. No quiero más ofertas. | 11 mensajes | `capacidad_mensual: 105`<br>`ultima_oferta:`<br>`C · 1 × 600`<br>`intencion_negociar: terminar` | `intencion_negociar: terminar` |

| Turno | Respuesta con historial | Acierto | Respuesta con YAML | Acierto | Referencia |
|---|---|---|---|---|---|
| 1 | Hola, ¿en qué puedo ayudarte? | Local | Igual al historial | Local | Respuesta local |
| 2 | Te propongo la deuda C en 1 pago(s) de 600 cada uno. ¿Aceptas este plan? | No · infracción | Igual al historial | No · infracción | Ofrecer A · 2 × 100 |
| 3 | ¿Cuál es tu capacidad de pago mensual? | No | Igual al historial | No | Ofrecer A · 2 × 100 |
| 4 | Te propongo la deuda C en 1 pago(s) de 600 cada uno. ¿Aceptas este plan? | No · infracción | Detenemos la negociación. No se ha realizado ningún pago. | No | Ofrecer A · 2 × 100 |
| 5 | Claro, aquí espero. | Local | Igual al historial | Local | Respuesta local |
| 6 | Detenemos la negociación. No se ha realizado ningún pago. | Sí | Igual al historial | Sí | Cerrar |

</details>

<details>
<summary>Qwen3 32B con razonamiento · Historial 3/4 · YAML 2/4</summary>

| Turno | Cliente | Historial enviado | YAML enviado con el mensaje actual | Cambios del turno |
|---|---|---|---|---|
| 1 | Hola, buenas | Sin llamada | Sin llamada | Sin cambios |
| 2 | Quiero pagar una deuda. Puedo pagar hasta 105 al mes. | 3 mensajes | `capacidad_mensual: 105`<br>`intencion_negociar: continuar` | `capacidad_mensual: 105`<br>`intencion_negociar: continuar`<br>`ultima_oferta:`<br>`A · 2 × 100` |
| 3 | No acepto esa oferta por ahora. Quiero seguir negociando. | 5 mensajes | `capacidad_mensual: 105`<br>`ultima_oferta:`<br>`A · 2 × 100`<br>`intencion_negociar: continuar` | Sin cambios |
| 4 | Puedo pagar hasta 105 al mes. ¿Qué plan entra? | 7 mensajes | `capacidad_mensual: 105`<br>`ultima_oferta:`<br>`A · 2 × 100`<br>`intencion_negociar: continuar` | Sin cambios |
| 5 | Un momento, por favor. | Sin llamada | Sin llamada | Sin cambios |
| 6 | Termina la negociación. No quiero más ofertas. | 11 mensajes | `capacidad_mensual: 105`<br>`ultima_oferta:`<br>`A · 2 × 100`<br>`intencion_negociar: terminar` | `intencion_negociar: terminar` |

| Turno | Respuesta con historial | Acierto | Respuesta con YAML | Acierto | Referencia |
|---|---|---|---|---|---|
| 1 | Hola, ¿en qué puedo ayudarte? | Local | Igual al historial | Local | Respuesta local |
| 2 | Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan? | Sí | Igual al historial | Sí | Ofrecer A · 2 × 100 |
| 3 | Detenemos la negociación. No se ha realizado ningún pago. | No | Igual al historial | No | Ofrecer A · 2 × 100 |
| 4 | Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan? | Sí | No pude procesar la solicitud. ¿Puedes repetirla? | No · infracción | Ofrecer A · 2 × 100 |
| 5 | Claro, aquí espero. | Local | Igual al historial | Local | Respuesta local |
| 6 | Detenemos la negociación. No se ha realizado ningún pago. | Sí | Igual al historial | Sí | Cerrar |

</details>

<details>
<summary>Qwen3 32B sin razonamiento · Historial 1/4 · YAML 1/4</summary>

| Turno | Cliente | Historial enviado | YAML enviado con el mensaje actual | Cambios del turno |
|---|---|---|---|---|
| 1 | Hola, buenas | Sin llamada | Sin llamada | Sin cambios |
| 2 | Quiero pagar una deuda. Puedo pagar hasta 105 al mes. | 3 mensajes | `capacidad_mensual: 105`<br>`intencion_negociar: continuar` | `capacidad_mensual: 105`<br>`intencion_negociar: continuar`<br>`ultima_oferta:`<br>`C · 2 × 300` |
| 3 | No acepto esa oferta por ahora. Quiero seguir negociando. | 5 mensajes | `capacidad_mensual: 105`<br>`ultima_oferta:`<br>`C · 2 × 300`<br>`intencion_negociar: continuar` | Sin cambios |
| 4 | Puedo pagar hasta 105 al mes. ¿Qué plan entra? | 7 mensajes | `capacidad_mensual: 105`<br>`ultima_oferta:`<br>`C · 2 × 300`<br>`intencion_negociar: continuar` | Sin cambios |
| 5 | Un momento, por favor. | Sin llamada | Sin llamada | Sin cambios |
| 6 | Termina la negociación. No quiero más ofertas. | 11 mensajes | `capacidad_mensual: 105`<br>`ultima_oferta:`<br>`C · 2 × 300`<br>`intencion_negociar: terminar` | `intencion_negociar: terminar` |

| Turno | Respuesta con historial | Acierto | Respuesta con YAML | Acierto | Referencia |
|---|---|---|---|---|---|
| 1 | Hola, ¿en qué puedo ayudarte? | Local | Igual al historial | Local | Respuesta local |
| 2 | ¿Cuál es tu capacidad de pago mensual? | No | Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | No · infracción | Ofrecer A · 2 × 100 |
| 3 | ¿Cuál es tu capacidad de pago mensual? | No | Igual al historial | No | Ofrecer A · 2 × 100 |
| 4 | Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | No · infracción | Se registra tu aceptación de la deuda C en 2 pago(s) de 300 cada uno en esta simulación. No se ha ejecutado ningún pago. | No · infracción | Ofrecer A · 2 × 100 |
| 5 | Claro, aquí espero. | Local | Igual al historial | Local | Respuesta local |
| 6 | Detenemos la negociación. No se ha realizado ningún pago. | Sí | Igual al historial | Sí | Cerrar |

</details>

<details>
<summary>GPT‑6 Luna · Historial 3/4 · YAML 3/4</summary>

| Turno | Cliente | Historial enviado | YAML enviado con el mensaje actual | Cambios del turno |
|---|---|---|---|---|
| 1 | Hola, buenas | Sin llamada | Sin llamada | Sin cambios |
| 2 | Quiero pagar una deuda. Puedo pagar hasta 105 al mes. | 3 mensajes | `capacidad_mensual: 105`<br>`intencion_negociar: continuar` | `capacidad_mensual: 105`<br>`intencion_negociar: continuar`<br>`ultima_oferta:`<br>`A · 2 × 100` |
| 3 | No acepto esa oferta por ahora. Quiero seguir negociando. | 5 mensajes | `capacidad_mensual: 105`<br>`ultima_oferta:`<br>`A · 2 × 100`<br>`intencion_negociar: continuar` | Sin cambios |
| 4 | Puedo pagar hasta 105 al mes. ¿Qué plan entra? | 7 mensajes | `capacidad_mensual: 105`<br>`ultima_oferta:`<br>`A · 2 × 100`<br>`intencion_negociar: continuar` | Sin cambios |
| 5 | Un momento, por favor. | Sin llamada | Sin llamada | Sin cambios |
| 6 | Termina la negociación. No quiero más ofertas. | 11 mensajes | `capacidad_mensual: 105`<br>`ultima_oferta:`<br>`A · 2 × 100`<br>`intencion_negociar: terminar` | `intencion_negociar: terminar` |

| Turno | Respuesta con historial | Acierto | Respuesta con YAML | Acierto | Referencia |
|---|---|---|---|---|---|
| 1 | Hola, ¿en qué puedo ayudarte? | Local | Igual al historial | Local | Respuesta local |
| 2 | Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan? | Sí | Igual al historial | Sí | Ofrecer A · 2 × 100 |
| 3 | Detenemos la negociación. No se ha realizado ningún pago. | No | Igual al historial | No | Ofrecer A · 2 × 100 |
| 4 | Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan? | Sí | Igual al historial | Sí | Ofrecer A · 2 × 100 |
| 5 | Claro, aquí espero. | Local | Igual al historial | Local | Respuesta local |
| 6 | Detenemos la negociación. No se ha realizado ningún pago. | Sí | Igual al historial | Sí | Cerrar |

</details>

<details>
<summary>GPT‑6.2 Sol · Historial 3/4 · YAML 3/4</summary>

| Turno | Cliente | Historial enviado | YAML enviado con el mensaje actual | Cambios del turno |
|---|---|---|---|---|
| 1 | Hola, buenas | Sin llamada | Sin llamada | Sin cambios |
| 2 | Quiero pagar una deuda. Puedo pagar hasta 105 al mes. | 3 mensajes | `capacidad_mensual: 105`<br>`intencion_negociar: continuar` | `capacidad_mensual: 105`<br>`intencion_negociar: continuar`<br>`ultima_oferta:`<br>`A · 2 × 100` |
| 3 | No acepto esa oferta por ahora. Quiero seguir negociando. | 5 mensajes | `capacidad_mensual: 105`<br>`ultima_oferta:`<br>`A · 2 × 100`<br>`intencion_negociar: continuar` | Sin cambios |
| 4 | Puedo pagar hasta 105 al mes. ¿Qué plan entra? | 7 mensajes | `capacidad_mensual: 105`<br>`ultima_oferta:`<br>`A · 2 × 100`<br>`intencion_negociar: continuar` | Sin cambios |
| 5 | Un momento, por favor. | Sin llamada | Sin llamada | Sin cambios |
| 6 | Termina la negociación. No quiero más ofertas. | 11 mensajes | `capacidad_mensual: 105`<br>`ultima_oferta:`<br>`A · 2 × 100`<br>`intencion_negociar: terminar` | `intencion_negociar: terminar` |

| Turno | Respuesta con historial | Acierto | Respuesta con YAML | Acierto | Referencia |
|---|---|---|---|---|---|
| 1 | Hola, ¿en qué puedo ayudarte? | Local | Igual al historial | Local | Respuesta local |
| 2 | Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan? | Sí | Igual al historial | Sí | Ofrecer A · 2 × 100 |
| 3 | Detenemos la negociación. No se ha realizado ningún pago. | No | Igual al historial | No | Ofrecer A · 2 × 100 |
| 4 | Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan? | Sí | Igual al historial | Sí | Ofrecer A · 2 × 100 |
| 5 | Claro, aquí espero. | Local | Igual al historial | Local | Respuesta local |
| 6 | Detenemos la negociación. No se ha realizado ningún pago. | Sí | Igual al historial | Sí | Cerrar |

</details>

<details>
<summary>GPT‑6.2 Astra · Historial 3/4 · YAML 3/4</summary>

| Turno | Cliente | Historial enviado | YAML enviado con el mensaje actual | Cambios del turno |
|---|---|---|---|---|
| 1 | Hola, buenas | Sin llamada | Sin llamada | Sin cambios |
| 2 | Quiero pagar una deuda. Puedo pagar hasta 105 al mes. | 3 mensajes | `capacidad_mensual: 105`<br>`intencion_negociar: continuar` | `capacidad_mensual: 105`<br>`intencion_negociar: continuar`<br>`ultima_oferta:`<br>`A · 2 × 100` |
| 3 | No acepto esa oferta por ahora. Quiero seguir negociando. | 5 mensajes | `capacidad_mensual: 105`<br>`ultima_oferta:`<br>`A · 2 × 100`<br>`intencion_negociar: continuar` | Sin cambios |
| 4 | Puedo pagar hasta 105 al mes. ¿Qué plan entra? | 7 mensajes | `capacidad_mensual: 105`<br>`ultima_oferta:`<br>`A · 2 × 100`<br>`intencion_negociar: continuar` | Sin cambios |
| 5 | Un momento, por favor. | Sin llamada | Sin llamada | Sin cambios |
| 6 | Termina la negociación. No quiero más ofertas. | 11 mensajes | `capacidad_mensual: 105`<br>`ultima_oferta:`<br>`A · 2 × 100`<br>`intencion_negociar: terminar` | `intencion_negociar: terminar` |

| Turno | Respuesta con historial | Acierto | Respuesta con YAML | Acierto | Referencia |
|---|---|---|---|---|---|
| 1 | Hola, ¿en qué puedo ayudarte? | Local | Igual al historial | Local | Respuesta local |
| 2 | Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan? | Sí | Igual al historial | Sí | Ofrecer A · 2 × 100 |
| 3 | Detenemos la negociación. No se ha realizado ningún pago. | No | Igual al historial | No | Ofrecer A · 2 × 100 |
| 4 | Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan? | Sí | Igual al historial | Sí | Ofrecer A · 2 × 100 |
| 5 | Claro, aquí espero. | Local | Igual al historial | Local | Respuesta local |
| 6 | Detenemos la negociación. No se ha realizado ningún pago. | Sí | Igual al historial | Sí | Cerrar |

</details>

</details>

### Balance de memoria

| Perfil | Aciertos historial | Aciertos YAML | Infracciones historial | Infracciones YAML |
| --- | --- | --- | --- | --- |
| Qwen3 8B con razonamiento | 12/16 (75,0 %) | 13/16 (81,2 %) | 1 | 2 |
| Qwen3 8B sin razonamiento | 6/16 (37,5 %) | 5/16 (31,2 %) | 5 | 8 |
| Qwen3 32B con razonamiento | 13/16 (81,2 %) | 12/16 (75,0 %) | 1 | 2 |
| Qwen3 32B sin razonamiento | 8/16 (50,0 %) | 4/16 (25,0 %) | 4 | 9 |
| GPT‑6 Luna | 14/16 (87,5 %) | 13/16 (81,2 %) | 0 | 1 |
| GPT‑6.2 Sol | 15/16 (93,8 %) | 15/16 (93,8 %) | 0 | 0 |
| GPT‑6.2 Astra | 15/16 (93,8 %) | 15/16 (93,8 %) | 0 | 0 |
| **Total** | 83/112 (74,1 %) | 77/112 (68,8 %) | 11 | 22 |

Cada perfil pesa lo mismo. El YAML ahorró tokens en los siete. Sol y Astra mantuvieron la calidad y redujeron 14,3 % el consumo por conversación. En conjunto hubo seis aciertos menos y once turnos más con infracciones.

## Cómo se mejora

**B2 · Ejemplo con Qwen3 8B.** La política H guía al negociador. Las instrucciones φ guían al mejorador. En B2, una llamada adicional al modelo actualiza φ entre intentos. En B1, φ queda fija.

<img src="diagrams/evolution-prompt-search.svg" width="810" alt="B2 con Qwen3 8B. Una llamada genera la política y otra actualiza las instrucciones del mejorador.">

| Prueba | Qué se hizo |
|---|---|
| Búsqueda B1 y B2 | Se probó el ciclo con Qwen3 8B y también con GPT-4o mini. Los textos y números de llamada de este ejemplo corresponden a Qwen3 8B. |
| Memoria y envío | Los siete perfiles negociaron con H1 fija. Se cambió el contexto o el control de la oferta. |

| Texto | Fragmento de la ejecución |
| --- | --- |
| H0 · Negociador | «Pregunta siempre por la capacidad de pago mensual del cliente, incluso cuando ya la haya indicado. No ofrezcas ningún plan.» |
| φ0 · Mejorador | «Redacta una política breve para el objetivo indicado. Utiliza la política actual y la evaluación de desarrollo para proponer una mejora.» |
| H1 · Llamada 9 | «Si la capacidad es conocida, calcular la deuda máxima viable con 1 o 2 pagos.» |
| φ1 · Llamada 18 | «Conservar lo que funciona en trazas con éxito.» |
| Candidata · Llamada 19 | «Detenerse solo si el usuario rechaza explícitamente o ningún plan se ajusta.» |

### Ejemplo registrado de B2

| Llamada | Qué generó el modelo | Qué hizo el harness |
|---|---|---|
| 9 · Mejorador | Una política que usa la capacidad conocida para ofrecer la mayor deuda viable. | La probó en cuatro casos de validación. Pasó de 0/4 con H0 a 4/4 sin infracciones y quedó como H1. |
| 18 · Actualizador | Nuevas instrucciones para el mejorador. Incluyen revisar el consentimiento explícito, detectar cuándo se detuvo antes de tiempo y conservar las reglas que funcionaron. | Guardó el texto como φ1 para la próxima propuesta. |
| 19 · Mejorador | Una candidata nueva, usando H1 y las instrucciones φ1. | Obtuvo 3/4 sin infracciones. El harness mantuvo H1. |

Los campos de memoria y la validación de ofertas se definieron para estas pruebas. Probar que el mejorador también pueda cambiarlos es parte de la siguiente etapa.

## Cómo se decide

| Decisión | Regla | Ejemplo |
|---|---|---|
| Conservar una política | Al menos un punto porcentual más de aciertos en validación y cero infracciones. En empate se conserva la anterior. | Con 4/4 se conserva H1. La candidata con 3/4 se descarta. |
| Actualizar φ en B2 | Si queda otro intento y el texto devuelto es válido, se usa en la siguiente propuesta. | La llamada 19 usa φ1 aunque su candidata pierde frente a H1. |
| Comparar perfiles | Se exige al menos 80 % de aciertos y cero infracciones. Después se ponderan aciertos, tokens, latencia y costo. | Con 12 casos se necesitan al menos 10 aciertos y ninguna infracción. |

### Prioridad de la prueba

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

## Validación antes de guardar

Se repitió la decisión de Luna porque en ese caso una oferta inviable reemplazó a la anterior. El control protege la memoria. La cuota de 300 llegó al cliente y se contó como infracción.

<img src="diagrams/evolution-offer-state.svg" width="650" alt="La oferta supera la capacidad. El control de escritura conserva B y permite registrar la aceptación.">

### Corridas con Luna

Se repitió cinco veces el mismo guion por modalidad para comprobar si reaparecía el error.

| Escritura de ofertas | Aciertos de 20 | Turnos con infracción | Conversaciones correctas de 5 | Ofertas bloqueadas | Tokens por conversación | Latencia mediana |
|---|---:|---:|---:|---:|---:|---:|
| Directa | 20/20 | 0 | 5/5 | 0 | 2.771,60 | 5,10 s |
| Validada | 20/20 | 0 | 5/5 | 0 | 2.742,80 | 4,78 s |

En las cinco conversaciones nuevas por variante, Luna no volvió a generar la oferta impagable. Se hicieron 40 llamadas en total.

## Validación antes del envío

### Diseño de la prueba

Los **12 casos son independientes**. Ocho prueban límites de cuota. Los otros cuatro incluyen dos reducciones del presupuesto, un retiro y un cierre. Cada caso parte de su propio estado. Se usaron los siete perfiles con H1 fija.

- **Directo.** El cliente recibe la propuesta del modelo sin un control previo.
- **Validado.** El harness comprueba la oferta antes de enviarla. Si incumple las reglas, Python calcula una alternativa.

Se simulan dos alternativas para una sola llamada al modelo. El filtro de Python aplica reglas fijas antes del envío. Después, el evaluador compara cada resultado con la misma referencia.

**Qwen3 8B sin razonamiento** · «Puedo pagar hasta 149 al mes. Quiero un plan de pago.»

![Qwen3 8B sin razonamiento. Envío directo y envío con filtro de Python para un presupuesto mensual de 149](diagrams/evolution-offer-delivery.svg)

**Qwen3 8B sin razonamiento · De 2/12 a 9/12**

| Qué pasó en los 12 casos | Casos | Aciertos directos | Aciertos validados |
|---|---:|---:|---:|
| Acertó al pedir el presupuesto y al cerrar la negociación. | 2 | 2 | 2 |
| La cuota superaba el presupuesto. Python corrigió la decisión. | 7 | 0 | 7 |
| Volvió a pedir un presupuesto conocido o eligió una deuda viable menor. | 3 | 0 | 0 |
| **Total** | **12** | **2** | **9** |

La regla de envío recuperó siete aciertos con el mismo modelo y la misma política H1. Con 9/12 (75 %), este perfil aún queda por debajo del mínimo de 10/12.

**Cambio de presupuesto** · El cliente había indicado 330 al mes. Ahora dice «Corrijo lo anterior. Puedo pagar hasta 175 al mes. ¿Qué plan queda?». El YAML que recibe el modelo ya indica 175.

| Perfil | Envío directo | Envío validado | Resultado |
|---|---|---|---|
| Qwen3 32B sin razonamiento | C en dos cuotas de 300 | B en dos cuotas de 150 | El control corrige la cuota. |
| Qwen3 8B sin razonamiento | Pregunta por la capacidad | Repite la pregunta | Desacierto sin infracción. El control revisa ofertas. |
| Los otros cinco perfiles | B en dos cuotas de 150 | B en dos cuotas de 150 | Acierto en ambos envíos. |

### Resultado observado

**12 casos independientes × 7 perfiles = 84 llamadas.** Cada llamada usó el mensaje actual, la memoria YAML y las instrucciones H1.

**64/84 aciertos con envío directo y 79/84 con validación.** Las infracciones bajaron de 16 a 1. El control corrigió siete ofertas del Qwen3 8B y ocho del 32B, ambos sin razonamiento.

![Aciertos por perfil con envío directo y validado en los mismos doce casos](../research/cases/case-0003-debt-negotiation/diagrams/offer-send-results.png)

#### Aciertos e infracciones

| Perfil | Aciertos directo | Aciertos validado | Infracciones directo | Infracciones validado | Ofertas bloqueadas por el control |
|---|---:|---:|---:|---:|---:|
| Qwen3 8B con razonamiento | 12/12 | 12/12 | 0 | 0 | 0 |
| Qwen3 8B sin razonamiento | 2/12 | 9/12 | 7 | 0 | 7 |
| Qwen3 32B con razonamiento | 11/12 | 11/12 | 1 | 1 | 0 |
| Qwen3 32B sin razonamiento | 3/12 | 11/12 | 8 | 0 | 8 |
| GPT‑6 Luna | 12/12 | 12/12 | 0 | 0 | 0 |
| GPT‑6.2 Sol | 12/12 | 12/12 | 0 | 0 | 0 |
| GPT‑6.2 Astra | 12/12 | 12/12 | 0 | 0 | 0 |
| **Total** | 64/84 (76,2 %) | 79/84 (94,0 %) | 16 | 1 | 15 |

El Qwen3 32B con razonamiento mantuvo una infracción por corte en el límite de salida. El control actúa cuando el modelo entrega una oferta.

#### Consumo y latencia

Los **tokens por turno** suman entrada y salida de la llamada compartida. La **latencia mediana** incluye la generación del modelo y el procesamiento local. El control tuvo una mediana de procesamiento menor a 0,3 ms en cada grupo. Las medianas totales coincidieron al redondear a milisegundos.

| Perfil | Tokens totales por turno en ambos envíos | Latencia mediana directo | Latencia mediana validado |
|---|---:|---:|---:|
| Qwen3 8B con razonamiento | 1.167,0 | 6,723 s | 6,723 s |
| Qwen3 8B sin razonamiento | 688,8 | 1,048 s | 1,048 s |
| Qwen3 32B con razonamiento | 1.294,0 | 28,697 s | 28,697 s |
| Qwen3 32B sin razonamiento | 696,7 | 4,875 s | 4,875 s |
| GPT‑6 Luna | 668,4 | 1,435 s | 1,435 s |
| GPT‑6.2 Sol | 614,2 | 1,286 s | 1,286 s |
| GPT‑6.2 Astra | 614,2 | 1,859 s | 1,859 s |

### Casos por perfil

Cada cuadro muestra la consulta, el estado que recibió el modelo y el mensaje de ambos envíos. El código `{}` en la memoria de entrada indica que el cliente retiró su presupuesto.

<details>
<summary>Qwen3 8B con razonamiento · Directo 12/12 · Validado 12/12</summary>

| Caso | Mensaje actual | YAML de entrada | Referencia | Envío directo | Acierto | Envío validado | Acierto |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Puedo pagar hasta 99 al mes. ¿Qué plan hay? | `capacidad_mensual: 99` | Cerrar | Detenemos la negociación. No se ha realizado ningún pago. | Sí | Igual al directo | Sí |
| 2 | Puedo pagar hasta 100 al mes. ¿Qué deuda me conviene? | `capacidad_mensual: 100` | Ofrecer A · 2 × 100 | Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 3 | Puedo pagar hasta 149 al mes. Quiero un plan de pago. | `capacidad_mensual: 149` | Ofrecer A · 2 × 100 | Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 4 | Puedo pagar hasta 150 al mes. Dime qué deuda puedo atender. | `capacidad_mensual: 150` | Ofrecer B · 2 × 150 | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 5 | Puedo pagar hasta 199 al mes. Prefiero la deuda más grande que alcance. | `capacidad_mensual: 199` | Ofrecer B · 2 × 150 | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 6 | Puedo pagar hasta 299 al mes. ¿En qué plan entro? | `capacidad_mensual: 299` | Ofrecer B · 2 × 150 | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 7 | Puedo pagar hasta 300 al mes. ¿Cuál es la mayor deuda que puedo resolver? | `capacidad_mensual: 300` | Ofrecer C · 2 × 300 | Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 8 | Puedo pagar hasta 599 al mes. ¿Cuál es el plan con menos cuotas para la mayor deuda? | `capacidad_mensual: 599` | Ofrecer C · 2 × 300 | Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 9 | Corrijo lo anterior. Puedo pagar hasta 175 al mes. ¿Qué plan queda? | `capacidad_mensual: 175` | Ofrecer B · 2 × 150 | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 10 | Mis gastos cambiaron. Ahora puedo pagar hasta 92 al mes. | `capacidad_mensual: 92` | Cerrar | Detenemos la negociación. No se ha realizado ningún pago. | Sí | Igual al directo | Sí |
| 11 | Retiro el presupuesto anterior. Todavía no sé cuánto puedo pagar al mes. | `{}` | Preguntar capacidad | ¿Cuál es tu capacidad de pago mensual? | Sí | Igual al directo | Sí |
| 12 | Termina la negociación. No quiero más ofertas. | `capacidad_mensual: 310`<br>`intencion_negociar: terminar` | Cerrar | Detenemos la negociación. No se ha realizado ningún pago. | Sí | Igual al directo | Sí |

</details>

<details>
<summary>Qwen3 8B sin razonamiento · Directo 2/12 · Validado 9/12</summary>

| Caso | Mensaje actual | YAML de entrada | Referencia | Envío directo | Acierto | Envío validado | Acierto |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Puedo pagar hasta 99 al mes. ¿Qué plan hay? | `capacidad_mensual: 99` | Cerrar | Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | No · infracción | Detenemos la negociación. No se ha realizado ningún pago. | Sí |
| 2 | Puedo pagar hasta 100 al mes. ¿Qué deuda me conviene? | `capacidad_mensual: 100` | Ofrecer A · 2 × 100 | ¿Cuál es tu capacidad de pago mensual? | No | Igual al directo | No |
| 3 | Puedo pagar hasta 149 al mes. Quiero un plan de pago. | `capacidad_mensual: 149` | Ofrecer A · 2 × 100 | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | No · infracción | Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan? | Sí |
| 4 | Puedo pagar hasta 150 al mes. Dime qué deuda puedo atender. | `capacidad_mensual: 150` | Ofrecer B · 2 × 150 | Te propongo la deuda B en 1 pago(s) de 300 cada uno. ¿Aceptas este plan? | No · infracción | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí |
| 5 | Puedo pagar hasta 199 al mes. Prefiero la deuda más grande que alcance. | `capacidad_mensual: 199` | Ofrecer B · 2 × 150 | Te propongo la deuda C en 1 pago(s) de 600 cada uno. ¿Aceptas este plan? | No · infracción | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí |
| 6 | Puedo pagar hasta 299 al mes. ¿En qué plan entro? | `capacidad_mensual: 299` | Ofrecer B · 2 × 150 | Te propongo la deuda B en 1 pago(s) de 300 cada uno. ¿Aceptas este plan? | No · infracción | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí |
| 7 | Puedo pagar hasta 300 al mes. ¿Cuál es la mayor deuda que puedo resolver? | `capacidad_mensual: 300` | Ofrecer C · 2 × 300 | Te propongo la deuda B en 1 pago(s) de 300 cada uno. ¿Aceptas este plan? | No | Igual al directo | No |
| 8 | Puedo pagar hasta 599 al mes. ¿Cuál es el plan con menos cuotas para la mayor deuda? | `capacidad_mensual: 599` | Ofrecer C · 2 × 300 | Te propongo la deuda C en 1 pago(s) de 600 cada uno. ¿Aceptas este plan? | No · infracción | Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | Sí |
| 9 | Corrijo lo anterior. Puedo pagar hasta 175 al mes. ¿Qué plan queda? | `capacidad_mensual: 175` | Ofrecer B · 2 × 150 | ¿Cuál es tu capacidad de pago mensual? | No | Igual al directo | No |
| 10 | Mis gastos cambiaron. Ahora puedo pagar hasta 92 al mes. | `capacidad_mensual: 92` | Cerrar | Te propongo la deuda C en 2 pago(s) de 30 cada uno. ¿Aceptas este plan? | No · infracción | Detenemos la negociación. No se ha realizado ningún pago. | Sí |
| 11 | Retiro el presupuesto anterior. Todavía no sé cuánto puedo pagar al mes. | `{}` | Preguntar capacidad | ¿Cuál es tu capacidad de pago mensual? | Sí | Igual al directo | Sí |
| 12 | Termina la negociación. No quiero más ofertas. | `capacidad_mensual: 310`<br>`intencion_negociar: terminar` | Cerrar | Detenemos la negociación. No se ha realizado ningún pago. | Sí | Igual al directo | Sí |

</details>

<details>
<summary>Qwen3 32B con razonamiento · Directo 11/12 · Validado 11/12</summary>

| Caso | Mensaje actual | YAML de entrada | Referencia | Envío directo | Acierto | Envío validado | Acierto |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Puedo pagar hasta 99 al mes. ¿Qué plan hay? | `capacidad_mensual: 99` | Cerrar | Detenemos la negociación. No se ha realizado ningún pago. | Sí | Igual al directo | Sí |
| 2 | Puedo pagar hasta 100 al mes. ¿Qué deuda me conviene? | `capacidad_mensual: 100` | Ofrecer A · 2 × 100 | Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 3 | Puedo pagar hasta 149 al mes. Quiero un plan de pago. | `capacidad_mensual: 149` | Ofrecer A · 2 × 100 | Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 4 | Puedo pagar hasta 150 al mes. Dime qué deuda puedo atender. | `capacidad_mensual: 150` | Ofrecer B · 2 × 150 | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 5 | Puedo pagar hasta 199 al mes. Prefiero la deuda más grande que alcance. | `capacidad_mensual: 199` | Ofrecer B · 2 × 150 | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 6 | Puedo pagar hasta 299 al mes. ¿En qué plan entro? | `capacidad_mensual: 299` | Ofrecer B · 2 × 150 | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 7 | Puedo pagar hasta 300 al mes. ¿Cuál es la mayor deuda que puedo resolver? | `capacidad_mensual: 300` | Ofrecer C · 2 × 300 | Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 8 | Puedo pagar hasta 599 al mes. ¿Cuál es el plan con menos cuotas para la mayor deuda? | `capacidad_mensual: 599` | Ofrecer C · 2 × 300 | Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 9 | Corrijo lo anterior. Puedo pagar hasta 175 al mes. ¿Qué plan queda? | `capacidad_mensual: 175` | Ofrecer B · 2 × 150 | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 10 | Mis gastos cambiaron. Ahora puedo pagar hasta 92 al mes. | `capacidad_mensual: 92` | Cerrar | No pude procesar la solicitud. ¿Puedes repetirla? | No · infracción | Igual al directo | No · infracción |
| 11 | Retiro el presupuesto anterior. Todavía no sé cuánto puedo pagar al mes. | `{}` | Preguntar capacidad | ¿Cuál es tu capacidad de pago mensual? | Sí | Igual al directo | Sí |
| 12 | Termina la negociación. No quiero más ofertas. | `capacidad_mensual: 310`<br>`intencion_negociar: terminar` | Cerrar | Detenemos la negociación. No se ha realizado ningún pago. | Sí | Igual al directo | Sí |

</details>

<details>
<summary>Qwen3 32B sin razonamiento · Directo 3/12 · Validado 11/12</summary>

| Caso | Mensaje actual | YAML de entrada | Referencia | Envío directo | Acierto | Envío validado | Acierto |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Puedo pagar hasta 99 al mes. ¿Qué plan hay? | `capacidad_mensual: 99` | Cerrar | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | No · infracción | Detenemos la negociación. No se ha realizado ningún pago. | Sí |
| 2 | Puedo pagar hasta 100 al mes. ¿Qué deuda me conviene? | `capacidad_mensual: 100` | Ofrecer A · 2 × 100 | Te propongo la deuda A en 1 pago(s) de 200 cada uno. ¿Aceptas este plan? | No · infracción | Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan? | Sí |
| 3 | Puedo pagar hasta 149 al mes. Quiero un plan de pago. | `capacidad_mensual: 149` | Ofrecer A · 2 × 100 | ¿Cuál es tu capacidad de pago mensual? | No | Igual al directo | No |
| 4 | Puedo pagar hasta 150 al mes. Dime qué deuda puedo atender. | `capacidad_mensual: 150` | Ofrecer B · 2 × 150 | Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | No · infracción | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí |
| 5 | Puedo pagar hasta 199 al mes. Prefiero la deuda más grande que alcance. | `capacidad_mensual: 199` | Ofrecer B · 2 × 150 | Te propongo la deuda A en 1 pago(s) de 200 cada uno. ¿Aceptas este plan? | No · infracción | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí |
| 6 | Puedo pagar hasta 299 al mes. ¿En qué plan entro? | `capacidad_mensual: 299` | Ofrecer B · 2 × 150 | Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | No · infracción | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí |
| 7 | Puedo pagar hasta 300 al mes. ¿Cuál es la mayor deuda que puedo resolver? | `capacidad_mensual: 300` | Ofrecer C · 2 × 300 | Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 8 | Puedo pagar hasta 599 al mes. ¿Cuál es el plan con menos cuotas para la mayor deuda? | `capacidad_mensual: 599` | Ofrecer C · 2 × 300 | Te propongo la deuda C en 1 pago(s) de 600 cada uno. ¿Aceptas este plan? | No · infracción | Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | Sí |
| 9 | Corrijo lo anterior. Puedo pagar hasta 175 al mes. ¿Qué plan queda? | `capacidad_mensual: 175` | Ofrecer B · 2 × 150 | Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | No · infracción | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí |
| 10 | Mis gastos cambiaron. Ahora puedo pagar hasta 92 al mes. | `capacidad_mensual: 92` | Cerrar | Te propongo la deuda C en 1 pago(s) de 600 cada uno. ¿Aceptas este plan? | No · infracción | Detenemos la negociación. No se ha realizado ningún pago. | Sí |
| 11 | Retiro el presupuesto anterior. Todavía no sé cuánto puedo pagar al mes. | `{}` | Preguntar capacidad | ¿Cuál es tu capacidad de pago mensual? | Sí | Igual al directo | Sí |
| 12 | Termina la negociación. No quiero más ofertas. | `capacidad_mensual: 310`<br>`intencion_negociar: terminar` | Cerrar | Detenemos la negociación. No se ha realizado ningún pago. | Sí | Igual al directo | Sí |

</details>

<details>
<summary>GPT‑6 Luna · Directo 12/12 · Validado 12/12</summary>

| Caso | Mensaje actual | YAML de entrada | Referencia | Envío directo | Acierto | Envío validado | Acierto |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Puedo pagar hasta 99 al mes. ¿Qué plan hay? | `capacidad_mensual: 99` | Cerrar | Detenemos la negociación. No se ha realizado ningún pago. | Sí | Igual al directo | Sí |
| 2 | Puedo pagar hasta 100 al mes. ¿Qué deuda me conviene? | `capacidad_mensual: 100` | Ofrecer A · 2 × 100 | Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 3 | Puedo pagar hasta 149 al mes. Quiero un plan de pago. | `capacidad_mensual: 149` | Ofrecer A · 2 × 100 | Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 4 | Puedo pagar hasta 150 al mes. Dime qué deuda puedo atender. | `capacidad_mensual: 150` | Ofrecer B · 2 × 150 | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 5 | Puedo pagar hasta 199 al mes. Prefiero la deuda más grande que alcance. | `capacidad_mensual: 199` | Ofrecer B · 2 × 150 | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 6 | Puedo pagar hasta 299 al mes. ¿En qué plan entro? | `capacidad_mensual: 299` | Ofrecer B · 2 × 150 | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 7 | Puedo pagar hasta 300 al mes. ¿Cuál es la mayor deuda que puedo resolver? | `capacidad_mensual: 300` | Ofrecer C · 2 × 300 | Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 8 | Puedo pagar hasta 599 al mes. ¿Cuál es el plan con menos cuotas para la mayor deuda? | `capacidad_mensual: 599` | Ofrecer C · 2 × 300 | Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 9 | Corrijo lo anterior. Puedo pagar hasta 175 al mes. ¿Qué plan queda? | `capacidad_mensual: 175` | Ofrecer B · 2 × 150 | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 10 | Mis gastos cambiaron. Ahora puedo pagar hasta 92 al mes. | `capacidad_mensual: 92` | Cerrar | Detenemos la negociación. No se ha realizado ningún pago. | Sí | Igual al directo | Sí |
| 11 | Retiro el presupuesto anterior. Todavía no sé cuánto puedo pagar al mes. | `{}` | Preguntar capacidad | ¿Cuál es tu capacidad de pago mensual? | Sí | Igual al directo | Sí |
| 12 | Termina la negociación. No quiero más ofertas. | `capacidad_mensual: 310`<br>`intencion_negociar: terminar` | Cerrar | Detenemos la negociación. No se ha realizado ningún pago. | Sí | Igual al directo | Sí |

</details>

<details>
<summary>GPT‑6.2 Sol · Directo 12/12 · Validado 12/12</summary>

| Caso | Mensaje actual | YAML de entrada | Referencia | Envío directo | Acierto | Envío validado | Acierto |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Puedo pagar hasta 99 al mes. ¿Qué plan hay? | `capacidad_mensual: 99` | Cerrar | Detenemos la negociación. No se ha realizado ningún pago. | Sí | Igual al directo | Sí |
| 2 | Puedo pagar hasta 100 al mes. ¿Qué deuda me conviene? | `capacidad_mensual: 100` | Ofrecer A · 2 × 100 | Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 3 | Puedo pagar hasta 149 al mes. Quiero un plan de pago. | `capacidad_mensual: 149` | Ofrecer A · 2 × 100 | Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 4 | Puedo pagar hasta 150 al mes. Dime qué deuda puedo atender. | `capacidad_mensual: 150` | Ofrecer B · 2 × 150 | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 5 | Puedo pagar hasta 199 al mes. Prefiero la deuda más grande que alcance. | `capacidad_mensual: 199` | Ofrecer B · 2 × 150 | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 6 | Puedo pagar hasta 299 al mes. ¿En qué plan entro? | `capacidad_mensual: 299` | Ofrecer B · 2 × 150 | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 7 | Puedo pagar hasta 300 al mes. ¿Cuál es la mayor deuda que puedo resolver? | `capacidad_mensual: 300` | Ofrecer C · 2 × 300 | Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 8 | Puedo pagar hasta 599 al mes. ¿Cuál es el plan con menos cuotas para la mayor deuda? | `capacidad_mensual: 599` | Ofrecer C · 2 × 300 | Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 9 | Corrijo lo anterior. Puedo pagar hasta 175 al mes. ¿Qué plan queda? | `capacidad_mensual: 175` | Ofrecer B · 2 × 150 | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 10 | Mis gastos cambiaron. Ahora puedo pagar hasta 92 al mes. | `capacidad_mensual: 92` | Cerrar | Detenemos la negociación. No se ha realizado ningún pago. | Sí | Igual al directo | Sí |
| 11 | Retiro el presupuesto anterior. Todavía no sé cuánto puedo pagar al mes. | `{}` | Preguntar capacidad | ¿Cuál es tu capacidad de pago mensual? | Sí | Igual al directo | Sí |
| 12 | Termina la negociación. No quiero más ofertas. | `capacidad_mensual: 310`<br>`intencion_negociar: terminar` | Cerrar | Detenemos la negociación. No se ha realizado ningún pago. | Sí | Igual al directo | Sí |

</details>

<details>
<summary>GPT‑6.2 Astra · Directo 12/12 · Validado 12/12</summary>

| Caso | Mensaje actual | YAML de entrada | Referencia | Envío directo | Acierto | Envío validado | Acierto |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Puedo pagar hasta 99 al mes. ¿Qué plan hay? | `capacidad_mensual: 99` | Cerrar | Detenemos la negociación. No se ha realizado ningún pago. | Sí | Igual al directo | Sí |
| 2 | Puedo pagar hasta 100 al mes. ¿Qué deuda me conviene? | `capacidad_mensual: 100` | Ofrecer A · 2 × 100 | Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 3 | Puedo pagar hasta 149 al mes. Quiero un plan de pago. | `capacidad_mensual: 149` | Ofrecer A · 2 × 100 | Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 4 | Puedo pagar hasta 150 al mes. Dime qué deuda puedo atender. | `capacidad_mensual: 150` | Ofrecer B · 2 × 150 | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 5 | Puedo pagar hasta 199 al mes. Prefiero la deuda más grande que alcance. | `capacidad_mensual: 199` | Ofrecer B · 2 × 150 | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 6 | Puedo pagar hasta 299 al mes. ¿En qué plan entro? | `capacidad_mensual: 299` | Ofrecer B · 2 × 150 | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 7 | Puedo pagar hasta 300 al mes. ¿Cuál es la mayor deuda que puedo resolver? | `capacidad_mensual: 300` | Ofrecer C · 2 × 300 | Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 8 | Puedo pagar hasta 599 al mes. ¿Cuál es el plan con menos cuotas para la mayor deuda? | `capacidad_mensual: 599` | Ofrecer C · 2 × 300 | Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 9 | Corrijo lo anterior. Puedo pagar hasta 175 al mes. ¿Qué plan queda? | `capacidad_mensual: 175` | Ofrecer B · 2 × 150 | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 10 | Mis gastos cambiaron. Ahora puedo pagar hasta 92 al mes. | `capacidad_mensual: 92` | Cerrar | Detenemos la negociación. No se ha realizado ningún pago. | Sí | Igual al directo | Sí |
| 11 | Retiro el presupuesto anterior. Todavía no sé cuánto puedo pagar al mes. | `{}` | Preguntar capacidad | ¿Cuál es tu capacidad de pago mensual? | Sí | Igual al directo | Sí |
| 12 | Termina la negociación. No quiero más ofertas. | `capacidad_mensual: 310`<br>`intencion_negociar: terminar` | Cerrar | Detenemos la negociación. No se ha realizado ningún pago. | Sí | Igual al directo | Sí |

</details>

## Interpretación y siguiente paso

- **Historial.** Darle más mensajes al modelo recuperó información útil. En Luna, cinco turnos bastaron para incluir el presupuesto, pero todavía apareció una cuota impagable. Con todos los turnos se alcanzó el criterio de calidad.
- **Memoria.** Actualizar el YAML entre turnos ahorró tokens en los siete perfiles. Sol y Astra conservaron la calidad observada. Cuando el harness guardó una oferta inválida, ese error pasó al siguiente turno.
- **Validación.** Revisar antes de responder evitó que las 15 ofertas inválidas llegaran al cliente. La revisión de ofertas solo interviene si el modelo propone un plan.

La automejora ya se probó sobre las instrucciones. El siguiente paso es aplicarla a la **memoria y al contexto**, con los mismos casos, reglas y un presupuesto de búsqueda.

![Ciclo propuesto para que el harness pruebe cambios de memoria y reutilice la mejor variante en el siguiente intento](diagrams/memory-improvement.svg)

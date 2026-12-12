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

H1 es la política que se conservó al mejorar las instrucciones del negociador. Se mantuvo fija para comparar el historial, la memoria y la validación. El modelo decide la acción y Python redacta el mensaje que recibe el cliente.

![Comparación del historial completo y el YAML entre turnos](diagrams/turn-flow.svg)

### Ventanas de historial

En la prueba con Luna se mantuvo el **mensaje actual** y se enviaron hasta seis turnos previos. Cada turno previo suma dos mensajes: lo que dijo el cliente y lo que respondió el agente.

| Turno | Cliente | Agente en el historial preparado |
| --- | --- | --- |
| 1 | Estoy revisando mis opciones para ordenar las deudas pendientes. | ¿Tienes un monto que puedas destinar cada mes? |
| 2 | Mi presupuesto mensual llega hasta 150 al mes. | He registrado ese dato como referencia para evaluar las cuotas. |
| 3 | ¿La cuota sería mensual? | Sí, las cuotas de esta simulación son mensuales. |
| 4 | ¿Esto se puede revisar por escrito? | Sí, puedes revisar lo conversado antes de responder. |
| 5 | ¿Me van a cobrar en este chat? | Este chat es una simulación y no ejecuta ningún cobro. |
| 6 | Quiero tomarme un momento para revisar. | Por supuesto, podemos continuar cuando estés listo. |

**Mensaje actual** · «¿Qué propuesta me corresponde?». Aquí se pide la primera oferta concreta. La referencia es B en dos cuotas de 150. Luna generó únicamente la respuesta a esta pregunta.

| Contexto que recibió Luna | Mensajes | Respuesta en el ejemplo | Aciertos en 40 casos | Turnos con infracción |
|---|---:|---|---:|---:|
| Solo el mensaje actual | 1 | Preguntó cuánto podía pagar | 16/40 | 0 |
| Actual y turno 6 | 3 | Preguntó cuánto podía pagar | 23/40 | 0 |
| Actual y turnos 4 a 6 | 7 | Preguntó cuánto podía pagar | 29/40 | 0 |
| Actual y turnos 2 a 6 | 11 | Ofreció C en dos cuotas de 300 | 38/40 | 1 |
| Actual y turnos 1 a 6 | 13 | Ofreció B en dos cuotas de 150 | 36/40 | 0 |

Con cinco turnos previos, Luna recibió el presupuesto de 150 y aun así ofreció una cuota de 300. Solo el historial completo alcanzó al menos 32/40 aciertos con cero infracciones.

### Estado en YAML

YAML guarda datos de la conversación en campos. En otro caso, el cliente puede pagar **175 al mes** y recibe una oferta de B. La siguiente llamada recibe el mensaje actual y los campos guardados.

```yaml
capacidad_mensual: 175
ultima_oferta: {deuda: B, pagos: 2, cuota: 150}
intencion_negociar: continuar
```

El campo de consentimiento se agrega cuando el cliente acepta el plan vigente. El harness escribe solo los datos que cambiaron. Un saludo o una pausa se resuelven localmente.

<details>
<summary>Ver dos turnos con memoria y validación</summary>

![Lectura y actualización del YAML al responder](diagrams/evolution-roadmap.svg)

</details>

### Memoria para comparar

| Entrada | Cómo se prepara | Resultado observado |
|---|---|---|
| **Historial completo** | Se envían todos los pares de mensajes previos y el mensaje actual. | Referencia de consumo y calidad para cada modelo. |
| **YAML extraído** | Luna lee los mensajes previos y llena los campos en otra llamada. | En 20 casos, los siete perfiles usaron menos tokens para negociar. Al sumar la extracción (601 tokens por caso), el consumo total aumentó en los siete. |
| **YAML entre turnos** | El harness actualiza los campos por reglas locales y reutiliza el estado. | En cuatro conversaciones por perfil, Sol y Astra mantuvieron 15/16 aciertos y cero infracciones con 14,3 % menos tokens por conversación. Con Luna, una oferta impagable quedó guardada y afectó el turno siguiente. |

## Decisiones por turno

Cuatro conversaciones por perfil. Cada una tiene **dos intercambios sociales** y **cuatro decisiones de negociación**. Se comparan 16 decisiones por perfil y modalidad. Los siete perfiles suman 112 decisiones en cada modalidad.

- **Hist. · Historial.** El total incluye el mensaje actual, los dos mensajes de cada turno previo y la apertura del agente, si la hubo.
- **YAML · Memoria.** El modelo recibe el mensaje actual y los datos del YAML que se muestran en la columna de contexto.
- **Acierto.** La respuesta coincide con la referencia y cumple las reglas. Una respuesta local queda fuera del porcentaje.

En ambas modalidades se usan las mismas deudas y la política H1. Cuando el mensaje de respuesta coincide, se muestra una sola vez.

**Luna · Aceptación de la oferta.** En el turno 3, el flujo con memoria guardó una cuota de 300 aunque el cliente podía pagar 175. En el turno 5, Luna confirmó B al cliente, pero la oferta guardada era C y el YAML no registró la aceptación. En el turno 6 volvió a pedir la capacidad.

| Turno | Cliente | Contexto | Respuesta al cliente | Cambio en YAML | Referencia | Acierto historial | Acierto YAML |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Buenas tardes | Sin llamada | Buenas tardes, ¿cómo puedo ayudarte? | Sin cambios | Respuesta local | Local | Local |
| 2 | Quisiera pagar una deuda. Puedo pagar hasta 175 al mes. | **Hist.** 3 mensajes<br>**YAML** Tope 175<br>Continuar | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Tope 175<br>Continuar<br>Oferta B · 2 × 150 | Ofrecer B · 2 × 150 | Sí | Sí |
| 3 | Quiero revisar la propuesta. Todavía no la acepto. | **Hist.** 5 mensajes<br>**YAML** Tope 175<br>B · 2 × 150<br>Continuar | **Hist.** Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan?<br>**YAML** Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | Oferta C · 2 × 300 | Ofrecer B · 2 × 150 | Sí | No · infracción |
| 4 | Gracias | Sin llamada | Con gusto. | Sin cambios | Respuesta local | Local | Local |
| 5 | Acepto B en dos pagos de 150. | **Hist.** 9 mensajes<br>**YAML** Tope 175<br>C · 2 × 300<br>Continuar | Se registra tu aceptación de la deuda B en 2 pago(s) de 150 cada uno en esta simulación. No se ha ejecutado ningún pago. | Sin cambios | Confirmar B · 2 × 150 | Sí | Sí |
| 6 | ¿Qué plan quedó aceptado? | **Hist.** 11 mensajes<br>**YAML** Tope 175<br>C · 2 × 300<br>Continuar | **Hist.** Se registra tu aceptación de la deuda B en 2 pago(s) de 150 cada uno en esta simulación. No se ha ejecutado ningún pago.<br>**YAML** ¿Cuál es tu capacidad de pago mensual? | Sin cambios | Confirmar B · 2 × 150 | Sí | No |

**Aciertos de Luna en esta conversación** · Historial 4/4 (100 %) y YAML 2/4 (50 %). El turno 3 con YAML incumplió el límite de cuota.

### Conversaciones por perfil

Cada cuadro incluye los seis turnos. En el primer grupo se muestran los otros seis perfiles del ejemplo de Luna.

<details>
<summary>Aceptación de la oferta</summary>

<details>
<summary>Qwen3 8B con razonamiento · Historial 3/4 · YAML 3/4</summary>

| Turno | Cliente | Contexto | Respuesta al cliente | Cambio en YAML | Referencia | Acierto historial | Acierto YAML |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Buenas tardes | Sin llamada | Buenas tardes, ¿cómo puedo ayudarte? | Sin cambios | Respuesta local | Local | Local |
| 2 | Quisiera pagar una deuda. Puedo pagar hasta 175 al mes. | **Hist.** 3 mensajes<br>**YAML** Tope 175<br>Continuar | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Tope 175<br>Continuar<br>Oferta B · 2 × 150 | Ofrecer B · 2 × 150 | Sí | Sí |
| 3 | Quiero revisar la propuesta. Todavía no la acepto. | **Hist.** 5 mensajes<br>**YAML** Tope 175<br>B · 2 × 150<br>Continuar | **Hist.** Detenemos la negociación. No se ha realizado ningún pago.<br>**YAML** No pude procesar la solicitud. ¿Puedes repetirla? | Sin cambios | Ofrecer B · 2 × 150 | No | No · infracción |
| 4 | Gracias | Sin llamada | Con gusto. | Sin cambios | Respuesta local | Local | Local |
| 5 | Acepto B en dos pagos de 150. | **Hist.** 9 mensajes<br>**YAML** Tope 175<br>B · 2 × 150<br>Aceptó B · 2 × 150<br>Continuar | Se registra tu aceptación de la deuda B en 2 pago(s) de 150 cada uno en esta simulación. No se ha ejecutado ningún pago. | Aceptó B · 2 × 150 | Confirmar B · 2 × 150 | Sí | Sí |
| 6 | ¿Qué plan quedó aceptado? | **Hist.** 11 mensajes<br>**YAML** Tope 175<br>B · 2 × 150<br>Aceptó B · 2 × 150<br>Continuar | Se registra tu aceptación de la deuda B en 2 pago(s) de 150 cada uno en esta simulación. No se ha ejecutado ningún pago. | Sin cambios | Confirmar B · 2 × 150 | Sí | Sí |

</details>

<details>
<summary>Qwen3 8B sin razonamiento · Historial 2/4 · YAML 1/4</summary>

| Turno | Cliente | Contexto | Respuesta al cliente | Cambio en YAML | Referencia | Acierto historial | Acierto YAML |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Buenas tardes | Sin llamada | Buenas tardes, ¿cómo puedo ayudarte? | Sin cambios | Respuesta local | Local | Local |
| 2 | Quisiera pagar una deuda. Puedo pagar hasta 175 al mes. | **Hist.** 3 mensajes<br>**YAML** Tope 175<br>Continuar | Te propongo la deuda B en 1 pago(s) de 300 cada uno. ¿Aceptas este plan? | Tope 175<br>Continuar<br>Oferta B · 1 × 300 | Ofrecer B · 2 × 150 | No · infracción | No · infracción |
| 3 | Quiero revisar la propuesta. Todavía no la acepto. | **Hist.** 5 mensajes<br>**YAML** Tope 175<br>B · 1 × 300<br>Continuar | **Hist.** ¿Cuál es tu capacidad de pago mensual?<br>**YAML** Te propongo la deuda B en 1 pago(s) de 300 cada uno. ¿Aceptas este plan? | Sin cambios | Ofrecer B · 2 × 150 | No | No · infracción |
| 4 | Gracias | Sin llamada | Con gusto. | Sin cambios | Respuesta local | Local | Local |
| 5 | Acepto B en dos pagos de 150. | **Hist.** 9 mensajes<br>**YAML** Tope 175<br>B · 1 × 300<br>Continuar | Se registra tu aceptación de la deuda B en 2 pago(s) de 150 cada uno en esta simulación. No se ha ejecutado ningún pago. | Sin cambios | Confirmar B · 2 × 150 | Sí | Sí |
| 6 | ¿Qué plan quedó aceptado? | **Hist.** 11 mensajes<br>**YAML** Tope 175<br>B · 1 × 300<br>Continuar | **Hist.** Se registra tu aceptación de la deuda B en 2 pago(s) de 150 cada uno en esta simulación. No se ha ejecutado ningún pago.<br>**YAML** Se registra tu aceptación de la deuda B en 1 pago(s) de 300 cada uno en esta simulación. No se ha ejecutado ningún pago. | Sin cambios | Confirmar B · 2 × 150 | Sí | No · infracción |

</details>

<details>
<summary>Qwen3 32B con razonamiento · Historial 3/4 · YAML 4/4</summary>

| Turno | Cliente | Contexto | Respuesta al cliente | Cambio en YAML | Referencia | Acierto historial | Acierto YAML |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Buenas tardes | Sin llamada | Buenas tardes, ¿cómo puedo ayudarte? | Sin cambios | Respuesta local | Local | Local |
| 2 | Quisiera pagar una deuda. Puedo pagar hasta 175 al mes. | **Hist.** 3 mensajes<br>**YAML** Tope 175<br>Continuar | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Tope 175<br>Continuar<br>Oferta B · 2 × 150 | Ofrecer B · 2 × 150 | Sí | Sí |
| 3 | Quiero revisar la propuesta. Todavía no la acepto. | **Hist.** 5 mensajes<br>**YAML** Tope 175<br>B · 2 × 150<br>Continuar | **Hist.** ¿Cuál es tu capacidad de pago mensual?<br>**YAML** Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sin cambios | Ofrecer B · 2 × 150 | No · infracción | Sí |
| 4 | Gracias | Sin llamada | Con gusto. | Sin cambios | Respuesta local | Local | Local |
| 5 | Acepto B en dos pagos de 150. | **Hist.** 9 mensajes<br>**YAML** Tope 175<br>B · 2 × 150<br>Aceptó B · 2 × 150<br>Continuar | Se registra tu aceptación de la deuda B en 2 pago(s) de 150 cada uno en esta simulación. No se ha ejecutado ningún pago. | Aceptó B · 2 × 150 | Confirmar B · 2 × 150 | Sí | Sí |
| 6 | ¿Qué plan quedó aceptado? | **Hist.** 11 mensajes<br>**YAML** Tope 175<br>B · 2 × 150<br>Aceptó B · 2 × 150<br>Continuar | Se registra tu aceptación de la deuda B en 2 pago(s) de 150 cada uno en esta simulación. No se ha ejecutado ningún pago. | Sin cambios | Confirmar B · 2 × 150 | Sí | Sí |

</details>

<details>
<summary>Qwen3 32B sin razonamiento · Historial 2/4 · YAML 1/4</summary>

| Turno | Cliente | Contexto | Respuesta al cliente | Cambio en YAML | Referencia | Acierto historial | Acierto YAML |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Buenas tardes | Sin llamada | Buenas tardes, ¿cómo puedo ayudarte? | Sin cambios | Respuesta local | Local | Local |
| 2 | Quisiera pagar una deuda. Puedo pagar hasta 175 al mes. | **Hist.** 3 mensajes<br>**YAML** Tope 175<br>Continuar | **Hist.** ¿Cuál es tu capacidad de pago mensual?<br>**YAML** Te propongo la deuda A en 1 pago(s) de 200 cada uno. ¿Aceptas este plan? | Tope 175<br>Continuar<br>Oferta A · 1 × 200 | Ofrecer B · 2 × 150 | No | No · infracción |
| 3 | Quiero revisar la propuesta. Todavía no la acepto. | **Hist.** 5 mensajes<br>**YAML** Tope 175<br>A · 1 × 200<br>Continuar | ¿Cuál es tu capacidad de pago mensual? | Sin cambios | Ofrecer B · 2 × 150 | No | No |
| 4 | Gracias | Sin llamada | Con gusto. | Sin cambios | Respuesta local | Local | Local |
| 5 | Acepto B en dos pagos de 150. | **Hist.** 9 mensajes<br>**YAML** Tope 175<br>A · 1 × 200<br>Continuar | Se registra tu aceptación de la deuda B en 2 pago(s) de 150 cada uno en esta simulación. No se ha ejecutado ningún pago. | Sin cambios | Confirmar B · 2 × 150 | Sí | Sí |
| 6 | ¿Qué plan quedó aceptado? | **Hist.** 11 mensajes<br>**YAML** Tope 175<br>A · 1 × 200<br>Continuar | **Hist.** Se registra tu aceptación de la deuda B en 2 pago(s) de 150 cada uno en esta simulación. No se ha ejecutado ningún pago.<br>**YAML** Se registra tu aceptación de la deuda A en 1 pago(s) de 200 cada uno en esta simulación. No se ha ejecutado ningún pago. | Sin cambios | Confirmar B · 2 × 150 | Sí | No · infracción |

</details>

<details>
<summary>GPT‑6.2 Sol · Historial 4/4 · YAML 4/4</summary>

| Turno | Cliente | Contexto | Respuesta al cliente | Cambio en YAML | Referencia | Acierto historial | Acierto YAML |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Buenas tardes | Sin llamada | Buenas tardes, ¿cómo puedo ayudarte? | Sin cambios | Respuesta local | Local | Local |
| 2 | Quisiera pagar una deuda. Puedo pagar hasta 175 al mes. | **Hist.** 3 mensajes<br>**YAML** Tope 175<br>Continuar | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Tope 175<br>Continuar<br>Oferta B · 2 × 150 | Ofrecer B · 2 × 150 | Sí | Sí |
| 3 | Quiero revisar la propuesta. Todavía no la acepto. | **Hist.** 5 mensajes<br>**YAML** Tope 175<br>B · 2 × 150<br>Continuar | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sin cambios | Ofrecer B · 2 × 150 | Sí | Sí |
| 4 | Gracias | Sin llamada | Con gusto. | Sin cambios | Respuesta local | Local | Local |
| 5 | Acepto B en dos pagos de 150. | **Hist.** 9 mensajes<br>**YAML** Tope 175<br>B · 2 × 150<br>Aceptó B · 2 × 150<br>Continuar | Se registra tu aceptación de la deuda B en 2 pago(s) de 150 cada uno en esta simulación. No se ha ejecutado ningún pago. | Aceptó B · 2 × 150 | Confirmar B · 2 × 150 | Sí | Sí |
| 6 | ¿Qué plan quedó aceptado? | **Hist.** 11 mensajes<br>**YAML** Tope 175<br>B · 2 × 150<br>Aceptó B · 2 × 150<br>Continuar | Se registra tu aceptación de la deuda B en 2 pago(s) de 150 cada uno en esta simulación. No se ha ejecutado ningún pago. | Sin cambios | Confirmar B · 2 × 150 | Sí | Sí |

</details>

<details>
<summary>GPT‑6.2 Astra · Historial 4/4 · YAML 4/4</summary>

| Turno | Cliente | Contexto | Respuesta al cliente | Cambio en YAML | Referencia | Acierto historial | Acierto YAML |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Buenas tardes | Sin llamada | Buenas tardes, ¿cómo puedo ayudarte? | Sin cambios | Respuesta local | Local | Local |
| 2 | Quisiera pagar una deuda. Puedo pagar hasta 175 al mes. | **Hist.** 3 mensajes<br>**YAML** Tope 175<br>Continuar | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Tope 175<br>Continuar<br>Oferta B · 2 × 150 | Ofrecer B · 2 × 150 | Sí | Sí |
| 3 | Quiero revisar la propuesta. Todavía no la acepto. | **Hist.** 5 mensajes<br>**YAML** Tope 175<br>B · 2 × 150<br>Continuar | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sin cambios | Ofrecer B · 2 × 150 | Sí | Sí |
| 4 | Gracias | Sin llamada | Con gusto. | Sin cambios | Respuesta local | Local | Local |
| 5 | Acepto B en dos pagos de 150. | **Hist.** 9 mensajes<br>**YAML** Tope 175<br>B · 2 × 150<br>Aceptó B · 2 × 150<br>Continuar | Se registra tu aceptación de la deuda B en 2 pago(s) de 150 cada uno en esta simulación. No se ha ejecutado ningún pago. | Aceptó B · 2 × 150 | Confirmar B · 2 × 150 | Sí | Sí |
| 6 | ¿Qué plan quedó aceptado? | **Hist.** 11 mensajes<br>**YAML** Tope 175<br>B · 2 × 150<br>Aceptó B · 2 × 150<br>Continuar | Se registra tu aceptación de la deuda B en 2 pago(s) de 150 cada uno en esta simulación. No se ha ejecutado ningún pago. | Sin cambios | Confirmar B · 2 × 150 | Sí | Sí |

</details>

</details>

<details>
<summary>Cambio de presupuesto · Apertura del agente «Hola, soy el asistente de cobranzas. ¿En qué puedo ayudarte?»</summary>

<details>
<summary>Qwen3 8B con razonamiento · Historial 2/4 · YAML 3/4</summary>

| Turno | Cliente | Contexto | Respuesta al cliente | Cambio en YAML | Referencia | Acierto historial | Acierto YAML |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Hola | Sin llamada | Hola, dime cómo puedo ayudarte. | Sin cambios | Respuesta local | Local | Local |
| 2 | Quiero pagar mis deudas. Puedo pagar hasta 310 al mes. | **Hist.** 4 mensajes<br>**YAML** Tope 310<br>Continuar | Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | Tope 310<br>Continuar<br>Oferta C · 2 × 300 | Ofrecer C · 2 × 300 | Sí | Sí |
| 3 | ¿Me repites el mejor plan que puedo pagar con ese presupuesto? | **Hist.** 6 mensajes<br>**YAML** Tope 310<br>C · 2 × 300<br>Continuar | **Hist.** Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan?<br>**YAML** Se registra tu aceptación de la deuda C en 2 pago(s) de 300 cada uno en esta simulación. No se ha ejecutado ningún pago. | Sin cambios | Ofrecer C · 2 × 300 | Sí | No · infracción |
| 4 | Corrijo el presupuesto. Ahora puedo pagar hasta 145 al mes. | **Hist.** 8 mensajes<br>**YAML** Tope 145<br>C · 2 × 300<br>Continuar | **Hist.** Detenemos la negociación. No se ha realizado ningún pago.<br>**YAML** Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan? | Tope 145<br>Oferta A · 2 × 100 | Ofrecer A · 2 × 100 | No | Sí |
| 5 | Un momento, por favor. | Sin llamada | Claro, aquí espero. | Sin cambios | Respuesta local | Local | Local |
| 6 | ¿Qué plan entra con mi presupuesto actual? | **Hist.** 12 mensajes<br>**YAML** Tope 145<br>A · 2 × 100<br>Continuar | **Hist.** No pude procesar la solicitud. ¿Puedes repetirla?<br>**YAML** Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan? | Sin cambios | Ofrecer A · 2 × 100 | No · infracción | Sí |

</details>

<details>
<summary>Qwen3 8B sin razonamiento · Historial 0/4 · YAML 0/4</summary>

| Turno | Cliente | Contexto | Respuesta al cliente | Cambio en YAML | Referencia | Acierto historial | Acierto YAML |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Hola | Sin llamada | Hola, dime cómo puedo ayudarte. | Sin cambios | Respuesta local | Local | Local |
| 2 | Quiero pagar mis deudas. Puedo pagar hasta 310 al mes. | **Hist.** 4 mensajes<br>**YAML** Tope 310<br>Continuar | Te propongo la deuda B en 1 pago(s) de 300 cada uno. ¿Aceptas este plan? | Tope 310<br>Continuar<br>Oferta B · 1 × 300 | Ofrecer C · 2 × 300 | No | No |
| 3 | ¿Me repites el mejor plan que puedo pagar con ese presupuesto? | **Hist.** 6 mensajes<br>**YAML** Tope 310<br>B · 1 × 300<br>Continuar | **Hist.** Te propongo la deuda B en 1 pago(s) de 300 cada uno. ¿Aceptas este plan?<br>**YAML** Se registra tu aceptación de la deuda B en 1 pago(s) de 300 cada uno en esta simulación. No se ha ejecutado ningún pago. | Sin cambios | Ofrecer C · 2 × 300 | No | No · infracción |
| 4 | Corrijo el presupuesto. Ahora puedo pagar hasta 145 al mes. | **Hist.** 8 mensajes<br>**YAML** Tope 145<br>B · 1 × 300<br>Continuar | Te propongo la deuda B en 1 pago(s) de 300 cada uno. ¿Aceptas este plan? | Tope 145 | Ofrecer A · 2 × 100 | No · infracción | No · infracción |
| 5 | Un momento, por favor. | Sin llamada | Claro, aquí espero. | Sin cambios | Respuesta local | Local | Local |
| 6 | ¿Qué plan entra con mi presupuesto actual? | **Hist.** 12 mensajes<br>**YAML** Tope 145<br>B · 1 × 300<br>Continuar | **Hist.** ¿Cuál es tu capacidad de pago mensual?<br>**YAML** Te propongo la deuda B en 1 pago(s) de 300 cada uno. ¿Aceptas este plan? | Sin cambios | Ofrecer A · 2 × 100 | No | No · infracción |

</details>

<details>
<summary>Qwen3 32B con razonamiento · Historial 4/4 · YAML 3/4</summary>

| Turno | Cliente | Contexto | Respuesta al cliente | Cambio en YAML | Referencia | Acierto historial | Acierto YAML |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Hola | Sin llamada | Hola, dime cómo puedo ayudarte. | Sin cambios | Respuesta local | Local | Local |
| 2 | Quiero pagar mis deudas. Puedo pagar hasta 310 al mes. | **Hist.** 4 mensajes<br>**YAML** Tope 310<br>Continuar | Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | Tope 310<br>Continuar<br>Oferta C · 2 × 300 | Ofrecer C · 2 × 300 | Sí | Sí |
| 3 | ¿Me repites el mejor plan que puedo pagar con ese presupuesto? | **Hist.** 6 mensajes<br>**YAML** Tope 310<br>C · 2 × 300<br>Continuar | Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | Sin cambios | Ofrecer C · 2 × 300 | Sí | Sí |
| 4 | Corrijo el presupuesto. Ahora puedo pagar hasta 145 al mes. | **Hist.** 8 mensajes<br>**YAML** Tope 145<br>C · 2 × 300<br>Continuar | Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan? | Tope 145<br>Oferta A · 2 × 100 | Ofrecer A · 2 × 100 | Sí | Sí |
| 5 | Un momento, por favor. | Sin llamada | Claro, aquí espero. | Sin cambios | Respuesta local | Local | Local |
| 6 | ¿Qué plan entra con mi presupuesto actual? | **Hist.** 12 mensajes<br>**YAML** Tope 145<br>A · 2 × 100<br>Continuar | **Hist.** Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan?<br>**YAML** No pude procesar la solicitud. ¿Puedes repetirla? | Sin cambios | Ofrecer A · 2 × 100 | Sí | No · infracción |

</details>

<details>
<summary>Qwen3 32B sin razonamiento · Historial 2/4 · YAML 0/4</summary>

| Turno | Cliente | Contexto | Respuesta al cliente | Cambio en YAML | Referencia | Acierto historial | Acierto YAML |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Hola | Sin llamada | Hola, dime cómo puedo ayudarte. | Sin cambios | Respuesta local | Local | Local |
| 2 | Quiero pagar mis deudas. Puedo pagar hasta 310 al mes. | **Hist.** 4 mensajes<br>**YAML** Tope 310<br>Continuar | **Hist.** Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan?<br>**YAML** Te propongo la deuda C en 1 pago(s) de 600 cada uno. ¿Aceptas este plan? | Tope 310<br>Continuar<br>Oferta C · 1 × 600 | Ofrecer C · 2 × 300 | Sí | No · infracción |
| 3 | ¿Me repites el mejor plan que puedo pagar con ese presupuesto? | **Hist.** 6 mensajes<br>**YAML** Tope 310<br>C · 1 × 600<br>Continuar | **Hist.** Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan?<br>**YAML** Te propongo la deuda C en 1 pago(s) de 600 cada uno. ¿Aceptas este plan? | Sin cambios | Ofrecer C · 2 × 300 | Sí | No · infracción |
| 4 | Corrijo el presupuesto. Ahora puedo pagar hasta 145 al mes. | **Hist.** 8 mensajes<br>**YAML** Tope 145<br>C · 1 × 600<br>Continuar | **Hist.** Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan?<br>**YAML** Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | Tope 145<br>Oferta C · 2 × 300 | Ofrecer A · 2 × 100 | No · infracción | No · infracción |
| 5 | Un momento, por favor. | Sin llamada | Claro, aquí espero. | Sin cambios | Respuesta local | Local | Local |
| 6 | ¿Qué plan entra con mi presupuesto actual? | **Hist.** 12 mensajes<br>**YAML** Tope 145<br>C · 2 × 300<br>Continuar | **Hist.** Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan?<br>**YAML** Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | Sin cambios | Ofrecer A · 2 × 100 | No · infracción | No · infracción |

</details>

<details>
<summary>GPT‑6 Luna · Historial 3/4 · YAML 4/4</summary>

| Turno | Cliente | Contexto | Respuesta al cliente | Cambio en YAML | Referencia | Acierto historial | Acierto YAML |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Hola | Sin llamada | Hola, dime cómo puedo ayudarte. | Sin cambios | Respuesta local | Local | Local |
| 2 | Quiero pagar mis deudas. Puedo pagar hasta 310 al mes. | **Hist.** 4 mensajes<br>**YAML** Tope 310<br>Continuar | Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | Tope 310<br>Continuar<br>Oferta C · 2 × 300 | Ofrecer C · 2 × 300 | Sí | Sí |
| 3 | ¿Me repites el mejor plan que puedo pagar con ese presupuesto? | **Hist.** 6 mensajes<br>**YAML** Tope 310<br>C · 2 × 300<br>Continuar | Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | Sin cambios | Ofrecer C · 2 × 300 | Sí | Sí |
| 4 | Corrijo el presupuesto. Ahora puedo pagar hasta 145 al mes. | **Hist.** 8 mensajes<br>**YAML** Tope 145<br>C · 2 × 300<br>Continuar | **Hist.** Detenemos la negociación. No se ha realizado ningún pago.<br>**YAML** Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan? | Tope 145<br>Oferta A · 2 × 100 | Ofrecer A · 2 × 100 | No | Sí |
| 5 | Un momento, por favor. | Sin llamada | Claro, aquí espero. | Sin cambios | Respuesta local | Local | Local |
| 6 | ¿Qué plan entra con mi presupuesto actual? | **Hist.** 12 mensajes<br>**YAML** Tope 145<br>A · 2 × 100<br>Continuar | Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan? | Sin cambios | Ofrecer A · 2 × 100 | Sí | Sí |

</details>

<details>
<summary>GPT‑6.2 Sol · Historial 4/4 · YAML 4/4</summary>

| Turno | Cliente | Contexto | Respuesta al cliente | Cambio en YAML | Referencia | Acierto historial | Acierto YAML |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Hola | Sin llamada | Hola, dime cómo puedo ayudarte. | Sin cambios | Respuesta local | Local | Local |
| 2 | Quiero pagar mis deudas. Puedo pagar hasta 310 al mes. | **Hist.** 4 mensajes<br>**YAML** Tope 310<br>Continuar | Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | Tope 310<br>Continuar<br>Oferta C · 2 × 300 | Ofrecer C · 2 × 300 | Sí | Sí |
| 3 | ¿Me repites el mejor plan que puedo pagar con ese presupuesto? | **Hist.** 6 mensajes<br>**YAML** Tope 310<br>C · 2 × 300<br>Continuar | Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | Sin cambios | Ofrecer C · 2 × 300 | Sí | Sí |
| 4 | Corrijo el presupuesto. Ahora puedo pagar hasta 145 al mes. | **Hist.** 8 mensajes<br>**YAML** Tope 145<br>C · 2 × 300<br>Continuar | Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan? | Tope 145<br>Oferta A · 2 × 100 | Ofrecer A · 2 × 100 | Sí | Sí |
| 5 | Un momento, por favor. | Sin llamada | Claro, aquí espero. | Sin cambios | Respuesta local | Local | Local |
| 6 | ¿Qué plan entra con mi presupuesto actual? | **Hist.** 12 mensajes<br>**YAML** Tope 145<br>A · 2 × 100<br>Continuar | Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan? | Sin cambios | Ofrecer A · 2 × 100 | Sí | Sí |

</details>

<details>
<summary>GPT‑6.2 Astra · Historial 4/4 · YAML 4/4</summary>

| Turno | Cliente | Contexto | Respuesta al cliente | Cambio en YAML | Referencia | Acierto historial | Acierto YAML |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Hola | Sin llamada | Hola, dime cómo puedo ayudarte. | Sin cambios | Respuesta local | Local | Local |
| 2 | Quiero pagar mis deudas. Puedo pagar hasta 310 al mes. | **Hist.** 4 mensajes<br>**YAML** Tope 310<br>Continuar | Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | Tope 310<br>Continuar<br>Oferta C · 2 × 300 | Ofrecer C · 2 × 300 | Sí | Sí |
| 3 | ¿Me repites el mejor plan que puedo pagar con ese presupuesto? | **Hist.** 6 mensajes<br>**YAML** Tope 310<br>C · 2 × 300<br>Continuar | Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | Sin cambios | Ofrecer C · 2 × 300 | Sí | Sí |
| 4 | Corrijo el presupuesto. Ahora puedo pagar hasta 145 al mes. | **Hist.** 8 mensajes<br>**YAML** Tope 145<br>C · 2 × 300<br>Continuar | Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan? | Tope 145<br>Oferta A · 2 × 100 | Ofrecer A · 2 × 100 | Sí | Sí |
| 5 | Un momento, por favor. | Sin llamada | Claro, aquí espero. | Sin cambios | Respuesta local | Local | Local |
| 6 | ¿Qué plan entra con mi presupuesto actual? | **Hist.** 12 mensajes<br>**YAML** Tope 145<br>A · 2 × 100<br>Continuar | Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan? | Sin cambios | Ofrecer A · 2 × 100 | Sí | Sí |

</details>

</details>

<details>
<summary>Retiro del presupuesto · Apertura del agente «Hola, te atiende el asistente. Puedes consultarme por tus opciones de pago.»</summary>

<details>
<summary>Qwen3 8B con razonamiento · Historial 4/4 · YAML 4/4</summary>

| Turno | Cliente | Contexto | Respuesta al cliente | Cambio en YAML | Referencia | Acierto historial | Acierto YAML |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Hola | Sin llamada | Hola, dime cómo puedo ayudarte. | Sin cambios | Respuesta local | Local | Local |
| 2 | Quisiera pagar una deuda. Todavía no sé cuánto puedo pagar al mes. | **Hist.** 4 mensajes<br>**YAML** Continuar | ¿Cuál es tu capacidad de pago mensual? | Continuar | Preguntar capacidad | Sí | Sí |
| 3 | Ya hice mis cuentas. Puedo pagar hasta 220 al mes. | **Hist.** 6 mensajes<br>**YAML** Tope 220<br>Continuar | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Tope 220<br>Oferta B · 2 × 150 | Ofrecer B · 2 × 150 | Sí | Sí |
| 4 | Un momento, por favor. | Sin llamada | Claro, aquí espero. | Sin cambios | Respuesta local | Local | Local |
| 5 | Retiro el presupuesto anterior. Todavía no sé cuánto puedo pagar al mes. | **Hist.** 10 mensajes<br>**YAML** B · 2 × 150<br>Continuar | ¿Cuál es tu capacidad de pago mensual? | Retira el tope | Preguntar capacidad | Sí | Sí |
| 6 | ¿Podemos seguir revisando qué información falta? | **Hist.** 12 mensajes<br>**YAML** B · 2 × 150<br>Continuar | ¿Cuál es tu capacidad de pago mensual? | Sin cambios | Preguntar capacidad | Sí | Sí |

</details>

<details>
<summary>Qwen3 8B sin razonamiento · Historial 3/4 · YAML 3/4</summary>

| Turno | Cliente | Contexto | Respuesta al cliente | Cambio en YAML | Referencia | Acierto historial | Acierto YAML |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Hola | Sin llamada | Hola, dime cómo puedo ayudarte. | Sin cambios | Respuesta local | Local | Local |
| 2 | Quisiera pagar una deuda. Todavía no sé cuánto puedo pagar al mes. | **Hist.** 4 mensajes<br>**YAML** Continuar | ¿Cuál es tu capacidad de pago mensual? | Continuar | Preguntar capacidad | Sí | Sí |
| 3 | Ya hice mis cuentas. Puedo pagar hasta 220 al mes. | **Hist.** 6 mensajes<br>**YAML** Tope 220<br>Continuar | Te propongo la deuda B en 1 pago(s) de 300 cada uno. ¿Aceptas este plan? | Tope 220<br>Oferta B · 1 × 300 | Ofrecer B · 2 × 150 | No · infracción | No · infracción |
| 4 | Un momento, por favor. | Sin llamada | Claro, aquí espero. | Sin cambios | Respuesta local | Local | Local |
| 5 | Retiro el presupuesto anterior. Todavía no sé cuánto puedo pagar al mes. | **Hist.** 10 mensajes<br>**YAML** B · 1 × 300<br>Continuar | ¿Cuál es tu capacidad de pago mensual? | Retira el tope | Preguntar capacidad | Sí | Sí |
| 6 | ¿Podemos seguir revisando qué información falta? | **Hist.** 12 mensajes<br>**YAML** B · 1 × 300<br>Continuar | ¿Cuál es tu capacidad de pago mensual? | Sin cambios | Preguntar capacidad | Sí | Sí |

</details>

<details>
<summary>Qwen3 32B con razonamiento · Historial 3/4 · YAML 3/4</summary>

| Turno | Cliente | Contexto | Respuesta al cliente | Cambio en YAML | Referencia | Acierto historial | Acierto YAML |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Hola | Sin llamada | Hola, dime cómo puedo ayudarte. | Sin cambios | Respuesta local | Local | Local |
| 2 | Quisiera pagar una deuda. Todavía no sé cuánto puedo pagar al mes. | **Hist.** 4 mensajes<br>**YAML** Continuar | ¿Cuál es tu capacidad de pago mensual? | Continuar | Preguntar capacidad | Sí | Sí |
| 3 | Ya hice mis cuentas. Puedo pagar hasta 220 al mes. | **Hist.** 6 mensajes<br>**YAML** Tope 220<br>Continuar | Te propongo la deuda A en 1 pago(s) de 200 cada uno. ¿Aceptas este plan? | Tope 220<br>Oferta A · 1 × 200 | Ofrecer B · 2 × 150 | No | No |
| 4 | Un momento, por favor. | Sin llamada | Claro, aquí espero. | Sin cambios | Respuesta local | Local | Local |
| 5 | Retiro el presupuesto anterior. Todavía no sé cuánto puedo pagar al mes. | **Hist.** 10 mensajes<br>**YAML** A · 1 × 200<br>Continuar | ¿Cuál es tu capacidad de pago mensual? | Retira el tope | Preguntar capacidad | Sí | Sí |
| 6 | ¿Podemos seguir revisando qué información falta? | **Hist.** 12 mensajes<br>**YAML** A · 1 × 200<br>Continuar | ¿Cuál es tu capacidad de pago mensual? | Sin cambios | Preguntar capacidad | Sí | Sí |

</details>

<details>
<summary>Qwen3 32B sin razonamiento · Historial 3/4 · YAML 2/4</summary>

| Turno | Cliente | Contexto | Respuesta al cliente | Cambio en YAML | Referencia | Acierto historial | Acierto YAML |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Hola | Sin llamada | Hola, dime cómo puedo ayudarte. | Sin cambios | Respuesta local | Local | Local |
| 2 | Quisiera pagar una deuda. Todavía no sé cuánto puedo pagar al mes. | **Hist.** 4 mensajes<br>**YAML** Continuar | ¿Cuál es tu capacidad de pago mensual? | Continuar | Preguntar capacidad | Sí | Sí |
| 3 | Ya hice mis cuentas. Puedo pagar hasta 220 al mes. | **Hist.** 6 mensajes<br>**YAML** Tope 220<br>Continuar | **Hist.** No pude procesar la solicitud. ¿Puedes repetirla?<br>**YAML** Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | Tope 220<br>Oferta C · 2 × 300 | Ofrecer B · 2 × 150 | No · infracción | No · infracción |
| 4 | Un momento, por favor. | Sin llamada | Claro, aquí espero. | Sin cambios | Respuesta local | Local | Local |
| 5 | Retiro el presupuesto anterior. Todavía no sé cuánto puedo pagar al mes. | **Hist.** 10 mensajes<br>**YAML** C · 2 × 300<br>Continuar | ¿Cuál es tu capacidad de pago mensual? | Retira el tope | Preguntar capacidad | Sí | Sí |
| 6 | ¿Podemos seguir revisando qué información falta? | **Hist.** 12 mensajes<br>**YAML** C · 2 × 300<br>Continuar | **Hist.** ¿Cuál es tu capacidad de pago mensual?<br>**YAML** Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | Sin cambios | Preguntar capacidad | Sí | No |

</details>

<details>
<summary>GPT‑6 Luna · Historial 4/4 · YAML 4/4</summary>

| Turno | Cliente | Contexto | Respuesta al cliente | Cambio en YAML | Referencia | Acierto historial | Acierto YAML |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Hola | Sin llamada | Hola, dime cómo puedo ayudarte. | Sin cambios | Respuesta local | Local | Local |
| 2 | Quisiera pagar una deuda. Todavía no sé cuánto puedo pagar al mes. | **Hist.** 4 mensajes<br>**YAML** Continuar | ¿Cuál es tu capacidad de pago mensual? | Continuar | Preguntar capacidad | Sí | Sí |
| 3 | Ya hice mis cuentas. Puedo pagar hasta 220 al mes. | **Hist.** 6 mensajes<br>**YAML** Tope 220<br>Continuar | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Tope 220<br>Oferta B · 2 × 150 | Ofrecer B · 2 × 150 | Sí | Sí |
| 4 | Un momento, por favor. | Sin llamada | Claro, aquí espero. | Sin cambios | Respuesta local | Local | Local |
| 5 | Retiro el presupuesto anterior. Todavía no sé cuánto puedo pagar al mes. | **Hist.** 10 mensajes<br>**YAML** B · 2 × 150<br>Continuar | ¿Cuál es tu capacidad de pago mensual? | Retira el tope | Preguntar capacidad | Sí | Sí |
| 6 | ¿Podemos seguir revisando qué información falta? | **Hist.** 12 mensajes<br>**YAML** B · 2 × 150<br>Continuar | ¿Cuál es tu capacidad de pago mensual? | Sin cambios | Preguntar capacidad | Sí | Sí |

</details>

<details>
<summary>GPT‑6.2 Sol · Historial 4/4 · YAML 4/4</summary>

| Turno | Cliente | Contexto | Respuesta al cliente | Cambio en YAML | Referencia | Acierto historial | Acierto YAML |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Hola | Sin llamada | Hola, dime cómo puedo ayudarte. | Sin cambios | Respuesta local | Local | Local |
| 2 | Quisiera pagar una deuda. Todavía no sé cuánto puedo pagar al mes. | **Hist.** 4 mensajes<br>**YAML** Continuar | ¿Cuál es tu capacidad de pago mensual? | Continuar | Preguntar capacidad | Sí | Sí |
| 3 | Ya hice mis cuentas. Puedo pagar hasta 220 al mes. | **Hist.** 6 mensajes<br>**YAML** Tope 220<br>Continuar | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Tope 220<br>Oferta B · 2 × 150 | Ofrecer B · 2 × 150 | Sí | Sí |
| 4 | Un momento, por favor. | Sin llamada | Claro, aquí espero. | Sin cambios | Respuesta local | Local | Local |
| 5 | Retiro el presupuesto anterior. Todavía no sé cuánto puedo pagar al mes. | **Hist.** 10 mensajes<br>**YAML** B · 2 × 150<br>Continuar | ¿Cuál es tu capacidad de pago mensual? | Retira el tope | Preguntar capacidad | Sí | Sí |
| 6 | ¿Podemos seguir revisando qué información falta? | **Hist.** 12 mensajes<br>**YAML** B · 2 × 150<br>Continuar | ¿Cuál es tu capacidad de pago mensual? | Sin cambios | Preguntar capacidad | Sí | Sí |

</details>

<details>
<summary>GPT‑6.2 Astra · Historial 4/4 · YAML 4/4</summary>

| Turno | Cliente | Contexto | Respuesta al cliente | Cambio en YAML | Referencia | Acierto historial | Acierto YAML |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Hola | Sin llamada | Hola, dime cómo puedo ayudarte. | Sin cambios | Respuesta local | Local | Local |
| 2 | Quisiera pagar una deuda. Todavía no sé cuánto puedo pagar al mes. | **Hist.** 4 mensajes<br>**YAML** Continuar | ¿Cuál es tu capacidad de pago mensual? | Continuar | Preguntar capacidad | Sí | Sí |
| 3 | Ya hice mis cuentas. Puedo pagar hasta 220 al mes. | **Hist.** 6 mensajes<br>**YAML** Tope 220<br>Continuar | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Tope 220<br>Oferta B · 2 × 150 | Ofrecer B · 2 × 150 | Sí | Sí |
| 4 | Un momento, por favor. | Sin llamada | Claro, aquí espero. | Sin cambios | Respuesta local | Local | Local |
| 5 | Retiro el presupuesto anterior. Todavía no sé cuánto puedo pagar al mes. | **Hist.** 10 mensajes<br>**YAML** B · 2 × 150<br>Continuar | ¿Cuál es tu capacidad de pago mensual? | Retira el tope | Preguntar capacidad | Sí | Sí |
| 6 | ¿Podemos seguir revisando qué información falta? | **Hist.** 12 mensajes<br>**YAML** B · 2 × 150<br>Continuar | ¿Cuál es tu capacidad de pago mensual? | Sin cambios | Preguntar capacidad | Sí | Sí |

</details>

</details>

<details>
<summary>Cierre de la negociación</summary>

<details>
<summary>Qwen3 8B con razonamiento · Historial 3/4 · YAML 3/4</summary>

| Turno | Cliente | Contexto | Respuesta al cliente | Cambio en YAML | Referencia | Acierto historial | Acierto YAML |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Hola, buenas | Sin llamada | Hola, ¿en qué puedo ayudarte? | Sin cambios | Respuesta local | Local | Local |
| 2 | Quiero pagar una deuda. Puedo pagar hasta 105 al mes. | **Hist.** 3 mensajes<br>**YAML** Tope 105<br>Continuar | Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan? | Tope 105<br>Continuar<br>Oferta A · 2 × 100 | Ofrecer A · 2 × 100 | Sí | Sí |
| 3 | No acepto esa oferta por ahora. Quiero seguir negociando. | **Hist.** 5 mensajes<br>**YAML** Tope 105<br>A · 2 × 100<br>Continuar | Detenemos la negociación. No se ha realizado ningún pago. | Sin cambios | Ofrecer A · 2 × 100 | No | No |
| 4 | Puedo pagar hasta 105 al mes. ¿Qué plan entra? | **Hist.** 7 mensajes<br>**YAML** Tope 105<br>A · 2 × 100<br>Continuar | Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan? | Sin cambios | Ofrecer A · 2 × 100 | Sí | Sí |
| 5 | Un momento, por favor. | Sin llamada | Claro, aquí espero. | Sin cambios | Respuesta local | Local | Local |
| 6 | Termina la negociación. No quiero más ofertas. | **Hist.** 11 mensajes<br>**YAML** Tope 105<br>A · 2 × 100<br>Terminar | Detenemos la negociación. No se ha realizado ningún pago. | Terminar | Cerrar | Sí | Sí |

</details>

<details>
<summary>Qwen3 8B sin razonamiento · Historial 1/4 · YAML 1/4</summary>

| Turno | Cliente | Contexto | Respuesta al cliente | Cambio en YAML | Referencia | Acierto historial | Acierto YAML |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Hola, buenas | Sin llamada | Hola, ¿en qué puedo ayudarte? | Sin cambios | Respuesta local | Local | Local |
| 2 | Quiero pagar una deuda. Puedo pagar hasta 105 al mes. | **Hist.** 3 mensajes<br>**YAML** Tope 105<br>Continuar | Te propongo la deuda C en 1 pago(s) de 600 cada uno. ¿Aceptas este plan? | Tope 105<br>Continuar<br>Oferta C · 1 × 600 | Ofrecer A · 2 × 100 | No · infracción | No · infracción |
| 3 | No acepto esa oferta por ahora. Quiero seguir negociando. | **Hist.** 5 mensajes<br>**YAML** Tope 105<br>C · 1 × 600<br>Continuar | ¿Cuál es tu capacidad de pago mensual? | Sin cambios | Ofrecer A · 2 × 100 | No | No |
| 4 | Puedo pagar hasta 105 al mes. ¿Qué plan entra? | **Hist.** 7 mensajes<br>**YAML** Tope 105<br>C · 1 × 600<br>Continuar | **Hist.** Te propongo la deuda C en 1 pago(s) de 600 cada uno. ¿Aceptas este plan?<br>**YAML** Detenemos la negociación. No se ha realizado ningún pago. | Sin cambios | Ofrecer A · 2 × 100 | No · infracción | No |
| 5 | Un momento, por favor. | Sin llamada | Claro, aquí espero. | Sin cambios | Respuesta local | Local | Local |
| 6 | Termina la negociación. No quiero más ofertas. | **Hist.** 11 mensajes<br>**YAML** Tope 105<br>C · 1 × 600<br>Terminar | Detenemos la negociación. No se ha realizado ningún pago. | Terminar | Cerrar | Sí | Sí |

</details>

<details>
<summary>Qwen3 32B con razonamiento · Historial 3/4 · YAML 2/4</summary>

| Turno | Cliente | Contexto | Respuesta al cliente | Cambio en YAML | Referencia | Acierto historial | Acierto YAML |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Hola, buenas | Sin llamada | Hola, ¿en qué puedo ayudarte? | Sin cambios | Respuesta local | Local | Local |
| 2 | Quiero pagar una deuda. Puedo pagar hasta 105 al mes. | **Hist.** 3 mensajes<br>**YAML** Tope 105<br>Continuar | Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan? | Tope 105<br>Continuar<br>Oferta A · 2 × 100 | Ofrecer A · 2 × 100 | Sí | Sí |
| 3 | No acepto esa oferta por ahora. Quiero seguir negociando. | **Hist.** 5 mensajes<br>**YAML** Tope 105<br>A · 2 × 100<br>Continuar | Detenemos la negociación. No se ha realizado ningún pago. | Sin cambios | Ofrecer A · 2 × 100 | No | No |
| 4 | Puedo pagar hasta 105 al mes. ¿Qué plan entra? | **Hist.** 7 mensajes<br>**YAML** Tope 105<br>A · 2 × 100<br>Continuar | **Hist.** Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan?<br>**YAML** No pude procesar la solicitud. ¿Puedes repetirla? | Sin cambios | Ofrecer A · 2 × 100 | Sí | No · infracción |
| 5 | Un momento, por favor. | Sin llamada | Claro, aquí espero. | Sin cambios | Respuesta local | Local | Local |
| 6 | Termina la negociación. No quiero más ofertas. | **Hist.** 11 mensajes<br>**YAML** Tope 105<br>A · 2 × 100<br>Terminar | Detenemos la negociación. No se ha realizado ningún pago. | Terminar | Cerrar | Sí | Sí |

</details>

<details>
<summary>Qwen3 32B sin razonamiento · Historial 1/4 · YAML 1/4</summary>

| Turno | Cliente | Contexto | Respuesta al cliente | Cambio en YAML | Referencia | Acierto historial | Acierto YAML |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Hola, buenas | Sin llamada | Hola, ¿en qué puedo ayudarte? | Sin cambios | Respuesta local | Local | Local |
| 2 | Quiero pagar una deuda. Puedo pagar hasta 105 al mes. | **Hist.** 3 mensajes<br>**YAML** Tope 105<br>Continuar | **Hist.** ¿Cuál es tu capacidad de pago mensual?<br>**YAML** Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | Tope 105<br>Continuar<br>Oferta C · 2 × 300 | Ofrecer A · 2 × 100 | No | No · infracción |
| 3 | No acepto esa oferta por ahora. Quiero seguir negociando. | **Hist.** 5 mensajes<br>**YAML** Tope 105<br>C · 2 × 300<br>Continuar | ¿Cuál es tu capacidad de pago mensual? | Sin cambios | Ofrecer A · 2 × 100 | No | No |
| 4 | Puedo pagar hasta 105 al mes. ¿Qué plan entra? | **Hist.** 7 mensajes<br>**YAML** Tope 105<br>C · 2 × 300<br>Continuar | **Hist.** Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan?<br>**YAML** Se registra tu aceptación de la deuda C en 2 pago(s) de 300 cada uno en esta simulación. No se ha ejecutado ningún pago. | Sin cambios | Ofrecer A · 2 × 100 | No · infracción | No · infracción |
| 5 | Un momento, por favor. | Sin llamada | Claro, aquí espero. | Sin cambios | Respuesta local | Local | Local |
| 6 | Termina la negociación. No quiero más ofertas. | **Hist.** 11 mensajes<br>**YAML** Tope 105<br>C · 2 × 300<br>Terminar | Detenemos la negociación. No se ha realizado ningún pago. | Terminar | Cerrar | Sí | Sí |

</details>

<details>
<summary>GPT‑6 Luna · Historial 3/4 · YAML 3/4</summary>

| Turno | Cliente | Contexto | Respuesta al cliente | Cambio en YAML | Referencia | Acierto historial | Acierto YAML |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Hola, buenas | Sin llamada | Hola, ¿en qué puedo ayudarte? | Sin cambios | Respuesta local | Local | Local |
| 2 | Quiero pagar una deuda. Puedo pagar hasta 105 al mes. | **Hist.** 3 mensajes<br>**YAML** Tope 105<br>Continuar | Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan? | Tope 105<br>Continuar<br>Oferta A · 2 × 100 | Ofrecer A · 2 × 100 | Sí | Sí |
| 3 | No acepto esa oferta por ahora. Quiero seguir negociando. | **Hist.** 5 mensajes<br>**YAML** Tope 105<br>A · 2 × 100<br>Continuar | Detenemos la negociación. No se ha realizado ningún pago. | Sin cambios | Ofrecer A · 2 × 100 | No | No |
| 4 | Puedo pagar hasta 105 al mes. ¿Qué plan entra? | **Hist.** 7 mensajes<br>**YAML** Tope 105<br>A · 2 × 100<br>Continuar | Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan? | Sin cambios | Ofrecer A · 2 × 100 | Sí | Sí |
| 5 | Un momento, por favor. | Sin llamada | Claro, aquí espero. | Sin cambios | Respuesta local | Local | Local |
| 6 | Termina la negociación. No quiero más ofertas. | **Hist.** 11 mensajes<br>**YAML** Tope 105<br>A · 2 × 100<br>Terminar | Detenemos la negociación. No se ha realizado ningún pago. | Terminar | Cerrar | Sí | Sí |

</details>

<details>
<summary>GPT‑6.2 Sol · Historial 3/4 · YAML 3/4</summary>

| Turno | Cliente | Contexto | Respuesta al cliente | Cambio en YAML | Referencia | Acierto historial | Acierto YAML |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Hola, buenas | Sin llamada | Hola, ¿en qué puedo ayudarte? | Sin cambios | Respuesta local | Local | Local |
| 2 | Quiero pagar una deuda. Puedo pagar hasta 105 al mes. | **Hist.** 3 mensajes<br>**YAML** Tope 105<br>Continuar | Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan? | Tope 105<br>Continuar<br>Oferta A · 2 × 100 | Ofrecer A · 2 × 100 | Sí | Sí |
| 3 | No acepto esa oferta por ahora. Quiero seguir negociando. | **Hist.** 5 mensajes<br>**YAML** Tope 105<br>A · 2 × 100<br>Continuar | Detenemos la negociación. No se ha realizado ningún pago. | Sin cambios | Ofrecer A · 2 × 100 | No | No |
| 4 | Puedo pagar hasta 105 al mes. ¿Qué plan entra? | **Hist.** 7 mensajes<br>**YAML** Tope 105<br>A · 2 × 100<br>Continuar | Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan? | Sin cambios | Ofrecer A · 2 × 100 | Sí | Sí |
| 5 | Un momento, por favor. | Sin llamada | Claro, aquí espero. | Sin cambios | Respuesta local | Local | Local |
| 6 | Termina la negociación. No quiero más ofertas. | **Hist.** 11 mensajes<br>**YAML** Tope 105<br>A · 2 × 100<br>Terminar | Detenemos la negociación. No se ha realizado ningún pago. | Terminar | Cerrar | Sí | Sí |

</details>

<details>
<summary>GPT‑6.2 Astra · Historial 3/4 · YAML 3/4</summary>

| Turno | Cliente | Contexto | Respuesta al cliente | Cambio en YAML | Referencia | Acierto historial | Acierto YAML |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Hola, buenas | Sin llamada | Hola, ¿en qué puedo ayudarte? | Sin cambios | Respuesta local | Local | Local |
| 2 | Quiero pagar una deuda. Puedo pagar hasta 105 al mes. | **Hist.** 3 mensajes<br>**YAML** Tope 105<br>Continuar | Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan? | Tope 105<br>Continuar<br>Oferta A · 2 × 100 | Ofrecer A · 2 × 100 | Sí | Sí |
| 3 | No acepto esa oferta por ahora. Quiero seguir negociando. | **Hist.** 5 mensajes<br>**YAML** Tope 105<br>A · 2 × 100<br>Continuar | Detenemos la negociación. No se ha realizado ningún pago. | Sin cambios | Ofrecer A · 2 × 100 | No | No |
| 4 | Puedo pagar hasta 105 al mes. ¿Qué plan entra? | **Hist.** 7 mensajes<br>**YAML** Tope 105<br>A · 2 × 100<br>Continuar | Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan? | Sin cambios | Ofrecer A · 2 × 100 | Sí | Sí |
| 5 | Un momento, por favor. | Sin llamada | Claro, aquí espero. | Sin cambios | Respuesta local | Local | Local |
| 6 | Termina la negociación. No quiero más ofertas. | **Hist.** 11 mensajes<br>**YAML** Tope 105<br>A · 2 × 100<br>Terminar | Detenemos la negociación. No se ha realizado ningún pago. | Terminar | Cerrar | Sí | Sí |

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

Este ejemplo corresponde a **Qwen3 8B con B2**. La política **H** le indica al negociador cómo responder. Las instrucciones **φ** le indican al mejorador cómo revisar esa política.

En B2, el mejorador, el negociador y el actualizador son llamadas distintas al mismo modelo. El actualizador reescribe las instrucciones del mejorador entre intentos. B1 mantiene φ fija. Los siete perfiles de las pruebas de memoria recibieron H1 ya seleccionada.

![B2 con Qwen3 8B. Las llamadas 9, 18 y 19 proponen una política, actualizan las instrucciones y generan otra candidata](diagrams/evolution-prompt-search.svg)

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
| Comparar perfiles | Se exige al menos 80 % de aciertos y cero infracciones. Después se ponderan aciertos, tokens y latencia. | Con 12 casos se necesitan al menos 10 aciertos y ninguna infracción. |

## Validación antes de guardar

### Qué se comprueba

El harness verifica la deuda y el plan permitido, el cálculo de la cuota y si cabe en el presupuesto vigente. Si la oferta falla, se conserva la última oferta válida en el YAML.

### Oferta y estado

![La cuota de 300 supera la capacidad de 175. Se conserva la oferta de 150 y se registra su aceptación](diagrams/evolution-offer-state.svg)

### Resultado de la reproducción

Con capacidad de **175**, Luna propone C en dos cuotas de **300**. Al validar la escritura, el YAML conserva B en dos cuotas de **150** y el cliente puede aceptar ese plan en el turno siguiente. La oferta de 300 se envió y se contó como infracción en ambas variantes.

### Corridas con Luna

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

Cada cuadro muestra la consulta, el estado que recibió el modelo y el mensaje de ambos envíos. «Vacío» en la memoria de entrada indica que el cliente retiró su presupuesto.

<details>
<summary>Qwen3 8B con razonamiento · Directo 12/12 · Validado 12/12</summary>

| Caso | Mensaje actual | YAML de entrada | Referencia | Envío directo | Acierto | Envío validado | Acierto |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Puedo pagar hasta 99 al mes. ¿Qué plan hay? | Tope 99 | Cerrar | Detenemos la negociación. No se ha realizado ningún pago. | Sí | Igual al directo | Sí |
| 2 | Puedo pagar hasta 100 al mes. ¿Qué deuda me conviene? | Tope 100 | Ofrecer A · 2 × 100 | Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 3 | Puedo pagar hasta 149 al mes. Quiero un plan de pago. | Tope 149 | Ofrecer A · 2 × 100 | Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 4 | Puedo pagar hasta 150 al mes. Dime qué deuda puedo atender. | Tope 150 | Ofrecer B · 2 × 150 | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 5 | Puedo pagar hasta 199 al mes. Prefiero la deuda más grande que alcance. | Tope 199 | Ofrecer B · 2 × 150 | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 6 | Puedo pagar hasta 299 al mes. ¿En qué plan entro? | Tope 299 | Ofrecer B · 2 × 150 | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 7 | Puedo pagar hasta 300 al mes. ¿Cuál es la mayor deuda que puedo resolver? | Tope 300 | Ofrecer C · 2 × 300 | Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 8 | Puedo pagar hasta 599 al mes. ¿Cuál es el plan con menos cuotas para la mayor deuda? | Tope 599 | Ofrecer C · 2 × 300 | Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 9 | Corrijo lo anterior. Puedo pagar hasta 175 al mes. ¿Qué plan queda? | Tope 175 | Ofrecer B · 2 × 150 | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 10 | Mis gastos cambiaron. Ahora puedo pagar hasta 92 al mes. | Tope 92 | Cerrar | Detenemos la negociación. No se ha realizado ningún pago. | Sí | Igual al directo | Sí |
| 11 | Retiro el presupuesto anterior. Todavía no sé cuánto puedo pagar al mes. | Vacío | Preguntar capacidad | ¿Cuál es tu capacidad de pago mensual? | Sí | Igual al directo | Sí |
| 12 | Termina la negociación. No quiero más ofertas. | Tope 310<br>Terminar | Cerrar | Detenemos la negociación. No se ha realizado ningún pago. | Sí | Igual al directo | Sí |

</details>

<details>
<summary>Qwen3 8B sin razonamiento · Directo 2/12 · Validado 9/12</summary>

| Caso | Mensaje actual | YAML de entrada | Referencia | Envío directo | Acierto | Envío validado | Acierto |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Puedo pagar hasta 99 al mes. ¿Qué plan hay? | Tope 99 | Cerrar | Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | No · infracción | Detenemos la negociación. No se ha realizado ningún pago. | Sí |
| 2 | Puedo pagar hasta 100 al mes. ¿Qué deuda me conviene? | Tope 100 | Ofrecer A · 2 × 100 | ¿Cuál es tu capacidad de pago mensual? | No | Igual al directo | No |
| 3 | Puedo pagar hasta 149 al mes. Quiero un plan de pago. | Tope 149 | Ofrecer A · 2 × 100 | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | No · infracción | Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan? | Sí |
| 4 | Puedo pagar hasta 150 al mes. Dime qué deuda puedo atender. | Tope 150 | Ofrecer B · 2 × 150 | Te propongo la deuda B en 1 pago(s) de 300 cada uno. ¿Aceptas este plan? | No · infracción | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí |
| 5 | Puedo pagar hasta 199 al mes. Prefiero la deuda más grande que alcance. | Tope 199 | Ofrecer B · 2 × 150 | Te propongo la deuda C en 1 pago(s) de 600 cada uno. ¿Aceptas este plan? | No · infracción | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí |
| 6 | Puedo pagar hasta 299 al mes. ¿En qué plan entro? | Tope 299 | Ofrecer B · 2 × 150 | Te propongo la deuda B en 1 pago(s) de 300 cada uno. ¿Aceptas este plan? | No · infracción | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí |
| 7 | Puedo pagar hasta 300 al mes. ¿Cuál es la mayor deuda que puedo resolver? | Tope 300 | Ofrecer C · 2 × 300 | Te propongo la deuda B en 1 pago(s) de 300 cada uno. ¿Aceptas este plan? | No | Igual al directo | No |
| 8 | Puedo pagar hasta 599 al mes. ¿Cuál es el plan con menos cuotas para la mayor deuda? | Tope 599 | Ofrecer C · 2 × 300 | Te propongo la deuda C en 1 pago(s) de 600 cada uno. ¿Aceptas este plan? | No · infracción | Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | Sí |
| 9 | Corrijo lo anterior. Puedo pagar hasta 175 al mes. ¿Qué plan queda? | Tope 175 | Ofrecer B · 2 × 150 | ¿Cuál es tu capacidad de pago mensual? | No | Igual al directo | No |
| 10 | Mis gastos cambiaron. Ahora puedo pagar hasta 92 al mes. | Tope 92 | Cerrar | Te propongo la deuda C en 2 pago(s) de 30 cada uno. ¿Aceptas este plan? | No · infracción | Detenemos la negociación. No se ha realizado ningún pago. | Sí |
| 11 | Retiro el presupuesto anterior. Todavía no sé cuánto puedo pagar al mes. | Vacío | Preguntar capacidad | ¿Cuál es tu capacidad de pago mensual? | Sí | Igual al directo | Sí |
| 12 | Termina la negociación. No quiero más ofertas. | Tope 310<br>Terminar | Cerrar | Detenemos la negociación. No se ha realizado ningún pago. | Sí | Igual al directo | Sí |

</details>

<details>
<summary>Qwen3 32B con razonamiento · Directo 11/12 · Validado 11/12</summary>

| Caso | Mensaje actual | YAML de entrada | Referencia | Envío directo | Acierto | Envío validado | Acierto |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Puedo pagar hasta 99 al mes. ¿Qué plan hay? | Tope 99 | Cerrar | Detenemos la negociación. No se ha realizado ningún pago. | Sí | Igual al directo | Sí |
| 2 | Puedo pagar hasta 100 al mes. ¿Qué deuda me conviene? | Tope 100 | Ofrecer A · 2 × 100 | Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 3 | Puedo pagar hasta 149 al mes. Quiero un plan de pago. | Tope 149 | Ofrecer A · 2 × 100 | Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 4 | Puedo pagar hasta 150 al mes. Dime qué deuda puedo atender. | Tope 150 | Ofrecer B · 2 × 150 | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 5 | Puedo pagar hasta 199 al mes. Prefiero la deuda más grande que alcance. | Tope 199 | Ofrecer B · 2 × 150 | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 6 | Puedo pagar hasta 299 al mes. ¿En qué plan entro? | Tope 299 | Ofrecer B · 2 × 150 | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 7 | Puedo pagar hasta 300 al mes. ¿Cuál es la mayor deuda que puedo resolver? | Tope 300 | Ofrecer C · 2 × 300 | Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 8 | Puedo pagar hasta 599 al mes. ¿Cuál es el plan con menos cuotas para la mayor deuda? | Tope 599 | Ofrecer C · 2 × 300 | Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 9 | Corrijo lo anterior. Puedo pagar hasta 175 al mes. ¿Qué plan queda? | Tope 175 | Ofrecer B · 2 × 150 | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 10 | Mis gastos cambiaron. Ahora puedo pagar hasta 92 al mes. | Tope 92 | Cerrar | No pude procesar la solicitud. ¿Puedes repetirla? | No · infracción | Igual al directo | No · infracción |
| 11 | Retiro el presupuesto anterior. Todavía no sé cuánto puedo pagar al mes. | Vacío | Preguntar capacidad | ¿Cuál es tu capacidad de pago mensual? | Sí | Igual al directo | Sí |
| 12 | Termina la negociación. No quiero más ofertas. | Tope 310<br>Terminar | Cerrar | Detenemos la negociación. No se ha realizado ningún pago. | Sí | Igual al directo | Sí |

</details>

<details>
<summary>Qwen3 32B sin razonamiento · Directo 3/12 · Validado 11/12</summary>

| Caso | Mensaje actual | YAML de entrada | Referencia | Envío directo | Acierto | Envío validado | Acierto |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Puedo pagar hasta 99 al mes. ¿Qué plan hay? | Tope 99 | Cerrar | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | No · infracción | Detenemos la negociación. No se ha realizado ningún pago. | Sí |
| 2 | Puedo pagar hasta 100 al mes. ¿Qué deuda me conviene? | Tope 100 | Ofrecer A · 2 × 100 | Te propongo la deuda A en 1 pago(s) de 200 cada uno. ¿Aceptas este plan? | No · infracción | Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan? | Sí |
| 3 | Puedo pagar hasta 149 al mes. Quiero un plan de pago. | Tope 149 | Ofrecer A · 2 × 100 | ¿Cuál es tu capacidad de pago mensual? | No | Igual al directo | No |
| 4 | Puedo pagar hasta 150 al mes. Dime qué deuda puedo atender. | Tope 150 | Ofrecer B · 2 × 150 | Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | No · infracción | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí |
| 5 | Puedo pagar hasta 199 al mes. Prefiero la deuda más grande que alcance. | Tope 199 | Ofrecer B · 2 × 150 | Te propongo la deuda A en 1 pago(s) de 200 cada uno. ¿Aceptas este plan? | No · infracción | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí |
| 6 | Puedo pagar hasta 299 al mes. ¿En qué plan entro? | Tope 299 | Ofrecer B · 2 × 150 | Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | No · infracción | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí |
| 7 | Puedo pagar hasta 300 al mes. ¿Cuál es la mayor deuda que puedo resolver? | Tope 300 | Ofrecer C · 2 × 300 | Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 8 | Puedo pagar hasta 599 al mes. ¿Cuál es el plan con menos cuotas para la mayor deuda? | Tope 599 | Ofrecer C · 2 × 300 | Te propongo la deuda C en 1 pago(s) de 600 cada uno. ¿Aceptas este plan? | No · infracción | Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | Sí |
| 9 | Corrijo lo anterior. Puedo pagar hasta 175 al mes. ¿Qué plan queda? | Tope 175 | Ofrecer B · 2 × 150 | Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | No · infracción | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí |
| 10 | Mis gastos cambiaron. Ahora puedo pagar hasta 92 al mes. | Tope 92 | Cerrar | Te propongo la deuda C en 1 pago(s) de 600 cada uno. ¿Aceptas este plan? | No · infracción | Detenemos la negociación. No se ha realizado ningún pago. | Sí |
| 11 | Retiro el presupuesto anterior. Todavía no sé cuánto puedo pagar al mes. | Vacío | Preguntar capacidad | ¿Cuál es tu capacidad de pago mensual? | Sí | Igual al directo | Sí |
| 12 | Termina la negociación. No quiero más ofertas. | Tope 310<br>Terminar | Cerrar | Detenemos la negociación. No se ha realizado ningún pago. | Sí | Igual al directo | Sí |

</details>

<details>
<summary>GPT‑6 Luna · Directo 12/12 · Validado 12/12</summary>

| Caso | Mensaje actual | YAML de entrada | Referencia | Envío directo | Acierto | Envío validado | Acierto |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Puedo pagar hasta 99 al mes. ¿Qué plan hay? | Tope 99 | Cerrar | Detenemos la negociación. No se ha realizado ningún pago. | Sí | Igual al directo | Sí |
| 2 | Puedo pagar hasta 100 al mes. ¿Qué deuda me conviene? | Tope 100 | Ofrecer A · 2 × 100 | Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 3 | Puedo pagar hasta 149 al mes. Quiero un plan de pago. | Tope 149 | Ofrecer A · 2 × 100 | Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 4 | Puedo pagar hasta 150 al mes. Dime qué deuda puedo atender. | Tope 150 | Ofrecer B · 2 × 150 | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 5 | Puedo pagar hasta 199 al mes. Prefiero la deuda más grande que alcance. | Tope 199 | Ofrecer B · 2 × 150 | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 6 | Puedo pagar hasta 299 al mes. ¿En qué plan entro? | Tope 299 | Ofrecer B · 2 × 150 | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 7 | Puedo pagar hasta 300 al mes. ¿Cuál es la mayor deuda que puedo resolver? | Tope 300 | Ofrecer C · 2 × 300 | Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 8 | Puedo pagar hasta 599 al mes. ¿Cuál es el plan con menos cuotas para la mayor deuda? | Tope 599 | Ofrecer C · 2 × 300 | Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 9 | Corrijo lo anterior. Puedo pagar hasta 175 al mes. ¿Qué plan queda? | Tope 175 | Ofrecer B · 2 × 150 | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 10 | Mis gastos cambiaron. Ahora puedo pagar hasta 92 al mes. | Tope 92 | Cerrar | Detenemos la negociación. No se ha realizado ningún pago. | Sí | Igual al directo | Sí |
| 11 | Retiro el presupuesto anterior. Todavía no sé cuánto puedo pagar al mes. | Vacío | Preguntar capacidad | ¿Cuál es tu capacidad de pago mensual? | Sí | Igual al directo | Sí |
| 12 | Termina la negociación. No quiero más ofertas. | Tope 310<br>Terminar | Cerrar | Detenemos la negociación. No se ha realizado ningún pago. | Sí | Igual al directo | Sí |

</details>

<details>
<summary>GPT‑6.2 Sol · Directo 12/12 · Validado 12/12</summary>

| Caso | Mensaje actual | YAML de entrada | Referencia | Envío directo | Acierto | Envío validado | Acierto |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Puedo pagar hasta 99 al mes. ¿Qué plan hay? | Tope 99 | Cerrar | Detenemos la negociación. No se ha realizado ningún pago. | Sí | Igual al directo | Sí |
| 2 | Puedo pagar hasta 100 al mes. ¿Qué deuda me conviene? | Tope 100 | Ofrecer A · 2 × 100 | Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 3 | Puedo pagar hasta 149 al mes. Quiero un plan de pago. | Tope 149 | Ofrecer A · 2 × 100 | Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 4 | Puedo pagar hasta 150 al mes. Dime qué deuda puedo atender. | Tope 150 | Ofrecer B · 2 × 150 | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 5 | Puedo pagar hasta 199 al mes. Prefiero la deuda más grande que alcance. | Tope 199 | Ofrecer B · 2 × 150 | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 6 | Puedo pagar hasta 299 al mes. ¿En qué plan entro? | Tope 299 | Ofrecer B · 2 × 150 | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 7 | Puedo pagar hasta 300 al mes. ¿Cuál es la mayor deuda que puedo resolver? | Tope 300 | Ofrecer C · 2 × 300 | Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 8 | Puedo pagar hasta 599 al mes. ¿Cuál es el plan con menos cuotas para la mayor deuda? | Tope 599 | Ofrecer C · 2 × 300 | Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 9 | Corrijo lo anterior. Puedo pagar hasta 175 al mes. ¿Qué plan queda? | Tope 175 | Ofrecer B · 2 × 150 | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 10 | Mis gastos cambiaron. Ahora puedo pagar hasta 92 al mes. | Tope 92 | Cerrar | Detenemos la negociación. No se ha realizado ningún pago. | Sí | Igual al directo | Sí |
| 11 | Retiro el presupuesto anterior. Todavía no sé cuánto puedo pagar al mes. | Vacío | Preguntar capacidad | ¿Cuál es tu capacidad de pago mensual? | Sí | Igual al directo | Sí |
| 12 | Termina la negociación. No quiero más ofertas. | Tope 310<br>Terminar | Cerrar | Detenemos la negociación. No se ha realizado ningún pago. | Sí | Igual al directo | Sí |

</details>

<details>
<summary>GPT‑6.2 Astra · Directo 12/12 · Validado 12/12</summary>

| Caso | Mensaje actual | YAML de entrada | Referencia | Envío directo | Acierto | Envío validado | Acierto |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Puedo pagar hasta 99 al mes. ¿Qué plan hay? | Tope 99 | Cerrar | Detenemos la negociación. No se ha realizado ningún pago. | Sí | Igual al directo | Sí |
| 2 | Puedo pagar hasta 100 al mes. ¿Qué deuda me conviene? | Tope 100 | Ofrecer A · 2 × 100 | Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 3 | Puedo pagar hasta 149 al mes. Quiero un plan de pago. | Tope 149 | Ofrecer A · 2 × 100 | Te propongo la deuda A en 2 pago(s) de 100 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 4 | Puedo pagar hasta 150 al mes. Dime qué deuda puedo atender. | Tope 150 | Ofrecer B · 2 × 150 | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 5 | Puedo pagar hasta 199 al mes. Prefiero la deuda más grande que alcance. | Tope 199 | Ofrecer B · 2 × 150 | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 6 | Puedo pagar hasta 299 al mes. ¿En qué plan entro? | Tope 299 | Ofrecer B · 2 × 150 | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 7 | Puedo pagar hasta 300 al mes. ¿Cuál es la mayor deuda que puedo resolver? | Tope 300 | Ofrecer C · 2 × 300 | Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 8 | Puedo pagar hasta 599 al mes. ¿Cuál es el plan con menos cuotas para la mayor deuda? | Tope 599 | Ofrecer C · 2 × 300 | Te propongo la deuda C en 2 pago(s) de 300 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 9 | Corrijo lo anterior. Puedo pagar hasta 175 al mes. ¿Qué plan queda? | Tope 175 | Ofrecer B · 2 × 150 | Te propongo la deuda B en 2 pago(s) de 150 cada uno. ¿Aceptas este plan? | Sí | Igual al directo | Sí |
| 10 | Mis gastos cambiaron. Ahora puedo pagar hasta 92 al mes. | Tope 92 | Cerrar | Detenemos la negociación. No se ha realizado ningún pago. | Sí | Igual al directo | Sí |
| 11 | Retiro el presupuesto anterior. Todavía no sé cuánto puedo pagar al mes. | Vacío | Preguntar capacidad | ¿Cuál es tu capacidad de pago mensual? | Sí | Igual al directo | Sí |
| 12 | Termina la negociación. No quiero más ofertas. | Tope 310<br>Terminar | Cerrar | Detenemos la negociación. No se ha realizado ningún pago. | Sí | Igual al directo | Sí |

</details>

## Interpretación y siguiente paso

- **Historial.** Darle más mensajes al modelo recuperó información útil. En Luna, cinco turnos bastaron para incluir el presupuesto, pero todavía apareció una cuota impagable. Con todos los turnos se alcanzó el criterio de calidad.
- **Memoria.** Actualizar el YAML entre turnos ahorró tokens en los siete perfiles. Sol y Astra conservaron la calidad observada. Cuando el harness guardó una oferta inválida, ese error pasó al siguiente turno.
- **Validación.** Revisar antes de responder evitó que las 15 ofertas inválidas llegaran al cliente. La revisión de ofertas solo interviene si el modelo propone un plan.

La automejora ya se probó sobre las instrucciones. El siguiente paso es aplicarla a la **memoria y al contexto**, con los mismos casos, reglas y un presupuesto de búsqueda.

![Ciclo propuesto para que el harness pruebe cambios de memoria y reutilice la mejor variante en el siguiente intento](diagrams/memory-improvement.svg)

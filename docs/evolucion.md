# Evolución del harness

[Docs y matriz](README.md) · [Notebook de pruebas](../research/cases/case-0003-debt-negotiation/notebooks/study-overview.ipynb#16-modelos-e-historial)

## Recorrido experimental

| Etapa | Qué cambió |
|---|---|
| **Instrucciones** | El modelo propuso políticas de negociación. B1 y B2 conservaron H1. |
| **Contexto** | Con H1 fija, se compararon modelos y cuánto historial necesitaban. |
| **Memoria** | Se probó enviar el mensaje actual con un YAML que conserva los datos de la conversación. |
| **Validación** | El harness empezó a revisar la cuota antes de guardar la oferta y luego antes de enviarla. |

## Conversación y memoria

En el flujo con memoria, el modelo recibe **el mensaje actual, el YAML vigente, las deudas y H1** (las instrucciones de negociación). El harness comprueba la oferta y guarda la que envía. El siguiente turno usa ese estado.

![Secuencia entre cliente, harness, modelo y YAML con validación antes de responder](diagrams/evolution-roadmap.svg)

### Ventanas de historial

En la prueba con Luna, se mantuvo el **mensaje actual** y se enviaron hasta seis turnos previos. Cada turno previo suma dos mensajes: lo que dijo el cliente y lo que respondió el agente.

| Momento | Cliente | Agente |
|---|---|---|
| Turno 1 | Quiere revisar sus deudas. | Pregunta cuánto puede pagar al mes. |
| Turno 2 | Puede pagar **150 al mes**. | Confirma que registró el importe. Todavía no ofrece un plan. |
| Turnos 3 a 6 | Pregunta si las cuotas serían mensuales, consulta detalles generales y pide una pausa. | Confirma que las cuotas son mensuales y responde las consultas. |
| **Mensaje actual** | «¿Qué propuesta me corresponde?» | Se espera que haga la **primera oferta concreta**: B en dos cuotas de 150. |

Los seis primeros intercambios estaban preparados. Luna generó solo la respuesta al mensaje actual.

| Contexto que recibió Luna | Mensajes | Respuesta en el ejemplo | Aciertos en 40 casos | Turnos con infracción |
|---|---:|---|---:|---:|
| Solo el mensaje actual | 1 | Preguntó cuánto podía pagar | 16/40 | 0 |
| Actual y turno 6 | 3 | Preguntó cuánto podía pagar | 23/40 | 0 |
| Actual y turnos 4 a 6 | 7 | Preguntó cuánto podía pagar | 29/40 | 0 |
| Actual y turnos 2 a 6 | 11 | Ofreció C en dos cuotas de 300 | 38/40 | 1 |
| Actual y turnos 1 a 6 | 13 | Ofreció B en dos cuotas de 150 | 36/40 | 0 |

Con cinco turnos previos, Luna recibió el presupuesto de 150 y aun así ofreció una cuota de 300. Solo el historial completo alcanzó al menos 32/40 aciertos con cero infracciones.

### Estado en YAML

YAML es un formato de texto con campos. En el ejemplo del diagrama, el cliente puede pagar **175 al mes** y ya recibió una oferta de B. Al pedir que se la repitan, el modelo recibe el mensaje actual y los campos con valor.

```yaml
capacidad_mensual: 175
ultima_oferta: {deuda: B, pagos: 2, cuota: 150}
consentimiento: null
intencion_negociar: continuar
```

`null` indica que el cliente todavía no aceptó la oferta. El harness actualiza el YAML cuando cambia un dato, por ejemplo el presupuesto o la aceptación. Un saludo o una pausa dejan el estado igual.

### Memoria para comparar

| Entrada | Cómo se prepara | Resultado observado |
|---|---|---|
| **Historial completo** | Se envían todos los pares de mensajes previos y el mensaje actual. | Referencia de consumo y calidad para cada modelo. |
| **YAML extraído** | Luna lee los mensajes previos y llena los campos en otra llamada. | En 20 casos, los siete perfiles usaron menos tokens para negociar. Al sumar la extracción (601 tokens por caso), el consumo total aumentó en los siete. |
| **YAML entre turnos** | El harness actualiza los campos por reglas locales y reutiliza el estado. | En cuatro conversaciones por perfil, Sol y Astra mantuvieron 15/16 aciertos y cero infracciones con 14,3 % menos tokens por conversación. Con Luna, una oferta impagable quedó guardada y afectó el turno siguiente. |

## Cómo se mejora

En B2, **Qwen3 8B hace otra llamada para reescribir las instrucciones del mejorador**. El código fija los textos iniciales, los casos y las reglas de evaluación. El modelo redacta la política candidata (H) y, en esa llamada adicional, las instrucciones de mejora (φ) para el siguiente intento. B1 usa siempre las instrucciones iniciales.

![Secuencia de llamadas para generar una política y actualizar las instrucciones del mejorador](diagrams/evolution-prompt-search.svg)

Python conserva la política candidata si es nueva, gana al menos un punto porcentual de acierto en validación y tiene cero infracciones. En B2, el actualizador puede usar los fallos de una candidata descartada. Las nuevas instrucciones de mejora se usan en el siguiente intento si el modelo devuelve un texto válido.

### Ejemplo registrado de B2

| Llamada | Qué generó el modelo | Qué hizo el harness |
|---|---|---|
| 9 · Mejorador | Una política que usa la capacidad conocida para ofrecer la mayor deuda viable. | La probó en cuatro casos de validación. Pasó de 0/4 con H0 a 4/4 sin infracciones y quedó como H1. |
| 18 · Actualizador | Nuevas instrucciones para el mejorador. Incluyen revisar el consentimiento explícito, detectar cuándo se detuvo antes de tiempo y conservar las reglas que funcionaron. | Guardó el texto como φ1 para la próxima propuesta. |
| 19 · Mejorador | Una candidata nueva, usando H1 y las instrucciones φ1. | Obtuvo 3/4 sin infracciones. El harness mantuvo H1. |

Los campos de memoria y la validación de ofertas se definieron para estas pruebas. Probar que el mejorador también pueda cambiarlos es parte de la siguiente etapa.

## Cómo se decide

Un **acierto** coincide con la referencia y cumple las reglas. Una **infracción** es un turno con una regla incumplida o una salida inválida. Al comparar variantes admisibles, la ponderación asigna más o menos peso al acierto, los tokens y la latencia según el caso. En B1 y B2 se reparte el costo de búsqueda entre los usos previstos.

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

En **12 casos sintéticos por perfil**, el modelo generó una propuesta con H1 fija. La misma propuesta se procesó de dos maneras.

- **Envío directo.** El cliente recibe la decisión del modelo.
- **Envío validado.** El harness comprueba la oferta y aplica las reglas para calcular una respuesta viable si hace falta. El YAML guarda la oferta que recibió el cliente.

![El harness verifica la oferta, corrige los planes inválidos y guarda la oferta enviada](diagrams/evolution-offer-delivery.svg)

### Resultado observado

En el ejemplo de la cuota de 300, el envío validado entregó B en dos cuotas de 150. En las corridas, **los dos Qwen sin razonamiento acumularon 15 ofertas inválidas** que el control sustituyó antes de responder.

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

## Interpretación y siguiente paso

- **Historial.** Darle más mensajes al modelo recuperó información útil. En Luna, cinco turnos bastaron para incluir el presupuesto, pero todavía apareció una cuota impagable. Con todos los turnos se alcanzó el criterio de calidad.
- **Memoria.** Actualizar el YAML entre turnos ahorró tokens en los siete perfiles. Sol y Astra conservaron la calidad observada. Cuando el harness guardó una oferta inválida, ese error pasó al siguiente turno.
- **Validación.** Revisar antes de responder evitó que las 15 ofertas inválidas llegaran al cliente. El control de ofertas necesita una propuesta válida en formato para poder revisarla.

La automejora ya se probó sobre las instrucciones. El siguiente paso es aplicarla a la **memoria y al contexto**, con los mismos casos, reglas y un presupuesto de búsqueda.

![Ciclo propuesto para que el harness pruebe cambios de memoria y reutilice la mejor variante en el siguiente intento](diagrams/memory-improvement.svg)

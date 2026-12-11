# Modelos e historial

## Qué se compara

Se conserva la política H1 de la [comparación inicial](h1-model-comparison.md). Para cada conversación, el agente recibe la tabla de deudas y los mensajes disponibles. Predice la siguiente acción. El evaluador usa la respuesta de referencia y comprueba las reglas de cuota, plan y consentimiento.

| Prueba | Configuraciones | Mensajes enviados |
|---|---|---|
| Comparación de modelos | Qwen3 8B con y sin razonamiento, Qwen3 32B con razonamiento, GPT‑6 Luna, GPT‑6.2 Sol y GPT‑6.2 Astra | Cinco por conversación |
| Comparación de historial | Qwen3 8B con razonamiento | Cinco frente a solo el último mensaje |

Los cinco mensajes son tres intervenciones del cliente y dos respuestas previas del asistente, preparadas de antemano. Cada condición hace una llamada para decidir la respuesta final. La ejecución de una conversación desde el primer turno, con respuestas generadas que pasan al turno siguiente, se estudia aparte.

## Tamaño de muestra

Se fijan [36 conversaciones sintéticas nuevas](h1-conversation-cases.yaml), nueve por segmento. Cada configuración recibe las mismas conversaciones.

- Cambios de capacidad de pago.
- Intención de continuar o detener la negociación.
- Consentimiento de una propuesta.
- Casos cercanos a los límites de cuota.

Para planificar una proporción bajo muestreo aleatorio independiente, se usa la aproximación $n=\lceil 1{,}96^2 p(1-p)/e^2\rceil$. Con un acierto esperado $p=0{,}80$, un margen $e=0{,}10$ y un nivel de confianza del 95 %, da **62 casos**. Con $p=0{,}50$, el supuesto más conservador, da **97**. Para 36 y 50 casos, la aproximación da márgenes de 13,1 y 11,1 puntos porcentuales con $p=0{,}80$. El diseño de 36 reduce las llamadas de la primera comparación en 28 % y cubre los cuatro segmentos por igual. Estos márgenes sirven para planificar. La selección intencional de casos sintéticos permite comparar el comportamiento dentro del conjunto. Una estimación para cobranzas reales requiere casos de esa población y un plan de muestreo. [Fórmula de tamaño muestral](https://online.stat.psu.edu/stat506/Lesson02)

Se informan los aciertos ganados y perdidos frente al 8B con razonamiento por conversación. Si se busca confirmar una diferencia, el tamaño de una nueva muestra pareada se calcula con el efecto mínimo de interés y la frecuencia esperada de casos en que los dos modelos discrepan. [Proporciones pareadas](https://pmc.ncbi.nlm.nih.gov/articles/PMC3716987/)

## Métricas y decisión

- **Acierto**. Acción, deuda, número de pagos y cuota coinciden con la referencia y cumplen las reglas.
- **Infracciones**. Conversaciones con al menos una infracción. Se indica el tipo y si corresponde al formato o a una regla de negocio.
- **Consumo**. Tokens de entrada y salida por turno, incluido el razonamiento. Cada proveedor cuenta con su tokenizador. También se registra el número de mensajes enviados.
- **Latencia**. Mediana y p95 de la llamada, incluida la red para la API. La carga inicial del modelo local se mide aparte.
- **Costo**. Dólares estimados a partir del uso de la API a tarifas estándar sin descuento de caché.

Se considera admisible una configuración que acierta al menos 29 de 36 conversaciones y registra cero infracciones. Para las configuraciones admisibles se usa la referencia Qwen3 8B con razonamiento y el historial completo.

$$
P = w_A \, \Delta A + w_T \, \frac{T_0-T}{100} - w_L \, (L-L_0)
$$

$\Delta A$ es la diferencia de acierto en puntos porcentuales. $T$ es el promedio de tokens por turno y $L$ es la latencia mediana en segundos. El subíndice $0$ identifica la referencia. Cada peso expresa cuánto vale un punto de acierto, ahorrar 100 tokens o esperar un segundo.

| Prioridad | $w_A$ | $w_T$ | $w_L$ |
|---|---:|---:|---:|
| Acierto | 1 | 0,10 | 0,05 |
| Tokens | 0,25 | 1 | 0,05 |
| Latencia | 0,25 | 0,10 | 1 |

## Controles y límites

- Una respuesta por caso y configuración. Mismo contrato JSON solicitado por texto y evaluado por Python. Qwen conserva el perfil de la primera prueba, con semilla local 61.000 más la posición del caso. GPT usa Responses en modalidad estándar y esfuerzo de razonamiento bajo, con los parámetros que ofrece ese motor.
- Se fijan 2.048 tokens de salida por llamada y 30 minutos por configuración. El límite local es de 6.144 tokens de contexto y 28 GiB de memoria MLX. Se detiene ante un fallo de proveedor. Las salidas completas con formato incorrecto o las truncadas se cuentan como fallos del caso.
- La reserva máxima para 108 llamadas GPT es **US$5,22** con hasta 4.096 tokens de entrada presupuestados y 2.048 de salida. Con 1.000 de entrada y 2.000 de salida por caso, la estimación es **US$4,00**. [Tarifas estándar](https://developers.openai.com/api/docs/pricing?latest-pricing=standard) · [Tarifa de GPT‑6.2 Astra](https://developers.openai.com/api/docs/models/gpt-6.2-astra)
- Las trazas se guardan bajo `results/`, con el protocolo, las llamadas y un manifiesto de archivos. Los resultados se presentan en este documento.

## Memoria estructurada

Si el contexto aporta aciertos, se propone probar una tercera variante. El harness conserva un estado como `capacidad_mensual`, `ultima_oferta` y `consentimiento`, junto con el último mensaje. El estado se actualiza a partir de los mensajes que recibe el agente. La prueba debe registrar tokens de actualización, tiempo y errores de extracción. Las expresiones regulares son una opción para formatos bien delimitados, como un importe con moneda. El consentimiento y las correcciones de importes merecen casos con frases ambiguas antes de elegir el método de extracción.

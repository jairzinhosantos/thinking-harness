# Evaluación de perfiles en soporte técnico

Se repite la prueba del catálogo con los cuatro guiones de `catalog/scenarios.yaml`. A corresponde a acceso, B a VPN sin alcance, C a correo con cambio de prioridad y D a VPN repetida. Son casos de desarrollo. Cada conversación empieza con la mesa de ayuda vacía.

- Se mantiene el catálogo, el texto de las instrucciones, las reglas, el evaluador y la referencia P1 con historial. No se elige una configuración a partir de los resultados.
- P1 directo, P2 revisión y P3 derivación se cruzan con historial o YAML. Por perfil se califican 72 turnos con modelo y se reproducen 12 por reglas como control.
- Qwen3 8B y 32B de 4 bits, con y sin razonamiento. Temperatura 0,6, top_p 0,95 y top_k 20. La semilla de cada llamada es 82000 + 100 × índice del guion (0 a 3) + 10 × turno (1 a 3) + índice de llamada (0 o 1). Se comparte entre flujos y contextos.
- OpenAI Luna, Sol y Astra con esfuerzo bajo y sin semilla. Solo se envían instrucciones y datos sintéticos. No se escribe en Trello.
- Máximo por perfil de 120 llamadas, 2.048 tokens de salida por llamada, 360.000 tokens totales o tres horas. Para la API se usa el estimador del estudio de cobranzas y reservas de 0,12, 1,25 y 4,75 USD respectivamente. Ante un error de transporte se detiene la ejecución del perfil. No se reintenta una llamada facturada.
- Aciertos finales, aciertos con intervención de Python, coincidencias de la acción propuesta, precisión por acción, turnos con infracciones, conversaciones completas, llamadas, tokens y latencia por turno. Cada flujo debe alcanzar al menos 10 de 12 aciertos, igualar o superar la referencia del mismo perfil y registrar cero infracciones.
- Se registran propuestas, mensajes, estados y uso por llamada. Las trazas del directorio `runs/profiles` se verifican antes de pasar a `catalog/profile-results`. El análisis es descriptivo. Una corrida por configuración no estima la variabilidad entre semillas.

La prueba anterior a temperatura cero se mantiene por separado. Cualquier ensayo de automejora usa registros independientes y no sustituye estas mediciones.

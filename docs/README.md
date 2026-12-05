# Thinking Harness

**Proyecto de Tesis II · Semana 12**

Se estudia si un mejorador adaptable puede construir un flujo que use menos tokens manteniendo la calidad. La primera prueba es en cobranzas simuladas. La segunda busca repetir el resultado en otro harness con el mismo modelo.

| Revisar | Contenido |
|---|---|
| [Matriz de consistencia](academic/README.md#matriz-de-consistencia) | Objetivos, hipótesis y cómo se comprueba cada resultado. |
| [Matriz en PDF](academic/consistency-matrix.pdf) | Una página para revisar el cuadro. |
| [Notebook en GitHub](../research/cases/case-0003-debt-negotiation/notebooks/study-overview.ipynb) | Celdas ejecutadas con decisiones, calidad y consumo del piloto. |
| [Cronograma](academic/README.md#cronograma) | Cuatro hitos desde el protocolo hasta la réplica. |

**Avance.** En el piloto, Qwen3 8B pasó de 3 a 7 aciertos en 8 turnos con ambas estrategias. La mejora adaptable eligió la misma política y gastó 26.113 tokens más durante la búsqueda. La siguiente prueba varía el prompt y una ruta de revisión para ver si el ahorro por turno recupera ese gasto. [Casos y pruebas](../research/cases/case-0003-debt-negotiation/README.md).

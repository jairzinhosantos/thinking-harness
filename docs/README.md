# Thinking Harness

Se busca que un sistema ajuste las instrucciones, la memoria y el flujo de un agente para reducir el consumo de tokens por turno sin perder calidad. Se cuentan los tokens que se usan al buscar una configuración del agente y al responder.

<a id="matriz-de-consistencia"></a><a id="modelo-del-harness"></a><a id="cronograma"></a><a id="segundo-harness"></a><a id="modelado-propuesto"></a><a id="símbolos-y-calidad"></a><a id="ponderación-de-resultados"></a>

## Fundamentos

| Sección | Contenido |
|---|---|
| [Fundamentos del estudio](academic/README.md) | Problema, alcance y ciclo de automejora del agente. |
| [Matriz de consistencia](academic/README.md#matriz-de-consistencia) | Problemas, objetivos e hipótesis. |
| [Variables](academic/README.md#símbolos-y-calidad) | Definición, ejemplo y criterio de calidad. |
| [Modelo del harness](academic/README.md#modelo-del-harness) | Ejecución, evaluación y selección de instrucciones. |
| [Medición](academic/README.md#cómo-se-mide) | Fórmulas de calidad, consumo y latencia. |
| [Cronograma](academic/README.md#cronograma) | Trabajo y entregables por sprint. |

## Casos de uso

| Caso | Decisión del agente | Pruebas |
|---|---|---|
| **[Cobranzas](evolucion.md)** | Proponer una cuota viable y confirmar el acuerdo solo si el cliente acepta. | [Notebook de cobranzas](../research/cases/case-0003-debt-negotiation/notebooks/study-overview.ipynb) |
| **[Soporte técnico](soporte-ti.md)** | Atender solicitudes de acceso y gestionar un incidente sin duplicar el ticket. | [Notebook de soporte técnico](../research/cases/case-0004-technical-support/notebooks/pattern-inventory.ipynb) |

## Comparación por caso

Se usaron los mismos siete perfiles en dos pruebas. Un perfil combina el modelo con su ajuste de razonamiento.

- **Cobranzas.** Se revisó la oferta antes de enviarla en 12 casos independientes. Ambas columnas usan la misma salida del modelo.
- **Soporte.** Se evaluaron cuatro conversaciones de tres turnos. P1 usa una sola llamada. Se probó con el historial completo y con el mensaje actual más una ficha YAML. La última columna cuenta las configuraciones que cumplieron el criterio de calidad.

| Perfil | Oferta directa | Oferta validada | Soporte P1 historial | Soporte P1 YAML | Cumplen en soporte |
| --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 8B con razonamiento | 12/12 | 12/12 | 9/12 | 11/12 | 2/6 |
| Qwen3 8B sin razonamiento | 2/12 | 9/12 | 9/12 | 11/12 | 3/6 |
| Qwen3 32B con razonamiento | 11/12 | 11/12 | 12/12 | 12/12 | 5/6 |
| Qwen3 32B sin razonamiento | 3/12 | 11/12 | 11/12 | 12/12 | 6/6 |
| GPT-6 Luna | 12/12 | 12/12 | 11/12 | 10/12 | 5/6 |
| GPT-6.2 Sol | 12/12 | 12/12 | 12/12 | 12/12 | 6/6 |
| GPT-6.2 Astra | 12/12 | 12/12 | 12/12 | 12/12 | 5/6 |

Los aciertos se comparan dentro de cada caso. En cobranzas se validó el importe de la cuota. En soporte se validaron la operación y el estado del ticket o de la cuenta. Los dos conjuntos tienen reglas y mensajes distintos.

## Soporte por configuración

P1 propone la acción, P2 la revisa cuando se corrige un dato y P3 pregunta o deriva a un especialista. En **negrita** figuran los flujos con al menos 10/12 aciertos, tantos como P1 con historial o más, y cero infracciones en ese perfil.

| Perfil | P1 Historial | P1 YAML | P2 Historial | P2 YAML | P3 Historial | P3 YAML |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 8B con razonamiento | 9/12 | **11/12** | 9/12 | **11/12** | 9/12 | 10/12 |
| Qwen3 8B sin razonamiento | 9/12 | **11/12** | 9/12 | **11/12** | 9/12 | **12/12** |
| Qwen3 32B con razonamiento | **12/12** | **12/12** | **12/12** | **12/12** | **12/12** | 11/12 |
| Qwen3 32B sin razonamiento | **11/12** | **12/12** | **11/12** | **12/12** | **11/12** | **12/12** |
| GPT-6 Luna | **11/12** | 10/12 | **12/12** | **12/12** | **12/12** | **11/12** |
| GPT-6.2 Sol | **12/12** | **12/12** | **12/12** | **12/12** | **12/12** | **12/12** |
| GPT-6.2 Astra | **12/12** | **12/12** | **12/12** | **12/12** | **12/12** | 10/12 |

**32 de 42 configuraciones** cumplieron el criterio de calidad. En Qwen3 32B, P1 con YAML logró 12/12 con y sin razonamiento. Sin razonamiento usó un 29,5 % menos de tokens por turno. En Luna, cambiar el historial por YAML en P1 costó un acierto.

**Automejora con Luna.** En otra prueba, Luna reescribió las instrucciones y propuso P2 con YAML. En 12 turnos nuevos pasó de 10 a 12 aciertos y eliminó la infracción. El consumo subió un 20,6 %. La propuesta quedó fuera por consumo y la base quedó por debajo del requisito de calidad.

**[Revisión de P2 en soporte](soporte-ti.md#114-p1-y-p2-con-el-mismo-prompt).** Con las instrucciones de Luna y la misma memoria YAML, P1 y P2 acertaron 12/12 sin infracciones. P2 revisó dos acciones y confirmó ambas. En la nueva corrida usó 7.788 tokens frente a los 6.503 de P1 (+19,8 %).

<details>
<summary>Prueba anterior · Seis configuraciones en ambos casos con Qwen3 8B</summary>

Se mantuvo **Qwen3 8B sin razonamiento** a temperatura 0. Se probaron tres flujos con dos tipos de contexto. Cada configuración se evaluó con cuatro conversaciones de tres turnos por prueba.

**Aciertos por configuración.** Se cuentan los turnos en que el sistema tomó la decisión correcta y respetó las reglas. La última fila muestra el control sin modelo.

| Flujo | Contexto | Cobranzas | Soporte inicial | Soporte con catálogo |
|---|---|---:|---:|---:|
| P1 · Directo | Historial | 7/12 | 6/12 | 9/12 |
| P1 · Directo | YAML | 10/12 | 4/12 | **11/12** |
| P2 · Revisión | Historial | 7/12 | 6/12 | 9/12 |
| P2 · Revisión | YAML | 10/12 | 4/12 | **11/12** |
| P3 · Derivación | Historial | 7/12 | 10/12 | 9/12 |
| P3 · Derivación | YAML | 9/12 | 10/12 | **12/12** |
| Reglas locales | Sin modelo | **11/12** | **11/12** | **12/12** |

**En negrita** figuran las configuraciones que cumplen los tres requisitos de calidad. Se exigen al menos 10 de 12 aciertos, igualar o superar a P1 con historial y cero turnos con infracción.

- **Cobranzas.** Las seis configuraciones con modelo registraron una infracción cada una.
- **Soporte inicial.** P3 logró 10 aciertos. Registró una infracción con historial y dos con YAML.
- **Soporte con catálogo.** Los tres flujos con YAML cumplieron el criterio. P1 consumió un 6,8 % menos de tokens por turno que P1 con historial. P3 acertó los 12 turnos, uno tras la intervención de Python.

**Resultado.** Ningún flujo con modelo cumplió el criterio en las tres pruebas. Los guiones y las reglas cambian entre columnas. El ahorro se mide dentro de cada prueba.

</details>

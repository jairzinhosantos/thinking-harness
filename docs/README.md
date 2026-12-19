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

Se mantuvo **Qwen3 8B sin razonamiento**. Se probaron tres flujos con dos tipos de contexto. Cada configuración se evaluó con cuatro conversaciones de tres turnos por prueba.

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

**Resultado.** Ningún flujo con modelo cumplió el criterio en las tres pruebas. Los guiones y las reglas cambian entre columnas. El ahorro se mide dentro de cada prueba. Queda evaluar la selección automática e incluir el costo de la búsqueda.

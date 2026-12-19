# Thinking Harness

Se busca que un sistema ajuste las instrucciones, la memoria y el flujo de un agente a partir de un caso de uso y sus reglas. El objetivo es reducir el consumo total de tokens por turno sin perder calidad. Se cuentan los tokens que se usan al buscar la configuración y al responder.

<a id="matriz-de-consistencia"></a><a id="modelo-del-harness"></a><a id="cronograma"></a><a id="segundo-harness"></a><a id="modelado-propuesto"></a><a id="símbolos-y-calidad"></a><a id="ponderación-de-resultados"></a>

**[Fundamentos](academic/README.md)** · [Matriz de consistencia](academic/README.md#matriz-de-consistencia) · [Variables](academic/README.md#símbolos-y-calidad) · [Modelo del harness](academic/README.md#modelo-del-harness) · [Medición](academic/README.md#cómo-se-mide) · [Cronograma](academic/README.md#cronograma)

## Casos de uso

| Caso | Decisión del agente | Pruebas |
|---|---|---|
| **[Cobranzas](evolucion.md)** | Proponer una cuota viable y confirmar el acuerdo solo si el cliente acepta. | [Notebook de cobranzas](../research/cases/case-0003-debt-negotiation/notebooks/study-overview.ipynb) |
| **[Soporte técnico](soporte-ti.md)** | Atender solicitudes de acceso y gestionar un incidente sin duplicar el ticket. | [Notebook de soporte técnico](../research/cases/case-0004-technical-support/notebooks/pattern-inventory.ipynb) |

## Comparación por caso

Se evaluó si el mismo flujo cumple el criterio de calidad al cambiar de caso. Se probaron tres flujos con Qwen3 8B sin razonamiento. **P1** propone una acción directa. **P2** añade una revisión si cambia un dato. **P3** pide información o deriva a un especialista. Cada flujo recibe el historial completo o el mensaje actual con una ficha de datos en YAML.

**Criterio de calidad.** En cada prueba se repitieron cuatro conversaciones de tres turnos. Se requieren al menos 10 de 12 aciertos, igualar o superar a P1 con historial y registrar cero infracciones. Las reglas locales sirven de referencia sin modelo.

![Cada barra muestra los aciertos sobre 12. El número a la derecha indica los turnos con infracción.](../research/cases/case-0004-technical-support/diagrams/pattern-comparison.svg)

| Prueba | Cumplimiento del criterio de calidad | Resultado frente a P1 con historial |
|---|---|---|
| Cobranzas | **No.** Una infracción en cada configuración. | Con YAML, P1 pasó de 7 a 10 aciertos. El agente intentó confirmar un acuerdo sin consentimiento. |
| Soporte inicial | **No.** P3 acertó 10 veces, con una o dos infracciones según el contexto. | Con historial, P3 acertó cuatro turnos más que P1 y consumió más tokens. |
| Soporte con catálogo | **Sí.** Los tres flujos con YAML registraron cero infracciones. | P1 pasó de 9 a 11 aciertos y de 555,9 a 518,3 tokens por turno. P3 acertó los 12 y usó 786,5 tokens por turno. |

**Resultado.** En el catálogo, P1 con YAML ahorró un 6,8 % de tokens por turno y cumplió el criterio. Esa combinación tuvo una infracción en cobranzas. Las reglas locales también resolvieron los 12 turnos del catálogo sin llamar al modelo.

Los guiones y las reglas cambiaron entre pruebas. Se evaluaron configuraciones fijas en el mismo software. Queda comprobar si el mejorador elige el flujo de forma autónoma y si el ahorro se mantiene en un segundo harness al incluir el costo de la búsqueda.

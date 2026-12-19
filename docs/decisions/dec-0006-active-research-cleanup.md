---
id: dec-0006
title: "Limpieza y conservación de evidencia"
status: in-review
revision: 8
created: 2026-10-16
updated: 2026-12-18
---

# Limpieza y conservación de evidencia

Conservar unidades activas y decisiones útiles. Eliminar documentos sustituidos y notas
redundantes sin archivarlos; Git conserva su historia. Mantener toda evidencia de ejecución,
incluidos resultados negativos o incompletos.

| Cambio de 2026-10-16 | Reemplazo o motivo |
|---|---|
| Retirar case-0002 y doc-0006, incluidas traducciones | La dirección de workflow de servicios se sustituye por case-0003, con otro objetivo y evaluación |
| Eliminar notas de bootstrap y migración a inglés | Decisiones dec-0001 a dec-0004 y estándares conservan lo relevante |
| Eliminar lista estática de backlog | Issues y Project mantienen estado e historial |
| Renombrar plan inicial, conservando doc-0002 | [Plan de investigación](../doc-0002-research-plan.md) actualizado |
| Separar protocolo, ejecución y prompt | [std-0002](../standards/std-0002-experiment-versioning.md) |

**IDs reservados:** case-0002 y doc-0006; no reutilizar. Contenido anterior en commit
`5375d204846584d67a29dff287671ea438028571`.

El caso de código y su extensión de participación permanecieron separados. Esta limpieza
no alteró código, entradas, notebooks ni evidencia del caso de negociación. El traslado a
`utils/` fue una decisión posterior. No reinterpretar la prueba inicial v2 como resultados del objetivo v3.
Una reorganización no acepta conclusiones científicas.

## Entrega de semana 12

| Versión anterior | Reemplazo |
|---|---|
| Propuesta doc-0009 en `1c2777c` | [Plan de tesis y matriz](../academic/README.md#matriz-de-consistencia). ID retirado. |
| Guía de semana 8 en Docs | [Caso de cobranzas](../../research/cases/case-0003-debt-negotiation/README.md) y [notebook](../../research/cases/case-0003-debt-negotiation/notebooks/study-overview.ipynb). |
| Avance y calendario duplicados en doc-0002 | [Cronograma académico](../academic/README.md#cronograma) y [resultados del caso](../../research/cases/case-0003-debt-negotiation/README.md#pruebas-ejecutadas). |

El PR #74 incorporó el índice, la transferencia y el protocolo de los PR #71, #72 y #73 en `4121915`. El contenido de `abe7e9a` coincide con el de ese commit. Los resultados históricos conservan sus rutas y registros.

Se verificó que los archivos modificados por #71 (`9660a7d`), #72 (`69a4358`) y #73 (`f39004e`) coinciden con el contenido integrado en `4121915`. La versión de semana 12 del PR #75 ya está en develop (`cc2d824`).

En la versión de la semana 12, la matriz, el modelado y el cronograma se concentraron en el [README de Docs](../README.md). La ruta académica conservó enlaces a las secciones. El PDF de la matriz queda en el historial de Git.

## Guías por caso · 18 de diciembre de 2026

[Docs](../README.md) conserva la entrada y la comparación. Los [fundamentos](../academic/README.md) reúnen la matriz, las variables, las fórmulas y el cronograma. Cada notebook presenta un caso. Los registros de la primera ejecución se mantienen en su ubicación original para conservar las rutas y las huellas del protocolo.

La comparación de aciertos pasa a una matriz de Docs. El seguimiento del ticket se mantiene en Mermaid y la notebook genera los gráficos de consumo y latencia desde los registros. Estas vistas reemplazan las tres figuras generadas por `catalog_figures.py` en `332cdd0`. La precisión por acción se calcula sobre las propuestas guardadas y no modifica la evaluación original.

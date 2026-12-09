# Indice del brain

Derivado de los registros en disco. Se regenera con `memory_index.py`; no se edita a mano.

## architecture

| id | titulo | status | fecha | ruta |
|---|---|---|---|---|
| architecture | Arquitectura | accepted | 2026-12-09 | `architecture/architecture.md` |

## decision

| id | titulo | status | fecha | ruta |
|---|---|---|---|---|
| 0001 | El pipeline de la factory vive en datos (factory.json) | superseded by ADR-0016 | 2026-12-08 | `decision/0001-pipeline-como-dato.md` |
| 0002 | El board y el brain viven dentro del repo (.factory/) | accepted | 2026-12-08 | `decision/0002-board-y-brain-en-el-repo.md` |
| 0003 | Git local: una rama por encargo, un commit por requisito, nunca push | superseded by ADR-0018 | 2026-12-08 | `decision/0003-git-local-una-rama-por-encargo.md` |
| 0004 | Un tipo de cambio por encargo, resuelto desde el brief | accepted | 2026-12-08 | `decision/0004-un-tipo-de-cambio-por-encargo.md` |
| 0005 | La ejecucion va por subagentes y la mergea una persona | superseded by ADR-0018 | 2026-12-08 | `decision/0005-ejecucion-por-subagentes.md` |
| 0006 | El brain tiene tres tipos de registro: decision, learning, architecture | accepted | 2026-12-08 | `decision/0006-el-brain-tiene-tres-tipos.md` |
| 0007 | Toda decision de arquitectura se guarda como ADR, y el validador lo comprueba | superseded by ADR-0008 | 2026-12-08 | `decision/0007-toda-decision-de-arquitectura-se-guarda.md` |
| 0008 | Las decisiones de arquitectura las toma el orquestador, no las etapas | superseded by ADR-0009 | 2026-12-08 | `decision/0008-las-decisiones-de-arquitectura-las-toma-el-orquestador.md` |
| 0009 | Los cambios de arquitectura los decide el humano con el orquestador | accepted | 2026-12-08 | `decision/0009-los-cambios-de-arquitectura-los-decide-el-humano.md` |
| 0010 | No se despacha una etapa sin que el brain describa la arquitectura del repo | accepted | 2026-12-08 | `decision/0010-no-se-despacha-sin-mapa-de-arquitectura.md` |
| 0011 | El brain tiene un solo escritor: el orquestador | accepted | 2026-12-08 | `decision/0011-el-brain-tiene-un-solo-escritor.md` |
| 0012 | Una etapa puede volver a spec: el contrato del encargo es la spec | accepted | 2026-12-08 | `decision/0012-se-puede-volver-a-spec.md` |
| 0013 | Una etapa que necesita una decision bloquea la card y falla el run | accepted | 2026-12-08 | `decision/0013-una-etapa-que-necesita-una-decision-bloquea-la-card.md` |
| 0014 | Las reglas de transicion las aplica el tool, y la regla vive en board.json | accepted | 2026-12-08 | `decision/0014-las-reglas-de-transicion-las-aplica-el-tool.md` |
| 0015 | Cada regla va en el alma de quien debe cumplirla | accepted | 2026-12-09 | `decision/0015-cada-regla-va-en-el-alma-de-quien-debe-cumplirla.md` |
| 0016 | La pipeline vive en pipelines/<id>/, no dentro de la skill | accepted | 2026-12-09 | `decision/0016-la-pipeline-vive-en-pipelines-id.md` |
| 0017 | La revision es un panel: los revisores se eligen despues del build y trabajan en paralelo | accepted | 2026-12-09 | `decision/0017-la-revision-es-un-panel.md` |
| 0018 | La merge es autonoma: el approver autoriza y el orquestador la ejecuta | accepted | 2026-12-09 | `decision/0018-la-merge-es-autonoma.md` |

## learning

| id | titulo | status | fecha | ruta |
|---|---|---|---|---|
| learning-set-content-utf8-de-powershell-51-mete-bom | set-content-utf8-de-powershell-51-mete-bom | accepted | 2026-12-08 | `learning/set-content-utf8-de-powershell-51-mete-bom.md` |
| learning-unittest-escribe-por-stderr-en-powershell-51 | unittest-escribe-por-stderr-en-powershell-51 | accepted | 2026-12-08 | `learning/unittest-escribe-por-stderr-en-powershell-51.md` |

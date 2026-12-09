# AGENTS.md

Este repo es una fabrica, no un producto. No hay nada que "terminar": hay una linea que se ejecuta encargo a encargo.

## Que haces aqui

- Escribes o cambias **skills** (el metodo de cada etapa) y **agents** (quien ejecuta la etapa).
- Cambias `pipelines/<id>/pipeline.json` (la pipeline: etapas, columnas, agentes) y `pipelines/<id>/board.template.json` (las columnas del board).
- Escribes la memoria de la fabrica en el README.

## Las reglas de la fabrica

Estas reglas no son opiniones: son lo que hace que la linea funcione. Si tocas algo, no las rompas.

1. **La persona mergea.** Ni `git merge`, ni `git push`, ni PR remoto. La factory entrega una rama y una ficha; el merge es humano.
2. **Cada etapa escribe solo su artefacto.** El orquestador no escribe specs ni codigo; los subagentes no escriben el artefacto de otro.
3. **El frontmatter es del tool del board.** Ni los agentes ni el orquestador editan `cards/<id>.md` a mano. Para cambiar el estado de una card, el tool.
4. **El board es la memoria del proceso.** Nada de estado en variables, en el prompt o en la cabeza de nadie. Si un artefacto hay que mirar manana, esta en disco. Vive en `<repo>/.factory/board/`, versionado con el codigo: la spec, la revision y la ficha viajan en el PR.
5. **El brain es la memoria del proyecto.** Antes de decidir, consulta `<repo>/.factory/memory/`. Si contradices una decision vigente, no laabes: lo dices. Si descubres algo que el codigo no dice, lo dejas escrito con los scripts.
6. **Sin requisitos inventados.** La spec sale del encargo. Lo que el encargo no dice, va a "Preguntas abiertas", no al codigo.
7. **PASS solo con evidencia.** Una validacion sin ejecucion no es una validacion.
8. **Un bloqueo se reporta.** Un `failed` con motivo vale mas que un apano sin probar. Escalar no es fallar.
9. **La etapa no mueve la card de columna.** Eso es del orquestador, y el orquestador usa el tool del board.
10. **El tipo de cambio manda.** El brief dice `tipo: <tipo>`; el orquestador lo resuelve en `pipeline.json` y se lo pasa a cada etapa con sus secciones, sus skills y sus reglas. Una etapa no se inventa el tipo: si el brief no lo dice, es `feature`; si dice uno que no existe, se para.
11. **Git: una rama por encargo, un commit por requisito, el id de la card en el commit, nunca push.** La politica entera esta en `pipeline.json` (`git`).
12. **La arquitectura ya esta decidida: la usamos.** Un cambio de arquitectura lo decide el **humano con el orquestador** (el orquestador prepara las alternativas, el humano elige, el orquestador escribe el ADR) y se guarda siempre: modulos, contratos publicos, formato de datos, donde vive el estado, dependencias, git/CI, limites del repo. Las etapas aplican y piden; no deciden.
13. **No se despacha nada sin entender la arquitectura.** El brain tiene que describir el repo (mapa vivo); si no, el orquestador lo escribe antes de despachar.
14. **El brain tiene un solo escritor: el orquestador.** Las etapas consultan el brain y dan su informe; el orquestador decide que va ahi y lo escribe.
15. **Una etapa que necesita una decision bloquea la card y falla el run.** No termina en `ok` con una pregunta suelta en el artefacto: el mecanismo es `block --kind needs_decision` + `finish --outcome failed`, y lo resuelve el orquestador con `answer` (ADR-0013).
16. **Las reglas de transicion las aplica el tool.** `board.json` declara las reglas por transicion (por ejemplo: no se pasa de spec a build si la spec declara un ADR que no existe en el brain) y `board.py` las comprueba al mover. Una regla que solo esta en las skills es una regla que depende de la atencion (ADR-0014).
17. **Cada regla va donde la lee el agente que tiene que cumplirla.** El alma de un agente son sus dos ficheros: su definicion (`agents/<rol>.md`, en ingles) y su metodo (`skills/factory-<etapa>/SKILL.md`). Las reglas del brain, del mapa y de la decision humana se dan como ordenes ahi, no como avisos en un documento que se lee una vez (ADR-0015). El README y este fichero los documentan; no los cumplen.

## Como se prueba

De punta a punta, con un encargo de prueba:

1. Crea un board con las columnas de `examples/board.json`.
2. Crea un repo git local de prueba con un test que falle.
3. Crea un encargo en `intake` con `repo: <ruta del repo de prueba>` en el brief.
4. Lanza la skill `factory` sobre ese encargo.
5. Comprueba: hay rama, hay commits, hay `spec.md`, `handoff.md`, `review.md` y `pr.md`, y la card esta en `pr`.
6. Comprueba la regla de las decisiones: el brain describe el repo (mapa de arquitectura), la spec tiene la seccion "Decisiones de arquitectura", cada ADR que declara existe en `.factory/memory/decision/`, y la ficha de la PR los lista.

Si algo de eso falla, el fallo esta en una skill o en un agent. No metas un parche en el board.

## Estilo

- Español, sin adornos. Frases cortas.
- Comentarios y docs en el idioma del repo. Codigo, rutas, comandos y nombres de campo en ingles.
- Los `agents/*.md` van en ingles: son el alma del agente, y se leen en un runtime que no es el repo.
- Nada de dependencias: la factory usa el tool del board y poco mas.

## Donde esta cada cosa

| Que | Donde |
|---|---|
| El ciclo y los briefs | `skills/factory/SKILL.md` |
| La pipeline | `pipelines/software-factory/pipeline.json` |
| El board de la pipeline | `pipelines/software-factory/board.template.json` |
| El metodo de cada etapa | `skills/factory-{spec,build,validate}/SKILL.md` |
| El brain y sus scripts | `skills/factory-memory/SKILL.md`, `skills/factory-memory/scripts/` |
| Quien es cada agente | `agents/*.md` (en ingles) |
| El envoltorio por repo | `<repo>/.factory/{memory,board}/` |
| La instalacion | `install.py` |

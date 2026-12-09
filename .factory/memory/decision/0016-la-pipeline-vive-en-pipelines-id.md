---
type: decision
title: "La pipeline vive en pipelines/<id>/, no dentro de la skill"
id: 0016
date: 2026-12-09
status: accepted
---

## Context and Problem Statement

El pipeline de la factory vivia dentro de la skill que lo orquesta: `skills/factory/factory.json` (etapas, tipos de cambio, politica git) y `skills/factory/board.template.json` (columnas, transiciones, wip, gates).

Eso ata la pipeline a la skill. Si manana hay una segunda pipeline (otra linea de etapas, otro board), no hay donde registrarla: la carpeta de la skill esta ocupada por su metodo. Y la skill tiene que decir "el pipeline esta en mi carpeta", una ruta que solo tiene sentido si hay una sola pipeline.

El tool del board ya es agnostico: no sabe que pipeline se ejecuta, y las columnas son cadenas libres. Lo que falta es el sitio donde la pipeline se registra, para que varias pipelines convivan sin tocar el tool.

## Decision Drivers

- Una pipeline es dato, no codigo (ADR-0001). Ese principio sigue; lo que cambia es el sitio donde se registra: una carpeta, no un fichero suelto dentro de una skill.
- Varias pipelines tienen que poder convivir en el mismo repo.
- Una pipeline no se parte en dos sitios: el flujo y el board van juntos, porque el board es la pipeline en formato de columnas.
- El tool del board no se toca: la pipeline se define por datos, y el board se crea con `--template`.
- La skill que orquesta una pipeline debe poder decir cual es sin hardcodear una ruta dentro de si misma.
- Las skills no enumeran tipos: reciben su tipo ya resuelto (ADR-0001, ADR-0004). La pipeline sigue siendo el unico sitio donde se lee.

## Considered Options

- **Dejar el pipeline dentro de la skill** (`skills/factory/factory.json`). Descartada: solo cabe una pipeline por skill, y la ruta del pipeline queda atada a la carpeta de la skill que lo lee.
- **Un indice que apunta a las pipelines** (`pipelines/index.json` con la ruta de cada una). Descartada: el indice puede desincronizarse del disco, y no evita que cada pipeline viva en un sitio distinto.
- **Una carpeta por pipeline, con su flujo y su board dentro** (`pipelines/<id>/pipeline.json` + `board.template.json`). Elegida.

## Decision Outcome

Elegida la tercera: **el pipeline es dato, y cada pipeline es una carpeta en `pipelines/<id>/`**, con dos ficheros:

- `pipeline.json`: el flujo. Etapas, agentes, skills, artefactos, tipos de cambio, politica git, y la referencia a la plantilla del board.
- `board.template.json`: el board. Columnas, transiciones por clase de actor, wip, gates y columna terminal. Es lo que se pasa a `board.py init --template`.

El orquestador lo lee y lo resuelve en el brief de cada etapa: que secciones tiene la spec, que reglas tiene el build, que skills extra se cargan, que rama y que prefijo de commit se usan. Las skills no enumeran tipos: reciben su tipo ya resuelto.

La pipeline registra su orquestador en `pipeline.json` (`orchestrator_skill`), de modo que el folder es autosuficiente: dice que hace, con quien y con que board.

La skill que orquesta deja de decir "el pipeline esta en mi carpeta" y dice el nombre de la pipeline: `$HOME\.config\opencode\pipelines\software-factory\pipeline.json`. `install.py` instala las pipelines a `<agente>/pipelines/`, junto a las skills y los agents.

El tool del board no cambia: sigue sin saber que pipeline se ejecuta. Lo que cambia es que ahora hay un sitio donde registrar una pipeline nueva, y no hay que tocar codigo ni la skill de otra pipeline para anadirla.

## Consequences

- Bien: anadir una pipeline es una carpeta nueva en `pipelines/`. No toca el tool, ni las skills, ni el codigo.
- Bien: el flujo y el board de una pipeline van juntos, en el mismo sitio. Se leen de un vistazo y no pueden separarse.
- Bien: la pipeline es autosuficiente: su folder dice que hace (`pipeline.json`), con quien (`orchestrator_skill`), y con que board (`board.template.json`).
- Bien: el board se crea igual que antes, con `--template`. La ruta cambia de sitio, no de forma.
- Bien: el principio de ADR-0001 sigue entero: el pipeline es dato, se lee de un vistazo y se puede auditar. Lo que cambia es el sitio donde vive.
- Mal: la skill y la pipeline quedan en carpetas distintas tras instalar. La skill tiene que decir el nombre de la pipeline, no leer un fichero de su propia carpeta.
- Mal: `pipeline.json` y `board.template.json` duplican las columnas (las etapas nombran su columna, el board la define con etiqueta y transiciones). Es el mismo reparto que antes del cambio: el flujo nombra, el board define.
- Mal: `install.py` instala un destino mas. Es una linea por bucle, no una pieza nueva.

Supersedes ADR-0001.

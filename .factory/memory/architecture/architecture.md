---
type: architecture
title: "Arquitectura"
id: architecture
date: 2026-12-09
status: accepted
---

# Mapa de la arquitectura

Estado vivo del repo. Se reescribe en sitio.

## Que es

Una fabrica de software local. No es un producto: es una linea que se ejecuta encargo a encargo. Toma un encargo de un board, lo lleva por spec, build y validate con subagentes, y deja una PR local (rama + ficha) lista para que la mergee una persona.

Todo local: no hay repositorio remoto, y la persona mergea.

## Que hay

- `pipelines/<id>/`: las pipelines. Cada una es una carpeta con su flujo (`pipeline.json`: etapas, agentes, tipos de cambio, politica git) y su board (`board.template.json`: columnas, transiciones, wip, gates). Ahora hay una: `software-factory`.
- `skills/factory/`: el orquestador. `SKILL.md` (el ciclo, los briefs, la politica de las decisiones de arquitectura, las ordenes del orquestador). No contiene la pipeline: la nombra y la lee de `<agente>/pipelines/`.
- `skills/factory-spec/`, `skills/factory-build/`, `skills/factory-validate/`: el metodo de cada etapa. Cada uno produce un artefacto y nada mas.
- `skills/factory-memory/`: el brain. Cuatro scripts (`memory_save.py`, `memory_query.py`, `memory_index.py`, `memory_common.py`) y el metodo de la memoria.
- `agents/`: quien ejecuta cada etapa, en ingles. `orchestrator` (el principal), `spec-writer`, `builder`, `validator`. Son el alma del agente: quien es, que hace, que artefacto da, que no toca.
- `examples/`: un encargo de ejemplo y el board de ejemplo.
- `install.py`: instala skills, agents y pipelines en el home del agente (`~/.config/opencode/`).
- `.factory/memory/`: el brain de este repo. 16 decisiones (3 superadas, con su historia) y este mapa.

## Como encaja

El encargo entra por el board del repo donde se trabaja (`<repo>/.factory/board/`). El orquestador:

1. Lee el encargo (`board context <id>`): que hay que hacer, donde (`repo:`) y de que tipo (`tipo:`).
2. Prepara el envoltorio del repo: brain (`memory_save.py --init`) y board (`board.py init --template`, con la plantilla de la pipeline).
3. Crea la rama `factory/<tipo>/<id>-<slug>` y anota el sha base: el diff se revisa contra ese sha.
4. Entiende la arquitectura (brain: decisiones vigentes + este mapa) y decide con el humano los cambios de arquitectura; escribe los ADR.
5. Mueve la card a la columna de la etapa y despacha un subagente con el brief (el prompt es el unico canal).
6. Lee el artefacto, corrige la sesion del subagente (`board session`) y mueve la card.
7. Escribe la ficha de la PR (`cards/<id>/pr.md`) y para en la columna `pr`.

Las tres etapas son subagentes: `spec-writer` (spec.md), `builder` (handoff.md y el codigo), `validator` (review.md). El unico escritor del frontmatter de las cards es `board.py`, tool global cuya fuente esta en `agent-kanban`.

## Reglas que sigue este repo

- Nada de dependencias: stdlib y el tool del board.
- El pipeline es dato (`pipelines/<id>/pipeline.json`), no codigo: un tipo de cambio nuevo es un bloque en el JSON, y una pipeline nueva es una carpeta (ADR-0001, ADR-0016).
- Los registros del brain los escriben los scripts, nunca a mano. Una decision se valida antes de escribirse (dos opciones minimo, consecuencias en las dos direcciones) y no se edita nunca: se supera con otra.
- La arquitectura ya esta decidida: la usamos. Un cambio de arquitectura lo decide el humano con el orquestador (ADR-0009).
- No se despacha nada sin que el brain describa el repo (ADR-0010). Este fichero es ese mapa.
- Git: una rama por encargo, un commit por requisito, el id de la card en el commit, nunca push.
- El ciclo es lineal, pero se puede volver a spec: el contrato del encargo es la spec (ADR-0012).
- Cada regla va donde la lee el agente que tiene que cumplirla: su definicion (`agents/*.md`, en ingles) o su metodo (`skills/factory-*/SKILL.md`). Este repo los documenta, no los cumplen (ADR-0015).
- Español en la prosa; codigo, rutas, comandos y nombres de campo en ingles. Los `agents/*.md` van en ingles.

## Como se prueba

`python install.py --agent opencode`, y de punta a punta con un encargo de prueba en un repo de prueba (ver `AGENTS.md`).

---
type: decision
title: "El board y el brain viven dentro del repo (.factory/)"
id: 0002
date: 2026-12-08
status: accepted
---

## Context and Problem Statement

La factory produce artefactos que hay que leer al revisar un cambio (spec, revision, ficha de PR), y el proyecto necesita memoria durable (decisiones, aprendizajes) que viaje con su codigo. La pregunta era donde viven el board y el brain.

## Decision Drivers

- Quien lee el PR tiene que ver el por que del cambio, no solo el diff.
- Una sola historia git: nada de repos anidados que alguien tenga que sincronizar.
- La memoria de un proyecto pegada a su codigo, no en un sitio aparte.

## Considered Options

- Board y brain centrales, fuera de todo repo: un unico tablero para todos los proyectos.
- Board en un repo aparte (el de la factory) y brain en el repo de cada proyecto.
- Todo en `<repo>/.factory/`: un board y un brain por repo.

## Decision Outcome

Todo dentro del repo: `<repo>/.factory/memory/` (el brain) y `<repo>/.factory/board/` (cards, events, artefactos). Un repo, un board, un brain. Sin `.git` anidado: el board de un repo se versiona en la historia de ese repo.

## Consequences

- Bien: la spec, la revision y la ficha se versionan con el codigo, y el diff del PR incluye el por que.
- Bien: no hay nada que sincronizar entre repos.
- Bien: clonar un repo te trae su memoria y su historial de encargos.
- Mal: el board pesa en la historia del repo (los eventos son jsonl append-only y crecen sin limite).
- Mal: clonar el repo duplica la memoria; dos copias pueden divergir.

---
type: decision
title: "Git local: una rama por encargo, un commit por requisito, nunca push"
id: 0003
date: 2026-12-08
status: superseded by ADR-0018
---

## Context and Problem Statement

La factory trabaja en local, sin repositorio remoto. Hacen falta tres cosas: revisar el diff de un encargo sin el ruido de otros, poder trazar un encargo en la historia, y que la decision de aprobar un cambio sea de una persona.

## Decision Drivers

- Aislamiento: el diff de un encargo se revisa contra su propia base, no contra la rama principal.
- Trazabilidad: el commit, la card, la spec y la memoria son el mismo hilo.
- Aprobacion humana: nada de lo que hace la factory se integra sin que alguien lo mire.

## Considered Options

- Trabajar en la rama principal con commits sueltos, sin ramas por encargo.
- Un repo o worktree por encargo, para aislarlo del todo.
- Una rama por encargo en el mismo repo, un commit por requisito, sin push.

## Decision Outcome

Rama `factory/<tipo>/<id>-<slug>`, creada desde donde se esta y con el sha base anotado antes de crearla (el diff se revisa contra ese sha, no contra la rama principal). Un commit por requisito, con el prefijo del tipo y el id de la card: `feat(SF-003): ...`. Nunca se hace push: la mergea una persona con `--no-ff`.

## Consequences

- Bien: `git log --grep SF-003` cuenta la historia completa del encargo.
- Bien: el diff de un encargo se ve limpio, aunque el repo tenga otros encargos a medias.
- Bien: nada sale del disco sin que alguien lo apruebe.
- Mal: las ramas se acumulan y hay que borrarlas a mano tras la merge.
- Mal: sin remoto no hay PR de verdad: la PR es la rama mas una ficha, y su valor depende de que la persona la lea.

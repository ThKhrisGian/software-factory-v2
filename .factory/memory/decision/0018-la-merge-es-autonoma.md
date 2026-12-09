---
type: decision
title: "La merge es autonoma: el approver autoriza y el orquestador la ejecuta"
id: 0018
date: 2026-12-09
status: accepted
---

## Context and Problem Statement

ADR-0003 y ADR-0005 dejaron la merge en manos de una persona: la factory entregaba una rama y una ficha, y alguien revisaba y mergeaba. Con el panel de revision (ADR-0017) esa ultima puerta sobra: hay un conjunto de informes, alguien que los evalua, y el trabajo se queda parado en el ultimo paso esperando a que una persona mire una pantalla.

Ademas, la regla de que "solo el humano mueve la columna terminal" mezcla dos cosas distintas: quien **autoriza** y quien **ejecuta**. Con la revision por panel, la autorizacion puede tener criterio propio (todos los hallazgos bloqueantes resueltos, el cambio no afecta al funcionamiento normal de la app) y puede quedar escrita en un artefacto.

## Decision Drivers

- Que la decision de integrar un cambio quede escrita y con su motivo, no en la cabeza de nadie.
- Que quien autoriza y quien ejecuta no sean el mismo: el que autoriza no toca el repo, el que ejecuta no juzga.
- Que la persona siga teniendo una salida: lo que no se puede decidir solo, se le lleva.
- Que la factory no publique nada por su cuenta.

## Considered Options

- Dejar la merge en manos de una persona (lo de ADR-0003): el panel queda en aviso.
- Que mergee el approver: el que autoriza acabaria ejecutando tambien, y el board tendria un agente haciendo dos cosas.
- Que el approver autorice y el orquestador ejecute, con `ESCALATE` como salida a la persona.

## Decision Outcome

Elegido: **el approver autoriza y el orquestador ejecuta**. La merge es autonoma.

- La aprobacion es una **decision**, no un estado del board: vive en `cards/<id>/approval.md`, con una de tres: `APPROVE`, `CHANGES`, `ESCALATE`. No hay columna `approved`.
- `APPROVE`: el orchestrator escribe la ficha de la merge (`cards/<id>/merge.md`), commitea los artefactos del encargo en la rama, y ejecuta `git merge --no-ff <rama>` contra la rama base anotada. Solo el orchestrator llega a la columna terminal.
- `CHANGES`: el encargo vuelve a `build`, el builder arregla los hallazgos y se repite la revision.
- `ESCALATE`: el encargo se para y espera a una persona. Escalar es la salida correcta cuando la duda no se resuelve sola.
- El approver autoriza solo cuando el cambio no afecta al funcionamiento normal de la app y se puede verificar. Si lo afecta y no se puede verificar, escala. Las condiciones estan en `pipeline.json` (`merge_policy`).
- **El push sigue siendo de una persona.** La merge es local; lo que sale del disco lo decide alguien. La rama por encargo, el commit por requisito y el id de la card en el commit (ADR-0003) no cambian.

## Consequences

- Bien: el encargo termina sin intervención, y queda escrito por que se integró: los informes, la decision y la ficha viajan con el codigo.
- Bien: el reparto de poderes es explicito. El board lo hace cumplir: los workers no mueven columnas y la terminal solo la mueve el orquestador.
- Bien: la persona sigue teniendo el control de lo que se publica y de los casos raro.
- Mal: una merge la ejecuta un agente. El repo tiene que estar en un estado que lo aguante (suite verde, rama limpia). El builder y los revisores lo comprueban, pero un error se integra.
- Mal: el criterio de "no afecta al funcionamiento normal de la app" lo aplica el approver, y es un juicio. Los casos dudosos van a `ESCALATE`, pero alguien tiene que leerlos.
- Mal: sin revision humana, la ultima mirada la da un agente. Por eso el push no lo hace la factory.

Supersedes ADR-0003.

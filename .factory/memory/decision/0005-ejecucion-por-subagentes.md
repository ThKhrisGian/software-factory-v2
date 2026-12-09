---
type: decision
title: "La ejecucion va por subagentes y la mergea una persona"
id: 0005
date: 2026-12-08
status: superseded by ADR-0018
---

## Context and Problem Statement

La factory tiene etapas que producen artefactos distintos (spec, handoff, review) y trabajo largo que no cabe en el hilo de quien coordina. Ademas, la aprobacion final tiene que ser de una persona, no del agente.

## Decision Drivers

- Que el hilo del orquestador no se llene de codigo ni de lecturas largas.
- Que cada etapa deje un artefacto en disco, revisable sin leer la conversacion.
- Que exista un unico punto donde una persona aprueba el resultado.

## Considered Options

- Todo en el hilo principal: el orquestador hace la spec, el codigo y la revision.
- Un subagente por etapa, con el prompt como unico canal.
- Subagentes por encargo, sin distinguir etapas.

## Decision Outcome

Un subagente por etapa: `spec-writer`, `builder` y `validator`. El prompt es el unico canal: tipo de cambio, secciones, skills extra, repo, rama, base, artefacto que escribe, brain y protocolo del board. El orquestador no escribe artefactos: mueve la card, despacha, lee y recoge. Al final deja la card en la columna `pr` y para ahi: la mergea una persona.

## Consequences

- Bien: el hilo del orquestador queda corto y legible: un informe por etapa.
- Bien: cada etapa deja un fichero, y el handoff y la revision se pueden releer sin la conversacion.
- Mal: el brief es el unico canal. Si le falta un dato, el subagente no lo tiene y no lo puede preguntar.
- Mal: el subagente no conoce su propio sessionID; el orquestador lo corrige despues con `board session`.
- Mal: mover la card antes de despachar es responsabilidad del orquestador, y se incumplio una vez: quedo registrado en el log.

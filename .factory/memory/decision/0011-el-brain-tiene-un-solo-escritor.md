---
type: decision
title: "El brain tiene un solo escritor: el orquestador"
id: 0011
date: 2026-12-08
status: accepted
---

## Context and Problem Statement

Con la regla de que los cambios de arquitectura los decide el humano con el orquestador (ADR-0009) y la de que no se despacha nada sin que el brain describa el repo (ADR-0010), el unico que sabe que hay que escribir en el brain es el orquestador.

Las etapas, en cambio, son las que mas saben del repo en un momento dado: el build ve el gotcha, el validador ve el defecto con causa raiz, el spec-writer ve la convencion que el repo usa sin decirlo. Si ellas escriben, el brain se llena de registros escritos desde dentro del trabajo, con el criterio de quien esta ahi metido, y el orquestador deja de tener la ultima palabra sobre lo que la factory recuerda.

## Decision Drivers

- Un solo escritor: el brain es el estado del proyecto, y el estado lo escribe quien coordina, no quien trabaja dentro.
- Que el orquestador tenga la ultima palabra sobre lo que entra: lo que no se aprueba, no entra.
- Que las etapas no pierdan lo que saben: no escriben, pero lo reportan con el hecho, como se comprueba y por que importa.

## Considered Options

- Cada etapa escribe lo que aprende (lo que habia hasta ahora). Descartada: el brain deja de ser el estado del proyecto y pasa a ser un cuaderno de cada agente, con el criterio de cada uno.
- El orquestador escribe todo lo que le digan, sin decidir. Descartada: escribe de todo y el brain crece con ruido.
- El orquestador decide y escribe; las etapas consultan y proponen. Elegida.

## Decision Outcome

**El brain tiene un solo escritor: el orquestador.**

- Las etapas (`spec-writer`, `builder`, `validator`) **consultan** el brain antes de decidir, como hasta ahora.
- Cuando descubren algo que merece quedar escrito (un gotcha, un patron del repo, un defecto con causa raiz), lo **proponen en su informe**: el hecho, como se comprueba y por que importa. No escriben ficheros del brain.
- El orquestador **decide si va al brain** y lo escribe con los scripts (`memory_save.py`, `memory_index.py`).
- El orquestador tambien escribe los ADR de los cambios de arquitectura que el humano tome con el, y mantiene el mapa vivo de arquitectura.

## Consequences

- Bien: el brain es el estado del proyecto y su unico escritor es quien coordina: nada se guarda sin que alguien lo haya aprobado.
- Bien: las etapas no pierden lo que saben: lo reportan, y el orquestador lo guarda (o no, con un motivo).
- Bien: el mismo criterio para todo lo que entra: el del orquestador.
- Mal: el orquestador tiene que leer los informes y decidir que entra: un paso mas por encargo.
- Mal: si el orquestador no guarda lo que le proponen, se pierde. Mitigacion: lo propuesto queda en el artefacto de la etapa (spec, handoff, review), que se versiona con el codigo y se ve en el PR.

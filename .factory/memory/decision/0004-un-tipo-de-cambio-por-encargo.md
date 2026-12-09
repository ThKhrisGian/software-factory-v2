---
type: decision
title: "Un tipo de cambio por encargo, resuelto desde el brief"
id: 0004
date: 2026-12-08
status: accepted
---

## Context and Problem Statement

Un encargo de bugfix y uno de refactor necesitan metodos distintos: uno escribe una prueba que falla antes del arreglo, el otro fija invariantes y compara el antes y el despues. Un metodo unico los trata mal a los dos.

## Decision Drivers

- Que el metodo de cada etapa se adapte al tipo de cambio, no al revés.
- Que las skills no repitan la tabla de tipos (se desincroniza).
- Que sea el encargo quien diga que tipo es, y no el agente adivinando.

## Considered Options

- Un metodo unico para todos los encargos, con adaptaciones dentro del texto.
- Que el agente elija el tipo leyendo el encargo.
- Que el brief declare el tipo (`tipo: <tipo>`) y el router lo resuelva en `pipeline.json`.

## Decision Outcome

Siete tipos: `feature`, `bugfix`, `refactor`, `docs`, `deps`, `perf`, `chore`. El brief lleva la linea `tipo: <tipo>`; el orquestador lo resuelve en `pipeline.json` y pasa al subagente las secciones de su spec, las reglas de su build y su validate, las skills extra, la rama y el prefijo de commit. Si el brief no dice tipo, es `feature`. Si dice un tipo que no existe, la factory para y lo dice: no lo inventa.

## Consequences

- Bien: cada encargo recibe el metodo que le corresponde, y el validador sabe que exigir.
- Bien: anadir un metodo no toca las skills: es un bloque mas en el JSON.
- Mal: el brief tiene que acertar el tipo. Si dice `feature` y en realidad es un bugfix, el metodo no encaja.
- Mal: un encargo que mezcla dos tipos se queda corto: se parte en dos encargos, con specs mas pequenas.

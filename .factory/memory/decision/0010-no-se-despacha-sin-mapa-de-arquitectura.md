---
type: decision
title: "No se despacha una etapa sin que el brain describa la arquitectura del repo"
id: 0010
date: 2026-12-08
status: accepted
---

## Context and Problem Statement

Una etapa que no conoce el repo construye a ciegas: inventa modulos que ya existen, rompe convenciones y duplica codigo. El orquestador tampoco siempre sabe como es el repo que tiene delante (es un repo nuevo, o uno que no ha mirado), y el brain es lo unico que dice como son las cosas.

## Decision Drivers

- Que la etapa reciba el contexto del repo sin leerlo entero (ni ella ni el orquestador).
- Que el contexto este escrito, no en la cabeza de nadie: si esta en un fichero, viaja con el codigo, se versiona y se ve en el PR.
- Que el mapa no crezca por entradas: se reescribe entero.

## Considered Options

- Que cada etapa lea el repo. Descartada: cada una lo lee peor y peor, y paga los tokens otra vez.
- Que el orquestador pase el contexto en el prompt del brief. Descartada: el prompt no se versiona ni se consulta; el siguiente encargo no lo ve.
- Un mapa vivo en el brain, escrito y mantenido por el orquestador. Elegida.

## Decision Outcome

El brain tiene un registro vivo `architecture/architecture.md` (tipo `architecture`: se reescribe en sitio, no se versiona por entradas). El orquestador lo lee antes de despachar (`memory_query.py --root "<repo>" --type architecture`) y lo mantiene: lo actualiza al cerrar un encargo que cambia la forma del repo.

**Regla de la factory: no se despacha una etapa sin que el mapa exista y describa el repo.** Si no existe, el orquestador lo escribe primero, leyendo lo justo (la entrada del repo, los modulos, el comando de tests) con `memory_save.py --type architecture`.

Ese mapa es tambien la base de las decisiones de arquitectura: el orquestador prepara las alternativas con el mapa delante, no de memoria.

## Consequences

- Bien: las etapas trabajan con el mapa delante, sin leer el repo entero.
- Bien: el mapa se versiona con el codigo y viaja en el PR: quien lee el cambio ve como es el repo.
- Bien: el mapa es la entrada de las decisiones de arquitectura: decidir con el mapa delante, no de memoria.
- Mal: el mapa se queda viejo si nadie lo actualiza. El orquestador lo actualiza al cerrar cada encargo que cambie la forma del repo.
- Mal: escribirlo por primera vez cuesta una lectura minima del repo. Se paga una vez por repo.
- Mal: el mapa no sustituye al codigo: si miente, las etapas construyen sobre una mentira. Solo el codigo sabe la verdad.

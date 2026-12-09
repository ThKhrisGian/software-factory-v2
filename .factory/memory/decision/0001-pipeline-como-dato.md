---
type: decision
title: "El pipeline de la factory vive en datos (factory.json)"
id: 0001
date: 2026-12-08
status: superseded by ADR-0016
---

## Context and Problem Statement

La factory tiene que servir encargos de siete tipos de cambio, y anadir un tipo nuevo (o cambiar las etapas del ciclo) no puede obligar a reescribir codigo ni skills.

## Decision Drivers

- Agnosticidad: el pipeline tiene que ser dato, no codigo.
- Un solo sitio donde se lee como esta montado el ciclo.
- Las skills describen metodos, no tablas de tipos: si las enumeran, se duplican y se desincronizan.

## Considered Options

- Codigo: una funcion por tipo y por etapa dentro de la tool.
- Skills: cada skill lista los tipos de cambio y sus reglas.
- Datos: un `factory.json` con las etapas, los tipos, la politica git y la memoria.

## Decision Outcome

Datos. `skills/factory/factory.json` es el pipeline. El orquestador lo lee y lo resuelve en el brief de cada etapa: que secciones tiene la spec, que reglas tiene el build, que skills extra se cargan, que rama y que prefijo de commit se usan. Las skills no enumeran tipos: reciben su tipo ya resuelto.

## Consequences

- Bien: un tipo nuevo es un bloque en el JSON, sin tocar codigo ni skills.
- Bien: el pipeline completo se lee de un vistazo y se puede auditar.
- Mal: el JSON se puede desincronizar de las skills, y el fallo aparece en runtime, no antes.
- Mal: cada campo del JSON necesita estar documentado en la skill `factory`, o nadie sabe que significa.

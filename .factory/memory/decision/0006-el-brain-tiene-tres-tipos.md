---
type: decision
title: "El brain tiene tres tipos de registro: decision, learning, architecture"
id: 0006
date: 2026-12-08
status: accepted
---

## Context and Problem Statement

No todo lo que se aprende merece el mismo tratamiento. Una decision no se edita nunca: se sustituye. Un hecho (un gotcha, una trampa del repo) se anota y ya. Y el mapa de arquitectura se reescribe, porque envejece.

## Decision Drivers

- Inmutabilidad de lo decidido, con historia de que se supero y por que.
- Que corregir un hecho no reescriba el pasado.
- Que el mapa de arquitectura no crezca por entradas, sino que se cambie entero.
- Que el brain se escriba con disciplina, no a mano.

## Considered Options

- Un solo tipo de registro: notas libres en markdown.
- Dos tipos: decision y aprendizaje.
- Tres tipos: decision, aprendizaje y arquitectura.

## Decision Outcome

`decision/` (numerado `NNNN-slug.md`, inmutable, se cambia con `--supersedes` y la vieja queda como historia), `learning/` (un hecho por fichero, no se sobrescribe) y `architecture/` (un unico archivo vivo, se reescribe en sitio). El indice es derivado y no se edita a mano. Los scripts (`memory_save.py`, `memory_query.py`, `memory_index.py`) son los unicos que escriben, y validan antes de escribir: una decision sin comparacion (dos opciones minimo) no se guarda.

## Consequences

- Bien: la decision superada queda como historia, con la sustituta apuntada en su `status`.
- Bien: el mapa de arquitectura se actualiza en sitio, sin diffs larguisimos.
- Bien: el indice no se desincroniza, porque se regenera.
- Mal: el mapa vivo de arquitectura no se genera solo: `code-wiki` queda como enganche y, hasta que se use, hay que escribirlo a mano.
- Mal: si el formato de un registro se tuerce, hay que arreglar el script o el registro, no el fichero a mano.

---
type: decision
title: "Una etapa puede volver a spec: el contrato del encargo es la spec"
id: 0012
date: 2026-12-08
status: accepted
---

## Context and Problem Statement

El ciclo de la factory es lineal: intake -> spec -> build -> validate -> pr -> done. Las transiciones validas viven en el `board.json` de cada board, y ninguna permitia volver a una etapa anterior.

En SF-004 (encargo de prueba de punta a punta con las reglas nuevas) el builder reporto un gotcha (un fichero con BOM rompe su primera linea) y no lo decidio, porque las decisiones las toma el orquestador. El orquestador lo decidio y re-despacho el build con un requisito nuevo (S12). Pero S12 no cabia en la spec: la card estaba en `build` y no se podia mover a `spec`. El requisito existia en el codigo, en el handoff y en el brief del validador, pero no en el contrato.

Un requisito que no esta en la spec no lo comprueba el validador: la comprobacion depende de que el brief lo lleve. Eso es una regla que depende de la atencion, no de la regla.

## Decision Drivers

- La spec es el contrato: lo que el validador comprueba sale de ahi, y lo que no esta, no se comprueba.
- Que una decision tomada a mitad del trabajo pueda aterrizar en el contrato sin tener que abrir otra card.
- Que el flujo siga siendo lineal en lo normal: volver atras es la excepcion, no el camino.

## Considered Options

- Dejar la spec como estaba y llevar el requisito en el brief del validador. Descartada: depende de que el orquestador y el validadador lleven el mismo requisito en dos sitios. En SF-004 funciono, por suerte, no por regla.
- Crear una columna nueva para "espera decision". Descartada: anade una columna y una transicion para un caso que cabe en mover la card.
- Permitir volver a `spec` desde `build` y `validate`. Elegida.

## Decision Outcome

El `board.template.json` de la factory y el `board.json` de cada repo admiten volver a `spec`:

- `agent`: `build -> ["validate", "spec"]` y `validate -> ["pr", "spec"]`.
- `human`: `build -> ["validate", "spec", "pr"]` y `validate -> ["pr", "build", "spec"]`.

El orquestador, cuando decide algo a mitad de un build y la spec tiene que reflejarlo, mueve la card a `spec` y re-despacha la spec antes de seguir.

## Consequences

- Bien: la spec vuelve a ser el contrato completo. Un requisito decidido a mitad del build entra en la spec y lo comprueba el validador por la via normal.
- Bien: no hace falta una columna ni una card nueva para un caso que cabe en un movimiento de card.
- Mal: el ciclo ya no es estrictamente lineal, y el orquestador puede re-despachar una etapa sin querer. El riesgo es real: mover la card a `spec` y olvidar re-despachar deja la card parada en `spec` (visible en el dashboard, no silencioso).
- Mal: las transiciones validas crecen. Con tres columnas de ida y dos de vuelta, el board.json tiene mas reglas que leer.

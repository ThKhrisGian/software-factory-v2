---
type: decision
title: "Las reglas de transicion las aplica el tool, y la regla vive en board.json"
id: 0014
date: 2026-12-08
status: accepted
---

## Context and Problem Statement

Las reglas de la factory vivian en prosa: en las skills y en el AGENTS.md. El brain, la spec como contrato, el unico escritor del brain, el mapa obligatorio antes de despachar: todo eso lo cumplia quien leia el prompt.

En SF-003 y SF-004 las reglas se cumplieron, pero cumplidas por atENCION: el builder no escribio en el brain porque se lo dijimos en el brief; la spec declaro los ADR que le dimos. Nada impedia lo contrario: la tool solo sabia de transiciones, wip y clases de actor.

La regla que mas cuesta que se cumpla sola es la del contrato: **no se pasa de spec a build si la spec declara decisiones de arquitectura que no existen en el brain**. Es la que une el contrato con la memoria.

## Decision Drivers

- Que las reglas se ejecuten, no que se lean: la tool tiene que negarse.
- Que la regla siga siendo dato (ADR-0001): el tool no puede saber de la factory, solo de lo que el board declara.
- Que la tool siga siendo generica: sirve para cualquier board, con o sin reglas.

## Considered Options

- Dejar la regla en la spec y que la compruebe el validador al final. Descartada: llega tarde. El trabajo ya esta hecho cuando se detecta, y la deteccion depende de que el validador mire el diff.
- Un script de la factory que el orquestador ejecuta antes de mover la card. Descartada: el orquestador puede no ejecutarlo. Seria prosa con un script alrededor, igual de blando.
- Una regla en board.json que el tool comprueba al mover. Elegida.

## Decision Outcome

`board.json` puede declarar reglas por transicion, y el tool las comprueba antes de mover:

```json
"gates": {
  "spec->build": {
    "type": "adr_links",
    "artifact": "spec.md",
    "section": "Decisiones de arquitectura",
    "ids_in": "../memory/decision"
  }
}
```

El tool implementa un tipo de regla (`adr_links`): el artefacto de la etapa tiene que tener la seccion indicada, y cada id que declare tiene que existir en la carpeta del brain. Si algo falla, el movimiento se niega:

```
SF-005 no puede pasar de spec a build: spec.md declara ADR-0099 y no existe en decision
SF-005 no puede pasar de spec a build: spec.md no tiene la seccion 'Decisiones de arquitectura'
```

La regla vive en el board: cada board decide si la tiene. Los boards de la factory la traen en la plantilla.

## Consequences

- Bien: la regla del contrato es fisica. No se puede pasar de spec a build con una decision de arquitectura que no existe, ni aunque el brief se lo pida a la etapa.
- Bien: la tool sigue siendo generica: implementa un tipo de regla y no sabe de ADRs, de specs ni de factories. La configuracion dice que comprobar.
- Bien: es visible en el sitio donde ocurre: el error sale al mover la card, no en un informe tres etapas despues.
- Mal: el tool crece con un concepto nuevo (las reglas de transicion) y con el primer tipo de regla. Un board con una regla rara no la puede expresses: solo hay un tipo.
- Mal: la regla comprueba que los ADR **existan**, no que sean los que de verdad tocan el cambio. Eso lo sigue mirando el validador (que ademas pregunta si el diff cambia la forma del sistema).
- Mal: los cards con una spec anterior a la regla no pueden pasar de spec a build. En los boards existentes no importa (ya pasaron), pero un encargo viejo al que se quiera devolver a build habria que reescribir su spec o quitar la regla del board.

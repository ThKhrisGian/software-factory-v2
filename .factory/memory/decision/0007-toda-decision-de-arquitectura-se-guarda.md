---
type: decision
title: "Toda decision de arquitectura se guarda como ADR, y el validador lo comprueba"
id: 0007
date: 2026-12-08
status: superseded by ADR-0008
---

## Context and Problem Statement

Cada etapa de la factory decide cosas que el encargo no fijo. El tipo de cambio elige el metodo (ADR-0004), pero el metodo no evita que el build descubra que hay que tocar tres modulos, ni que la spec tenga que elegir un formato de datos. Esas decisiones se perdian: quedaban en el hilo de la conversacion o en un handoff, y el siguiente encargo las volvia a proponer.

## Decision Drivers

- Lo decidido tiene que sobrevivir al encargo y al agente que lo decidio.
- El momento de escribir es el momento de decidir: despues ya no se sabe que alternativas se consideraron.
- Un unico destino, que se consulta antes de decidir.

## Considered Options

- Dejarlo en la conversacion y en el handoff. Descartada: no se consulta y se pierde con el hilo.
- Escribir un ADR al final del encargo, con todo junto. Descartada: para entonces ya no se sabe que alternativas se consideraron.
- Escribir el ADR en el momento de la decision, con el brain como destino. Elegida.

## Decision Outcome

El brain del repo (`<repo>/.factory/memory/`, con los tres tipos de registro de ADR-0006) es el destino de toda decision que el encargo no fijo. La regla de la factory: **toda decision de arquitectura se guarda siempre**, sin mirar lo cara que sea de revertir. La escribe quien decide (spec-writer, builder), antes de terminar su etapa, y la declara en su artefacto, en la seccion "Decisiones de arquitectura".

El validador lo comprueba: la seccion tiene que existir, cada ADR declarado tiene que existir en el brain, y el diff no puede cambiar la forma del sistema sin un ADR que lo cubra.

## Consequences

- Bien: el siguiente encargo consulta el brain antes de decidir y no propone lo ya descartado.
- Bien: una decision superada queda como historia: la vieja se marca `superseded by ADR-xxxx` y no se borra.
- Bien: el cambio de una decision aparece en la ficha de la PR, y la persona lo ve antes de mergear.
- Mal: el limite de la regla es el juicio de quien decide. Los checks comprueban la forma (declarada y existente), no el fondo: eso lo filtran el validador y la persona.
- Mal: sin gate en la tool, un agente que se salta la seccion llega hasta la PR. Se acepta por ahora: el coste de meter un gate en `board.py` no compensa todavia.

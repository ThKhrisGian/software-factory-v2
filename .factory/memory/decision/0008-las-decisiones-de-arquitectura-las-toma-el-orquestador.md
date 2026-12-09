---
type: decision
title: "Las decisiones de arquitectura las toma el orquestador, no las etapas"
id: 0008
date: 2026-12-08
status: superseded by ADR-0009
---

## Context and Problem Statement

ADR-0007 fijo que toda decision de arquitectura se guarda como ADR y que el validador lo comprueba. Pero dejaba abierto **quien la decide**: la regla era "la escribe quien decide", y quien decide era cada etapa por su cuenta.

En SF-003 (un encargo de prueba de punta a punta) el spec-writer escribio ADR-0003 y ADR-0004, y el build aplico las dos sin escribir nada. El riesgo no era teorico: si el build hubiera necesitado una decision que la spec no cubria, la habria tomado el, y el brain tendria dos decisiones que se contradicen sin que nadie lo diga hasta que el validador lee el diff.

## Decision Drivers

- Una sola cabeza decide: el que ve el encargo entero, el brain y la linea.
- Que dos encargos paralelos no se contradigan: si cada etapa decide lo suyo, dos repos pueden decidir cosas incompatibles.
- Que la decision se tome antes de escribir codigo: decidir la arquitectura en pleno build cuesta mas caro que decidirla antes de la spec.

## Considered Options

- Cada etapa decide lo suyo. Descartada: dos etapas pueden contradecirse, y nadie lo ve hasta el diff.
- Que decida la etapa mas informada del momento (la spec para la forma, el build para los detalles). Descartada: la spec no conoce el codigo hasta despues de leerlo, y el build ya ha escrito codigo cuando decide.
- Que decida el orquestador antes de despachar la spec. Elegida.

## Decision Outcome

Las decisiones de arquitectura las toma el **orquestador**, antes de despachar la spec:

1. Lee el brain: decisiones vigentes y mapa vivo de arquitectura.
2. Toma las decisiones que el encargo deja abiertas y escribe sus ADR (`memory_save.py --type decision`).
3. Pasa los ids en el brief: `Decisiones de arquitectura (tomadas por el orquestador): ADR-0003, ADR-0004`.
4. La spec los declara, el build los aplica, el validador los comprueba: que existan en el brain y que el diff no cambie la forma del sistema sin un ADR que lo cubra.

Las etapas **no deciden arquitectura**. Si a una le falta una, la pide ("necesito una decision de arquitectura sobre X"), su outcome es `failed`, y el orquestador la toma, escribe el ADR y la re-despacha en la misma columna.

Esta decision **supera ADR-0007**, que dejaba la escritura en manos de cada etapa.

## Consequences

- Bien: una decision, un autor. Dos encargos paralelos no se contradicen.
- Bien: la decision se toma antes de escribir codigo: cuando el build tropiece con ella, ya esta escrita.
- Bien: las decisiones viajan en el brief, que es el unico canal: el subagente no busca en ningun sitio.
- Mal: el orquestador decide con menos codigo delante que la etapa que habria decidido. Si su decision no encaja con el codigo, hay un viaje de ida y vuelta.
- Mal: el orquestador tiene que leer el brain y el mapa vivo antes de cada encargo, y el mapa vivo se escribe a mano: si esta viejo, decide sobre datos viejos.

Supersedes ADR-0007.

---
type: decision
title: "Los cambios de arquitectura los decide el humano con el orquestador"
id: 0009
date: 2026-12-08
status: accepted
---

## Context and Problem Statement

ADR-0008 dejo las decisiones de arquitectura en manos del orquestador. Follow-through: la arquitectura tecnologica de un repo normalmente ya esta decidida (lenguaje, estructura, forma de probar, donde vive el estado). La factory no elige tecnologia: la usa. Lo que la factory hace frente a un encargo es decidir **cambios**, y un cambio de arquitectura no es del agente: es de quien va a vivir con el.

Ademas, un agente que decide solo decide con la informacion del brief, no con el criterio de quien carga con las consecuencias. Y nadie deja constancia de si hubo acuerdo o casualidad.

## Decision Drivers

- Un cambio de arquitectura compromete a quien lo va a mantener: no lo decide el que lo escribe.
- La decision tiene que quedar escrita con quien la tomo, o dentro de un mes no se sabe si fue acuerdo o suposicion.
- El agente puede preparar mejor las alternativas que el humano (tiene el brain, el codigo y el encargo delante); el humano decide mejor (tiene el criterio y el interes).

## Considered Options

- Decide el orquestador solo (ADR-0008). Descartada: el agente decide con lo que le da el brief, no con el criterio de quien va a vivir con el cambio.
- Decide el humano solo. Descartada: el humano no tiene el mapa del repo delante, y sin propuestas no hay nada que decidir.
- Decide el humano con el orquestador: el orquestador prepara las alternativas, el humano elige. Elegida.

## Decision Outcome

1. **La arquitectura se usa, no se elige.** Si el encargo no pide cambiar la forma del sistema, se aplica lo que ya esta decidido (el brain: decisiones vigentes y arquitectura vigente).
2. **Los cambios los decide el humano con el orquestador.** El orquestador prepara el contexto, las alternativas (dos minimo) y las consecuencias en las dos direcciones; pregunta al humano; el humano decide; el orquestador escribe el ADR que registra la decision tomada, con `--supersedes` si supera una vigente.
3. **Las etapas no deciden arquitectura.** Si a una le falta una decision, la pide; el orquestador la consulta al humano, escribe el ADR y re-despacha en la misma columna.

Esta decision **supera ADR-0008**, que dejaba la decision en el orquestador solo.

## Consequences

- Bien: nadie hereda una decision de arquitectura que no tomo. El ADR deja constar que hubo acuerdo humano.
- Bien: la factory sigue siendo agnostica: decide como trabajar, no con que tecnologia construir.
- Bien: el orquestador hace el trabajo pesado (leer el brain, preparar alternativas, escribir el ADR) y el humano solo decide.
- Mal: el ciclo se detiene a esperar al humano. Es lo pedido: una decision de arquitectura no se toma sola.
- Mal: si el humano no esta disponible, los encargos con cambio de arquitectura se quedan parados. Es preferible a decidir solo y que nadie lo haya pedido.

Supersedes ADR-0008.

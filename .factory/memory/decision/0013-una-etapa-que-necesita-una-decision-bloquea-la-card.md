---
type: decision
title: "Una etapa que necesita una decision bloquea la card y falla el run"
id: 0013
date: 2026-12-08
status: accepted
---

## Context and Problem Statement

Las etapas no deciden arquitectura: si necesitan una decision, se la piden al orquestador (y el humano la toma con el). En SF-004 el builder, al encontrarse con un caso que la spec no cubria (un fichero con BOM rompe su primera linea), **no bloqueo la card**: termino su run con `ok` y dejo la pregunta en el handoff, en prosa.

El board ya tenia el mecanismo de preguntar: `block` (deja la card parada con su pregunta), `inbox` (lo que espera), `answer` (la respuesta desbloquea) y `move` rechaza que un agente mueva una card bloqueada. Ese canal no lo usaba nadie porque ninguna skill lo mencionaba.

Con lo que hizo el builder, el encargo parecio terminado: el run estaba en `ok`, la card se movio a validate, y el orquestador se entero de la pregunta leyendo prosa en el handoff. La regla dependio de que el orquestador leyera y entendiera.

## Decision Drivers

- Que el pipeline tenga **un** canal para preguntar, y que sea el del board.
- Que el estado del encargo se vea en el board, no en la prosa de un artefacto.
- Que el tool imponga la secuencia: sin respuesta, la card no se mueve.

## Considered Options

- Que las etapas pregunten en su informe (lo que hizo el builder). Descartada: el run queda en `ok` y el encargo parece terminado. Depende de que alguien lea la prosa y lo note.
- Que las etapas pregunten en "Preguntas abiertas" del artefacto. Descartada: mismo problema: el artefacto parece completo.
- Que las etapas bloqueen la card y fallen el run. Elegida.

## Decision Outcome

Cuando una etapa necesita una decision que no tiene, **bloquea la card y cierra el run como fallido**:

```
block <id> --kind needs_decision --question "<que decision falta y por que>"
finish <id> --outcome failed --summary "..." --error "necesito una decision sobre X"
```

Y el orquestador:

1. Ve la card en el `inbox`.
2. Decide lo que el encargo deja abierto (con el humano si es arquitectura) y escribe el ADR si toca.
3. Responde con `answer <id> --text "<la decision tomada>"`: la card se desbloquea, y la pregunta y la respuesta quedan en su historial.
4. Re-despacha la etapa en la misma columna.

`move` ya rechaza que un agente mueva una card bloqueada: la secuencia la impone el tool, no la prosa.

## Consequences

- Bien: el encargo bloqueado se ve en el board (dashboard, `inbox`): no hay que leer handoffs para saber que espera.
- Bien: el historial de la card guarda la pregunta y la respuesta: se puede leer por que se paro y que se decidio.
- Bien: "ok" significa "hecho". Si un run esta en `ok`, no queda ninguna pregunta sin responder.
- Mal: una etapa terminada en `failed` no es un fallo del trabajo: es un encargo que espera. Hay que distinguir "fallo" de "espera", y el board lo muestra como bloqueada, no como fallida.
- Mal: el orquestador tiene que mirar el inbox en cada paso del ciclo, o las cards bloqueadas se quedan paradas sin que nadie las atienda.

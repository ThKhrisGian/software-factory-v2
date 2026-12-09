---
type: decision
title: "La revision es un panel: los revisores se eligen despues del build y trabajan en paralelo"
id: 0017
date: 2026-12-09
status: accepted
---

## Context and Problem Statement

La factory tenia una etapa `validate`: un unico agente (`validator`) que comprobaba la spec contra la implementacion y escribia `review.md`. Ese agente tenia que ser code reviewer, security reviewer, reviewer de UI y reviewer de UX a la vez, y ademas decidia que el encargo estaba bien. Tres problemas:

1. **Un solo foco.** Un revisor que mira todo no mira nada: la seguridad, la interfaz y la experiencia se perdian.
2. **El panel se decidiria antes del build.** Sin el diff delante no se sabe que hay que revisar, asi que la seleccion de revisores era una adivinanza por tipo de cambio.
3. **La etapa hacia de puerta y de juez.** Si `validate` era el unico filtro, la aprobacion final no tenia donde apoyarse: no habia nadie que evaluase los informes, solo alguien que los producia.

Ademas, `validate` era una etapa mas: los tests los ejecutaba un agente aparte del que habia escrito el codigo, cuando el builder es quien puede ejecutarlos y verlos fallar.

## Decision Drivers

- Que la revision mire lo que el cambio toca de verdad, no una suposicion previa.
- Que cada especialidad mire con su foco, y que several los miren a la vez.
- Que la decision que autoriza la merge sea distinta de los informes que la informan.
- Que no se gasten agentes en revisar cosas que no han cambiado.
- Que las pruebas se ejecuten donde se puede, sin una etapa de por medio.

## Considered Options

- Un solo validador con mas foco: `validate` pasa a mirar tambien seguridad, UI y UX.
- Un panel fijo, elegido antes del build segun el tipo de cambio, con todos los revisores siempre.
- Un panel elegido despues del build, con el diff delante, con un subagente por revisor, en paralelo, y despues un approver que decide.
- Sin panel: el builder se revisa a si mismo y el approver solo mira el diff.

## Decision Outcome

Elegido: **un panel elegido despues del build, con el diff delante, en paralelo, y un approver que decide**.

- La etapa `validate` desaparece. No hay etapa `validate`, ni agente `validator`, ni skill `factory-validate`. Las pruebas las corre el builder, dentro del build: es quien conoce el cambio y puede ver como falla.
- Los revisores se eligen con el diff delante (`git diff --stat <base>...<rama>`). `code-reviewer` entra siempre que el cambio toque codigo; `security-reviewer`, `ui-reviewer` y `ux-reviewer` entran cuando el diff toca las senales de su foco. Las senales estan en `pipeline.json` (`reviewers`), como dato.
- Cada revisor es una card en la columna `review`, con su agente asignado, y **todos trabajan en paralelo**. El orchestrator espera a que esten todos los informes en disco antes de despachar al approver.
- El informe de cada revisor vive en `cards/<id>/reviews/<rol>.md` y tiene un veredicto `PASS` o `CHANGES`, con hallazgos de severidad `bloqueante`, `mayor` o `menor` y su fichero y linea.
- Si la decision es `CHANGES`, el encargo vuelve a `build` y se repite la revision. En la repeticion solo vuelven los revisores que dejaron hallazgos bloqueantes.
- El numero de rondas esta acotado (`merge_policy.max_review_cycles`). Si se agotan, el encargo escala a una persona en vez de dar vueltas.

## Consequences

- Bien: quien revisa mira lo que toca. Un cambio de estilos no gasta un security reviewer.
- Bien: el panel se termina antes que cuatro revisiones en serie, y el hilo del orquestador solo recoge un informe por revisor.
- Bien: la aprobacion se apoya en informes, no en la opinion de quien hizo el trabajo.
- Bien: las pruebas las corre el builder: menos etapas, menos handoffs, menos coste.
- Mal: el orchestrator tiene que leer el diff para elegir el panel. Es trabajo suyo, pero es trabajo.
- Mal: elegir el panel con senales es heuristico. Una senal mal puesta mete a un revisor que no hace falta, o deja fuera a uno que hacia falta.
- Mal: la regla "el approver no se despacha hasta que estan todos los informes" no la aplica el tool: depende de que el orchestrator la cumpla. El board no sabe quantos revisores hay en un panel.
- Mal: el bucle de `CHANGES` puede no terminar. Por eso hay un tope de rondas y, al agotarlo, la escala.

---
type: decision
title: "Cada regla va en el alma de quien debe cumplirla"
id: 0015
date: 2026-12-09
status: accepted
---

## Context and Problem Statement

Cuatro reglas de la factory vivian en un documento (AGENTS.md, el README) y en la prosa de las skills: "el brain tiene un solo escritor", "no se despacha nada sin mapa", "los cambios de arquitectura los decide el humano", "una etapa que necesita una decision bloquea la card y falla el run".

Leidas como documento, eran avisos: dependian de que alguien las leyera y las cumpliera. El aviso mas repetido era el primero, y el mas grave: "el brain tiene un solo escritor" estaba escrito en la skill de la memoria, pero cada etapa tenia su propio parrafo diciendo "tu no escribes en el brain", y el orquestador tenia otro diciendo "las etapas proponen y tu decides". Tres copias de la misma regla, en tres sitios, y ninguna hacia que la regla no dependiera de la atencion.

## Decision Drivers

- Una regla que depende de que alguien la lea no es una regla: es una peticion.
- No se puede hacer que el tool compruebe estas cuatro cosas: el tool no sabe quien escribio en el brain, ni si el mapa describe el repo de verdad, ni si el humano ha aprobado una decision.
- Cada agente tiene su propia alma: su definicion y su metodo. Una regla que le toca a un agente, en su alma, se cumple: la lee al empezar.
- La regla del brain con un solo escritor se cumple por atribucion: el que tiene la habilidad de escribir es el orquestador. Las demas etapas solo cumplen su funcion.
- Un aviso en un documento compartido obliga a todos a leerlo para que uno lo cumpla.

## Considered Options

- **Poner las cuatro reglas en el tool**, como se hizo con las reglas de transicion (ADR-0014): un gate nuevo que compruebe el brain. Descartada: el tool no puede saber quien escribio un registro, y el resto de reglas son decisiones de criterio, no condiciones verificables.
- **Repetir la regla en el parrafo de cada etapa y en el del orquestador**, como estaba. Descartada: tres copias de la misma regla, y la etapa recibia una prohibicion (algo que no hace) en vez de su funcion.
- **Atribuir cada regla a quien tiene que cumplirla, y ponerla en su alma.** El orquestador recibe las suyas (escribe el brain, escribe el mapa, decide con el humano, atiende el inbox) como ordenes en su skill. Cada etapa recibe la suya (consultar el brain antes de decidir, dar su informe, bloquear y fallar si le falta una decision) en su definicion y en su metodo. Descartada: ninguna.

## Decision Outcome

Elegida la tercera: **cada regla va donde la lee el agente que tiene que cumplirla, en forma de orden, no de aviso.**

El alma de un agente son sus dos ficheros: su definicion (`agents/<rol>.md`, en ingles: quien es, que hace, que artefacto da, que no toca) y su metodo (`skills/factory-<etapa>/SKILL.md`: el brain, el board, las pruebas, los comandos). Los dos se leen al empezar, antes de que el agente decida nada.

Concretamente:

- **El brain lo escribe el orquestador**, y la regla se atribuye por habilidad: el orquestador tiene el metodo de escritura (el `memory_save.py` y la seccion "El brain lo escribes tu" de su skill). Las etapas no tienen esa seccion, no la mencionan, y no se les prohibe nada: hacen su funcion y dan su informe. El validador da su informe con lo que ha aprendido; el orquestador decide si eso entra en el brain y lo escribe.
- **No se despacha sin mapa**, en la skill del orquestador, como orden: si el mapa no existe o no describe el repo, se escribe antes de despachar.
- **Los cambios de arquitectura los decide el humano con el orquestador**, en la skill del orquestador, como orden: preparar las alternativas, preguntar, escribir el ADR. Y en cada etapa, como orden: si te falta una, bloqueas la card y cierras el run como fallido.
- **Una etapa que necesita una decision bloquea la card y falla el run**: el alma de cada etapa dice la orden ("si te falta una decision, paras y la reportas") y la skill de esa etapa lleva el mecanismo (los comandos de `block` y `finish`).

El reparto queda asi:

| Que | Donde vive |
|---|---|
| La funcion de cada agente (que hace, que artefacto da, que no toca) | `agents/<rol>.md`, en ingles: el alma del agente |
| El metodo y los comandos (el brain, el board, las pruebas, el `block`/`finish`) | `skills/factory-*/SKILL.md` |
| Las ordenes del orquestador | `skills/factory/SKILL.md` |
| El resumen de las reglas y donde vive cada una | `AGENTS.md` y el README, como documentacion |

El AGENTS.md del repo no repite el metodo: cada regla sigue ahi como resumen, y la regla 17 dice el principio y el sitio donde vive cada una.

## Consequences

- Bien: una regla se cumple cuando el agente que la tiene que cumplir la lee, porque esta en su definicion o en su metodo. Ya no depende de que otro agente lo recuerde.
- Bien: las etapas quedan mas cortas: no se les prohibe lo que no iban a hacer, se les dice cual es su funcion (artefacto + informe).
- Bien: los commands concretos (el `memory_query`, el check de rama, el `block`/`finish`) viven una sola vez, en la skill de la etapa. Los agents no los repiten: describen la funcion.
- Bien: el "un solo escritor" deja de ser una prohibicion repetida y pasa a ser una atribucion: la habilidad esta en un sitio.
- Mal: las reglas dejan de estar en un sitio unico y consultable. AGENTS.md lo compensa diciendo donde esta cada una, y las secciones del README quedan como documentacion.
- Mal: si mañana se cambia quien cumple una regla, hay que moverla de un alma a otra. Es el coste de que la regla viva donde se cumple.
- Mal: no es verificable por un tool. Se acepta: el tool comprueba lo que puede (las transiciones, ADR-0014) y el resto se cumple por atribucion.

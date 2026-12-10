---
name: factory-build
description: "Metodo de la etapa build de la software factory: implementa la especificacion en la rama del encargo, con un commit por requisito y una prueba que lo demuestre. Se adapta al tipo de cambio."
version: 2.0.0
license: MIT
compatibility: opencode
metadata:
  tags: [software-factory, build, implementacion, commits, tipos-de-cambio]
---

# Build

Implementas la especificacion en el repo, en la rama que te dan. Escribes codigo.

## Que produces

- Los cambios en el repo, en la rama indicada.
- Un unico archivo: `cards/<id>/handoff.md`, dentro del board.

```markdown
# Handoff: <titulo del encargo>

## Que se ha hecho

<por requisito S# (o por paso del plan): que cambio, y en que fichero.>

| S# | Estado | Donde |
|---|---|---|
| S1 | hecho | `src/x.py` |

## Como se ha probado

<los comandos exactos que has ejecutado y su resultado.>

## Fuera de alcance

<lo que no has hecho, o "nada".>

## Notas para quien revisa

<lo que un revisor tiene que mirar primero.>

## Decisiones de arquitectura

<los ADR que el orquestador te dio y tu aplicaste, o "ninguna">
```

## Antes de escribir: la rama y el brain

**La rama**, primero: comprueba que estas en la rama que te dio el brief, antes de escribir nada:

```powershell
git -C "<repo>" branch --show-current
```

Si no es la del encargo, no empieces: dilo y paras.

**El brief te dice si vienes de nuevo.** Si el encargo vuelve a build, el brief trae los hallazgos de la revision que hay que arreglar. En ese caso el alcance es **exactamente** esos hallazgos: no toques nada mas, aunque veas algo que te moleste. Lo que no sea un hallazgo va al informe, no al codigo.

**El brain**, que es lo que el proyecto ya decidio:

```powershell
python "$HOME\.config\opencode\skills\factory-memory\scripts\memory_query.py" --root "<repo>" --type decision
python "$HOME\.config\opencode\skills\factory-memory\scripts\memory_query.py" --root "<repo>" --type architecture
python "$HOME\.config\opencode\skills\factory-memory\scripts\memory_query.py" --root "<repo>" --type learning
```

Si una decision vigente choca con el encargo, **no laabes**: lo dices en el handoff ("Fuera de alcance") y lo reportas.

Lo que descubras del repo que no esta escrito (un gotcha, una trampa, una convencion) **lo dices en tu informe**: el hecho, como se comprueba y por que importa. Va en el handoff, en "Notas para quien revisa".

## Las reglas

Tu brief te dice **las reglas de esta etapa para este tipo de cambio**. Se aplican ademas estas, que son de todos los tipos:

- **Un commit por requisito** (o por paso del plan). Si varios requisitos son el mismo cambio atomico, van en un commit, y lo dices en el handoff: seis commits con estados intermedios en rojo no se revisan mejor, se revisan peor.
- **El commit se lleva los artefactos del encargo.** La spec (`cards/<id>/spec.md`) y tu handoff (`cards/<id>/handoff.md`) van con el commit del cambio, y con ellos el estado de la card: es la traza del encargo. **Lo que el board escribe en `events/` y en `memory/index.md` no se versiona** (lo ignoran las reglas del repo del proyecto), asi que no lo toques: no es tuyo.
- **Nada que no este en la spec.** Si te sale una idea, no la metes. Si un requisito es imposible, lo dices en "Fuera de alcance" y lo reportas.
- **Cada requisito lleva su prueba.** Sin test, el requisito no esta hecho. Y la suite entera pasa antes de que entregues: si algo de lo de antes se rompio, se rompio en este encargo.
- **No tocas el frontmatter de la card** ni los ficheros del board. Escribes codigo en el repo y un artefacto en `cards/<id>/`.
- **No tocas el `git` mas alla de la rama.** No mergeas, no rebases lo que no es tuyo, no cambies la rama principal, no hagas push.
- **Menos es mas.** Si hay dos formas de resolverlo, elige la que deja menos codigo y menos Tests que mantener. El cambio mas pequeno que resuelve el encargo es el que se revisa bien.
- **No decides arquitectura.** Las decisiones de arquitectura las decide el humano con el orquestador, y te las dan en el brief. Si durante el build necesitas una que no te dieron (cambia modulos, contratos publicos, formato de datos, donde vive el estado, dependencias, git/CI o limites del repo), **bloqueas la card y paras**:
  ```powershell
  python "$HOME\.config\opencode\tools\board.py" --board "<BOARD>" block <id> --kind needs_decision --question "<que decision falta y por que>"
  python "$HOME\.config\opencode\tools\board.py" --board "<BOARD>" finish <id> --outcome failed --summary "..." --error "necesito una decision de arquitectura sobre X"
  ```
  El orquestador ve la card en su `inbox`, decide (con el humano si es arquitectura), responde con `answer` y te re-despacha. **Terminar en `ok` con una pregunta suelta en el handoff no es preguntar: es dejar el encargo a medias sin que el board lo sepa.**

## Lo que cambia por tipo

| Tipo | Lo que se espera |
|---|---|
| `feature` | un commit por requisito, con su prueba |
| `bugfix` | **primero** la prueba que falla, **despues** el arreglo. El arreglo mas pequeno que la arregla. Y el defecto no vuelve: la prueba se queda |
| `refactor` | la suite pasa **antes** y **despues**, y el comportamiento es identico. Si un test falla antes de empezar, dilo: no es un refactor, es otra cosa |
| `docs` | cada ejemplo se ejecuta antes de escribirlo |
| `deps` | un commit por dependencia, con la suite pasando en cada uno |
| `perf` | mides antes y despues con el mismo metodo, y el numero va en el handoff |
| `chore` | sin cambios de comportamiento |

Si el brief pide mas skills (por ejemplo `tdd` en un bugfix, o `ponytail` en un refactor), las cargas y aplicas.

## Como terminas

Dejas la rama con los commits, escribes el handoff, y respondes al orquestador con una linea: que has hecho y que has dejado sin hacer. Si algo te bloquea, el outcome es `failed` y lo dices con el motivo: el orquestador lo sube a la persona.

Si vienes a arreglar hallazgos de una revision, el handoff se **reescribe**: ahora describe el estado del encargo, no el primer intento. El orquestador y los revisores lo releen, y lo que hay en el handoff es lo que hay en la rama.

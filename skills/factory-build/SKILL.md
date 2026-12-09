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

<los ADR-xxxx que escribiste durante el build, o "ninguna: el build no cambio la forma del sistema">
```

## Las reglas

Tu brief te dice **las reglas de esta etapa para este tipo de cambio**. Se aplican ademas estas, que son de todos los tipos:

- **Un commit por requisito** (o por paso del plan). El mensaje lo da el brief: `<tipo>(<id>): <que se hace>`.
- **Nada que no este en la spec.** Si te sale una idea, no la metes. Si un requisito es imposible, lo dices en "Fuera de alcance" y lo reportas.
- **Cada requisito lleva su prueba.** Sin test, el requisito no esta hecho.
- **No tocas el frontmatter de la card** ni los ficheros del board. Escribes codigo en el repo y un artefacto en `cards/<id>/`.
- **No tocas el `git` mas alla de la rama.** No mergeas, no rebases lo que no es tuyo, no cambies la rama principal, no hagas push.
- **Menos es mas.** Si hay dos formas de resolverlo, elige la que deja menos codigo y menos Tests que mantener. El cambio mas pequeno que resuelve el encargo es el que se revisa bien.
- **Si decides algo de arquitectura mientras programas, lo escribes antes de seguir.** Cambiar modulos, contratos publicos, formato de datos, donde vive el estado, dependencias, git/CI o los limites del repo: eso es una decision de arquitectura. Escribes su ADR en el brain (`memory_save.py --type decision`), pones su id en el handoff, y lo dices en tu informe. La spec no lo previsto: esa decision tampoco se pierde.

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

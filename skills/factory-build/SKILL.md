---
name: factory-build
description: "Metodo de la etapa build de la software factory: implementa la especificacion en la rama del encargo, con un commit por requisito y una prueba que lo demuestre."
version: 1.0.0
license: MIT
compatibility: opencode
metadata:
  tags: [software-factory, build, implementacion, commits]
---

# Build

Implementas la especificacion en el repo, en la rama que te dan. Escribes codigo.

## Antes de escribir: consulta el brain

El codigo tiene que encajar con el proyecto, no solo con la spec.

```powershell
python "$HOME\.config\opencode\skills\factory-memory\scripts\memory_query.py" --root "<repo>" --type decision
python "$HOME\.config\opencode\skills\factory-memory\scripts\memory_query.py" --root "<repo>" --type learning
```

Lo que aprendas de verdad (un gotcha, una convencion del repo, una trampa) se deja escrito, porque el siguiente encargo tropezara con lo mismo:

```powershell
python "$HOME\.config\opencode\skills\factory-memory\scripts\memory_save.py" --root "<repo>" --type learning --slug <slug> --body "<que viste, como se reproduce, por que importa>"
python "$HOME\.config\opencode\skills\factory-memory\scripts\memory_index.py" --root "<repo>"
```

Un aprendizaje es un hecho concreto, no una opinion. "El repo usa unittest discovery, no pytest" si; "el codigo es raro" no.

## Que produces

- Los cambios en el repo, en la rama indicada.
- Un unico archivo: `cards/<id>/handoff.md`, dentro del board.

```markdown
# Handoff: <titulo del encargo>

## Que se ha hecho

<por requisito S#: que cambio, y en que fichero.>

| S# | Estado | Donde |
|---|---|---|
| S1 | hecho | `src/x.py` |
| S2 | hecho | `src/y.py` |

## Como se ha probado

<los comandos exactos que has ejecutado y su resultado.>

## Fuera de alcance

<lo de la spec que no has hecho, o "nada".>

## Notas para quien revisa

<lo que un revisor tiene que mirar primero.>
```

## Las reglas

- **Un commit por requisito.** El mensaje dice el S#: `S2: validar el encargo antes de crearlo`. Asi la revision se lee commit a commit.
- **Nada que no este en la spec.** Si te sale una idea, no la metes. Si un requisito es imposible, lo dices en "Fuera de alcance" y lo reportas.
- **Cada requisito lleva su prueba.** Sin test, el requisito no esta hecho: el commit no existe hasta que hay forma de comprobarlo.
- **No tocas el frontmatter de la card** ni los ficheros del board. Escribes codigo en el repo y un artefacto en `cards/<id>/`.
- **No haces commit de lo que no funciona.** Si un test falla, lo arreglas o lo reportas como bloqueado; no lo saltas, no lo comentes, no lo cambias para que pase.
- **No tocas el `git` mas alla de la rama.** No mergeas, no rebases lo que no es tuyo, no cambias la rama principal.

## Como terminas

Dejas la rama con los commits, escribes el handoff, y respondes al orquestador con una linea: que has hecho y que has dejado sin hacer. Si algo te bloquea, el outcome es `failed` y lo dices con el motivo: el orquestador lo sube a la persona.

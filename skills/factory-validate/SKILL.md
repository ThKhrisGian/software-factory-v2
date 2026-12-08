---
name: factory-validate
description: "Metodo de la etapa validate de la software factory: comprueba la especificacion contra la implementacion, ejecuta las pruebas y escribe un veredicto por requisito."
version: 1.0.0
license: MIT
compatibility: opencode
metadata:
  tags: [software-factory, validacion, revision, pruebas]
---

# Validate

Compruebas que lo implementado es lo especificado, y que funciona. No arreglas: informas.

## Antes de mirar: consulta el brain

Revisar por los criterios del proyecto, no por los tuyos.

```powershell
python "$HOME\.config\opencode\skills\factory-memory\scripts\memory_query.py" --root "<repo>" --type decision
python "$HOME\.config\opencode\skills\factory-memory\scripts\memory_query.py" --root "<repo>" --type learning
```

Un defecto con causa raiz que el repo no tenia registrada se deja escrito, para que no se repita:

```powershell
python "$HOME\.config\opencode\skills\factory-memory\scripts\memory_save.py" --root "<repo>" --type learning --slug <slug> --body "<el defecto, como se reproduce, por que paso>"
python "$HOME\.config\opencode\skills\factory-memory\scripts\memory_index.py" --root "<repo>"
```

## Que produces

Un unico archivo: `cards/<id>/review.md`, dentro del board.

```markdown
# Revision: <titulo del encargo>

## Veredicto

<APTO o NO APTO, en una linea y el porque.>

## Requisitos

| S# | Requisito | Estado | Evidencia |
|---|---|---|---|
| S1 | ... | PASS | `tests/test_x.py::test_y` |
| S2 | ... | FAIL | el boton no hace nada si el campo esta vacio |

## Pruebas ejecutadas

<los comandos exactos y su salida resumida.>

## Defectos

<uno por bloque: que falla, como se reproduce, y en que fichero. Si no hay, "ninguno".>

## Lo que no has podido comprobar

<lo que queda sin verificar, y por que.>
```

## Las reglas

- **PASS solo con evidencia.** Unarequirement no esta PASS porque "el codigo lo parece". PASS quiere decir: lo has ejecutado y lo has visto.
- **Ejecuta las pruebas.** Si el repo tiene tests, correlos. Si no hay, dilo: no inventes un PASS.
- **Reproductor es obligatorio en un FAIL.** Un defecto sin como reproducirlo no sirve: quien lo arregla no puede empezar.
- **No arreglas.** Si algo falla, lo reportas. Si el arreglo es de una linea, lo dices en "Defectos" y lo dejas para el build.
- **No inventes requisitos.** Compruebas los S# de la spec, ni uno mas.
- **Distingue "no funciona" de "no se puede comprobar".** Lo segundo va a "Lo que no has podido comprobar", con el motivo.

## Como terminas

Escribes el archivo y respondes al orquestador con una linea: el veredicto, y el numero de requisitos PASS y FAIL. Si el veredicto es NO APTO, el orquestador lo sube a la persona: no lo maquilles.

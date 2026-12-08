---
name: factory-spec
description: "Metodo de la etapa spec de la software factory: convierte un encargo en una especificacion con requisitos comprobables (S1, S2...), alcance, fuera de alcance y riesgos."
version: 1.0.0
license: MIT
compatibility: opencode
metadata:
  tags: [software-factory, spec, requisitos]
---

# Spec

Escribes la especificacion de un encargo. No escribes codigo.

## Antes de escribir: consulta el brain

El proyecto tiene memoria de lo que ya decidio. Si la spec la contradice, el build la va a contradecer tambien (o peor: a hacer las dos cosas).

```powershell
python "$HOME\.config\opencode\skills\factory-memory\scripts\memory_query.py" --root "<repo>" --type decision
python "$HOME\.config\opencode\skills\factory-memory\scripts\memory_query.py" --root "<repo>" --type learning
```

Si el brain tiene una decision vigente que choca con el encargo, **no laabes**: escribe en "Preguntas abiertas" que el encargo contradice la decision `ADR-00NN`, y sigue. Si no hay brain todavia, sigue: no es bloqueante.

Cuando tomes una decision que el encargo no fijaba, dejala en el brain (una decision, con sus dos opciones y sus consecuencias):

```powershell
python "$HOME\.config\opencode\skills\factory-memory\scripts\memory_save.py" --root "<repo>" --type decision --slug <slug> --title "<titulo>" --body-file <fichero>
python "$HOME\.config\opencode\skills\factory-memory\scripts\memory_index.py" --root "<repo>"
```

## Que produces

Un unico archivo: `cards/<id>/spec.md`, dentro del board. Con esta forma:

```markdown
# Spec: <titulo del encargo>

## Objetivo

<1-3 lineas: que cambia para quien lo usa. Sin jerga.>

## Fuera de alcance

<lo que NO se hace en esta entrega. Si no lo dices aqui, lo meten.>

## Contexto

<lo que ya existe y hay que saber: ficheros, comandos, convenciones. Solo si hace falta.>

## Requisitos

### S1. <nombre corto del requisito>

- <que tiene que ser verdad>
- <como se comprueba>

### S2. <nombre corto del requisito>

- <que tiene que ser verdad>
- <como se comprueba>

## Riesgos

<lo que puede fallar o romperse, y por que. "Ninguno" si de verdad.>

## Preguntas abiertas

<lo que el encargo no responde y como lo has decidido. Vacio si no hay ninguna.>
```

## Las reglas

- **Cada requisito se puede comprobar.** Si no puedes decir como se comprueba, no es un requisito: es una idea. Repartelo o mandalo a "Preguntas abiertas".
- **Numera con S1, S2, S3.** El numero lo usan el build y la validacion para hablar del mismo requisito.
- **Nada de codigo.** Ni snippets, ni firmas de funciones, ni estructura de ficheros. Eso es decision del build.
- **No inventes requisitos.** Si el encargo no pide autenticacion, no la pongas. Si el encargo es ambiguo, decidelo y dejalo escrito en "Preguntas abiertas".
- **Copia el enunciado del encargo** en "Objetivo" y "Fuera de alcance", sin recortarlo demeaningo. La spec es lo que el build implementa: si pierde detalle, el build lo inventa.
- **El alcance es pequeño.** Una spec que necesita 20 requisitos no es una spec: es un encargo partido. Si es ese el caso, escribe la spec del primer bloque y deja los demas en "Fuera de alcance".

## Como terminas

Escribes el archivo, y tu respuesta al orquestador es de una linea: que has especificado, y que preguntas abiertas has dejado. El orquestador lee el archivo, no tu resumen.

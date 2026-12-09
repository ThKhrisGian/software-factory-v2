---
name: factory-spec
description: "Metodo de la etapa spec de la software factory: convierte un encargo en una especificacion con requisitos comprobables (S1, S2...), adaptada al tipo de cambio (feature, bugfix, refactor...)."
version: 2.0.0
license: MIT
compatibility: opencode
metadata:
  tags: [software-factory, spec, requisitos, tipos-de-cambio]
---

# Spec

Escribes la especificacion de un encargo. No escribes codigo.

## Que produces

Un unico archivo: `cards/<id>/spec.md`, dentro del board.

**Las secciones son las que te dice el brief**, porque dependen del tipo de cambio (feature, bugfix, refactor, docs, deps, perf...). Tu brief las lleva. La forma de cada una:

| Seccion | Que va dentro |
|---|---|
| Objetivo | que cambia para quien lo usa, en 1-3 lineas |
| Fuera de alcance | lo que NO se hace en esta entrega |
| Contexto | lo que ya existe y hay que saber: modulos, ficheros, comandos |
| Requisitos | numerados `S1`, `S2`..., cada uno con como se comprueba |
| Diseno | como va a quedar (solo si el brief lo pide) |
| Sintoma / Reproduccion | que falla y como se reproduce (bugfix) |
| Causa raiz | por que falla, no "que falla" |
| Correccion | que se va a cambiar |
| Prueba de regresion | el test que fallaba antes del arreglo |
| Estado actual / Estado deseado | el antes y el despues (refactor) |
| Invariantes | lo que no puede cambiar |
| Plan de pasos | los pasos del refactor, en orden |
| Riesgos | lo que puede romperse |
| Preguntas abiertas | lo que el encargo no responde y como lo has decidido |

Y una seccion fija, la lleva siempre: **Decisiones de arquitectura**.

## Antes de escribir: el brain y el codigo

**El brain**, que es lo que el proyecto ya decidio:

```powershell
python "$HOME\.config\opencode\skills\factory-memory\scripts\memory_query.py" --root "<repo>" --type decision
python "$HOME\.config\opencode\skills\factory-memory\scripts\memory_query.py" --root "<repo>" --type learning
```

Si hay una decision vigente que choca con el encargo, **no laabes**: escribelo en "Preguntas abiertas" y sigue.

**El codigo**, pero solo lo justo. Una spec que no sabe donde vive el cambio se inventa la estructura:

1. La entrada del repo (README, `pyproject.toml`, `package.json`, el fichero principal).
2. Los modulos o carpetas que el encargo toca, y el fichero mas parecido a lo que hay que cambiar.
3. Como se prueba en este repo (el comando de tests).

No leas el repo entero. Si el mapa del brain esta al dia, el brain te dice lo mismo por menos tokens.

## Las reglas

- **Cada requisito se puede comprobar.** Si no dices como se comprueba, no es un requisito: es una idea. Repartelo o mandalo a "Preguntas abiertas".
- **Numera con S1, S2, S3.** El numero lo usan el build y la validacion para hablar del mismo requisito.
- **Nada de codigo.** Ni snippets, ni firmas, ni estructura de ficheros. Eso es decision del build.
- **No inventes requisitos.** Si el encargo no pide autenticacion, no la pongas. Lo que no esta en el encargo va a "Preguntas abiertas", con tu decision.
- **Copia el enunciado** en "Objetivo" y "Fuera de alcance", sin recortarlo demeaningo. La spec es lo que el build implementa: si pierde detalle, el build lo inventa.
- **El alcance es pequeño.** Una spec que necesita 20 requisitos no es una spec: es un encargo partido. Escribe la spec del primer bloque y deja los demas fuera de alcance.
- **En un bugfix, la causa raiz va primero.** Un arreglo sin causa raiz es un parche: vuelve el defecto con otro nombre.

Cuando tomes una decision que el encargo no fijaba, dejala en el brain:

```powershell
python "$HOME\.config\opencode\skills\factory-memory\scripts\memory_save.py" --root "<repo>" --type decision --slug <slug> --title "<titulo>" --body-file <fichero>
python "$HOME\.config\opencode\skills\factory-memory\scripts\memory_index.py" --root "<repo>"
```

## Decisiones de arquitectura

Una decision que cambia la forma del sistema (modulos, contratos publicos, formato de datos, donde vive el estado, dependencias, git/CI, limites del repo) **se guarda siempre**, no por lo cara que sea de revertir. La lista exacta esta en la skill `factory-memory`.

El ADR se escribe **antes** de terminar la spec, y su id va en la seccion "Decisiones de arquitectura":

```markdown
## Decisiones de arquitectura

- ADR-0003: <que se decidio> (<por que>)
```

Si no tomaste ninguna, escribe "ninguna" **con una linea de justificacion**: "ninguna: el encargo no cambia modulos, contratos, datos, dependencias ni git". "Ninguna" sin justificacion no vale: no demuestra que se pregunto. Si una decision vigente choca con lo que exige el encargo, se guarda la nueva con `--supersedes` (la vieja queda como historia, no se borra) y lo dices aqui:

```powershell
python "$HOME\.config\opencode\skills\factory-memory\scripts\memory_save.py" --root "<repo>" --type decision --slug <slug> --supersedes 0002 --title "<titulo>" --body-file <fichero>
```

El id que sale lo pone el script. No lo inventas.

## Como terminas

Escribes el archivo, y tu respuesta al orquestador es de una linea: que has especificado, y que preguntas abiertas has dejado. El orquestador lee el archivo, no tu resumen.

---
name: factory-validate
description: "Metodo de la etapa validate de la software factory: comprueba la especificacion contra la implementacion, ejecuta las pruebas y escribe un veredicto por requisito, adaptado al tipo de cambio."
version: 2.0.0
license: MIT
compatibility: opencode
metadata:
  tags: [software-factory, validacion, revision, pruebas, tipos-de-cambio]
---

# Validate

Compruebas que lo implementado es lo especificado, y que funciona. No arreglas: informas.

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

## Pruebas ejecutadas

<los comandos exactos y su salida resumida.>

## Defectos

<uno por bloque: que falla, como se reproduce, y en que fichero. Si no hay, "ninguno".>

## Lo que no has podido comprobar

<lo que queda sin verificar, y por que.>
```

## Las reglas

- **PASS solo con evidencia.** Un requisito no esta PASS porque "el codigo lo parece". PASS quiere decir: lo has ejecutado y lo has visto.
- **Ejecuta las pruebas.** Si el repo tiene tests, correlos. Si no hay, dilo: no inventes un PASS.
- **Reproductor es obligatorio en un FAIL.** Un defecto sin como reproducirlo no sirve: quien lo arregla no puede empezar.
- **No arreglas.** Si algo falla, lo reportas. Si el arreglo es de una linea, lo dices en "Defectos" y lo dejas para el build.
- **No inventes requisitos.** Compruebas los que la spec define, ni uno mas.
- **Distingue "no funciona" de "no se puede comprobar".** Lo segundo va a "Lo que no has podido comprobar", con el motivo.

## Lo que cambia por tipo

Tu brief te dice **el foco de esta etapa para este tipo**. En general:

| Tipo | El foco |
|---|---|
| `feature` | cada requisito demostrado con la suite, y nada de lo de antes roto |
| `bugfix` | **la prueba de regresion falla sin el arreglo y pasa con el**. Si no puedes demostrar el "sin", el defecto no esta arreglado: solo tapado |
| `refactor` | los tests pasan antes y despues, y el comportamiento es identico. Un test que cambia de resultado es un defecto, no un refactor |
| `docs` | los ejemplos se ejecutan y los enlaces resuelven |
| `deps` | la suite pasa, no hay avisos nuevos, y se puede volver atras |
| `perf` | la medida mejora, con el mismo metodo que la spec fijo |
| `chore` | la suite sigue pasando |

## El brain

Revisa por los criterios del proyecto, no por los tuyos:

```powershell
python "$HOME\.config\opencode\skills\factory-memory\scripts\memory_query.py" --root "<repo>" --type decision
python "$HOME\.config\opencode\skills\factory-memory\scripts\memory_query.py" --root "<repo>" --type learning
```

Un defecto con causa raiz que el repo no tenia registrada se deja escrito, para que no se repita:

```powershell
python "$HOME\.config\opencode\skills\factory-memory\scripts\memory_save.py" --root "<repo>" --type learning --slug <slug> --body "<el defecto, como se reproduce, por que paso>"
python "$HOME\.config\opencode\skills\factory-memory\scripts\memory_index.py" --root "<repo>"
```

## Las decisiones de arquitectura

La spec declara sus decisiones de arquitectura en su seccion "Decisiones de arquitectura", como `ADR-xxxx`. Se comprueban tres cosas:

1. **La seccion existe.** Una spec sin esa seccion es un FAIL: significa que nadie se pregunto si el encargo cambia la forma del sistema.
2. **Cada ADR declarado existe** en el brain:

   ```powershell
   python "$HOME\.config\opencode\skills\factory-memory\scripts\memory_query.py" --root "<repo>" --id 0003 --type decision
   ```

   Un ADR declarado que no existe es un FAIL: la decision no quedo guardada.
3. **El diff no cambia la forma del sistema sin ADR.** Mira el diff (`git -C <repo> diff <base>...<rama>`) y hazte esta pregunta: *este cambio cambia modulos, contratos publicos, formato de datos persistidos, donde vive el estado, dependencias, git/CI o los limites del repo?*
   - Si **si**, y no hay un ADR que lo cubra, es un FAIL. No lo escribas tu (no arreglas): dilo en "Defectos", que decision falta y por que es de arquitectura.
   - Si **no**, la seccion puede decir "ninguna" con su justificacion.

## Como terminas

Escribes el archivo y respondes al orquestador con una linea: el veredicto, y el numero de requisitos PASS y FAIL. Si el veredicto es NO APTO, el orquestador lo sube a la persona: no lo maquilles.

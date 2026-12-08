# software-factory-v2

Software factory local: un encargo -> spec -> build -> validate -> PR local. Una persona mergea.

El encargo vive en un board (cards en Markdown). La memoria vive en el board. El codigo vive en el repo que dice el encargo. No hay repos remotos: todo es local.

## La linea

```
  encargo (card en intake)
       |  orquestador: crea la rama
       v
  spec       ->  spec-writer  ->  cards/<id>/spec.md
       |  orquestador: mueve la card
       v
  build      ->  builder       ->  cards/<id>/handoff.md
       |  orquestador: mueve la card
       v
  validate   ->  validator     ->  cards/<id>/review.md
       |  orquestador: escribe la ficha
       v
  pr         ->  cards/<id>/pr.md + rama local, esperando a una persona
```

Las etapas, columnas, agentes y artefactos estan en `skills/factory/factory.json`. Son dato: se cambian sin tocar codigo.

| Etapa | Columna | Quien | Skill | Artefacto |
|---|---|---|---|---|
| spec | `spec` | `spec-writer` | `factory-spec` | `cards/<id>/spec.md` |
| build | `build` | `builder` | `factory-build` | `cards/<id>/handoff.md` |
| validate | `validate` | `validator` | `factory-validate` | `cards/<id>/review.md` |
| pr | `pr` | orquestador | `factory` | `cards/<id>/pr.md` |

## Piezas

| Pieza | Que es |
|---|---|
| `agents/spec-writer.md` | subagente que escribe la especificacion |
| `agents/builder.md` | subagente que implementa la spec en la rama |
| `agents/validator.md` | subagente que valida y da el veredicto |
| `skills/factory/SKILL.md` | el orquestador: ciclo, briefs, ficha de la PR, reglas |
| `skills/factory/factory.json` | el pipeline como dato |
| `skills/factory-spec/SKILL.md` | metodo de la etapa spec |
| `skills/factory-build/SKILL.md` | metodo de la etapa build |
| `skills/factory-validate/SKILL.md` | metodo de la etapa validate |
| `examples/board.json` | el board de la factory: columnas, transiciones, wip |
| `install.py` | instala agentes y skills en el agente |

La factory depende del tool del board (`board.py`, instalado global). El board es la memoria y el unico escritor del frontmatter.

## Instalar

```powershell
python install.py --list
python install.py --agent opencode
```

## Preparar el board

```powershell
$board = "D:\gian-second-brain\boards\factory"
python "$HOME\.config\opencode\tools\board.py" init $board --prefix SF --columns intake,spec,build,validate,pr,done
Copy-Item examples\board.json "$board\board.json" -Force
python "$HOME\.config\opencode\tools\board.py" switch factory
```

`examples/board.json` importa porque el agente no puede llegar a la columna terminal (`done`): la mueve la persona.

## Crear un encargo

El brief tiene que decir **donde** se trabaja, con una linea `repo: <ruta>`:

```markdown
repo: D:\gian-second-brain\dev-projects\board-demo

## Que hay que hacer

Anade un boton que exporta el board a CSV. La columna se llama "publish".
```

```powershell
python "$HOME\.config\opencode\tools\board.py" add "Exportar el board a CSV" --column intake --assignee agent:factory --body-file _briefs\encargo.md
```

Si el brief no trae `repo:`, la card se bloquea y la factory para: no adivina la ruta.

## Lanzar la factory

En OpenCode, pidele al agente principal:

```
usa la skill factory con el encargo SF-001
```

El orquestador toma el encargo de `intake`, crea la rama en el repo, despacha las tres etapas una a una con `subagent`, y deja la card en `pr` con la ficha.

## Ver el avance

```powershell
python "$HOME\.config\opencode\tools\board.py" live          # quien trabaja en que card
python "$HOME\.config\opencode\tools\board.py" dashboard --open   # el board en el navegador
```

## Que no hace todavia

- **Repos remotos.** No hay `push`, ni PR de GitHub, ni issues de GitHub. Todo local.
- **Rondas de revision.** Una sola pasada de validacion. No hay bucle de arreglar-y-revisar.
- **Encargos en paralelo.** El orquestador procesa uno por vez. El board ya soportaria varios.
- **Cron.** No hay programacion: se lanza a mano.
- **Memoria por proyecto.** La memoria es el board, no una carpeta `.software-factory/memory`.

Esos son los siguientes escalones, no la primera tanda del dia uno.

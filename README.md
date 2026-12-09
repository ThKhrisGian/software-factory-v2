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

Las etapas, columnas, agentes y artefactos estan en `pipelines/software-factory/pipeline.json`. Son dato: se cambian sin tocar codigo.

| Etapa | Columna | Quien | Skill | Artefacto |
|---|---|---|---|---|
| spec | `spec` | `spec-writer` | `factory-spec` | `cards/<id>/spec.md` |
| build | `build` | `builder` | `factory-build` | `cards/<id>/handoff.md` |
| validate | `validate` | `validator` | `factory-validate` | `cards/<id>/review.md` |
| pr | `pr` | orquestador | `factory` | `cards/<id>/pr.md` |

### Cuando una etapa necesita una decision

Las etapas no deciden arquitectura. Si una necesita una decision que no tiene, **bloquea la card y
falla su run**; no termina en `ok` con una pregunta suelta en el artefacto:

```powershell
python "$HOME\.config\opencode\tools\board.py" --board "<repo>/.factory/board" block <id> --kind needs_decision --question "<que decision falta y por que>"
python "$HOME\.config\opencode\tools\board.py" --board "<repo>/.factory/board" finish <id> --outcome failed --summary "..." --error "necesito una decision sobre X"
```

El orquestador la ve en `inbox`, decide (con el humano si es arquitectura, escribiendo el ADR si
toca), responde con `answer <id> --text "<la decision>"` y re-despacha la etapa. Una card bloqueada
**no se puede mover** por un agente: hasta que no respondes, el encargo no avanza.

## Tipos de cambio

El encargo dice de que tipo es, con una linea `tipo: <tipo>` en el brief. El orquestador hace de **router**: busca el tipo en `pipeline.json` y le pasa a cada etapa sus secciones, sus skills y sus reglas.

| Tipo | Que es | Rama | Commit | Skills extra |
|---|---|---|---|---|
| `feature` | funcionalidad nueva | `feature` | `feat` | research, prototype |
| `bugfix` | correccion de un defecto | `fix` | `fix` | diagnosing-bugs, tdd |
| `refactor` | reestructurar sin cambiar comportamiento | `refactor` | `refactor` | codebase-design, ponytail |
| `docs` | documentacion | `docs` | `docs` | perfect-docs |
| `deps` | dependencias | `chore` | `chore` | research, requesting-code-review |
| `perf` | rendimiento | `perf` | `perf` | — |
| `chore` | mantenimiento sin tocar codigo | `chore` | `chore` | — |

El tipo cambia la forma de la spec (un bugfix pide sintoma, reproduccion, causa raiz y prueba de regresion; un refactor pide invariantes y plan de pasos), las reglas del build (en un bugfix, la prueba que falla va **antes** del arreglo) y el foco de la validacion (en un bugfix hay que demostrar que la prueba falla **sin** el arreglo).

## Control de versiones

```
rama:    factory/<tipo>/<id>-<slug>        # factory/fix/BF-001-comillas-frontmatter
commit:  <tipo>(<id>): <que se hace>       # fix(BF-001): el frontmatter ya deshace las comillas
merge:   --no-ff, por una persona
```

1. **Una rama por encargo**, creada desde donde estas. Se anota el sha base y se pasa al build y al validador: el diff se revisa contra el, no contra la rama principal (que puede no tener el encargo anterior).
2. **Un commit por requisito** (o por paso del plan), con el prefijo del tipo.
3. **El id de la card va en el commit.** `git log --grep BF-001` devuelve el hilo entero del encargo.
4. **Nunca push.** La mergea una persona, con la ficha delante.
5. **El repo se deja como estaba:** ni merges, ni rebases de lo ajeno, ni cambios en la rama principal.

## Piezas

| Pieza | Que es |
|---|---|
| `agents/orchestrator.md` | agente principal: el que despacha las etapas y escribe el brain |
| `agents/spec-writer.md` | subagente que escribe la especificacion |
| `agents/builder.md` | subagente que implementa la spec en la rama |
| `agents/validator.md` | subagente que valida y da el veredicto |
| `skills/factory/SKILL.md` | el orquestador: ciclo, briefs, ficha de la PR, reglas |
| `pipelines/software-factory/pipeline.json` | la pipeline como dato: etapas, tipos de cambio, politica git |
| `pipelines/software-factory/board.template.json` | el board de la pipeline: columnas, transiciones, wip, gates |
| `skills/factory-spec/SKILL.md` | metodo de la etapa spec |
| `skills/factory-build/SKILL.md` | metodo de la etapa build |
| `skills/factory-validate/SKILL.md` | metodo de la etapa validate |
| `skills/factory-memory/SKILL.md` | el brain: memoria durable del proyecto y su disciplina |
| `skills/factory-memory/scripts/` | `memory_save.py`, `memory_query.py`, `memory_index.py` |
| `examples/board.json` | el board de la factory: columnas, transiciones, wip (ahora `pipelines/software-factory/board.template.json`) |
| `install.py` | instala agentes y skills en el agente |

La factory depende del tool del board (`board.py`, instalado global). El board es la memoria y el unico escritor del frontmatter.

### Donde vive cada regla

El alma de un agente son sus dos ficheros: su definicion (`agents/<rol>.md`, en ingles: quien es, que hace, que artefacto da, que no toca) y su metodo (`skills/factory-<etapa>/SKILL.md`: el brain, el board, las pruebas, los comandos). Los dos se leen al empezar, antes de que el agente decida nada.

| Regla | Donde se cumple |
|---|---|
| El brain lo escribe el orquestador | `skills/factory/SKILL.md` (el unico que tiene el metodo de escritura) |
| No se despacha nada sin mapa | `skills/factory/SKILL.md` |
| Los cambios de arquitectura los decide el humano con el orquestador | `skills/factory/SKILL.md` |
| Una etapa que necesita una decision bloquea la card y falla el run | `skills/factory-<etapa>/SKILL.md` (el mecanismo) + `agents/<rol>.md` (la orden) |
| Las reglas de transicion las aplica el tool | `pipelines/software-factory/board.template.json` |

Ni `AGENTS.md` ni este README son el sitio donde se cumple una regla: son el sitio donde se documenta.

## Las pipelines

Una pipeline es una carpeta en `pipelines/`, con su flujo y su board:

```
pipelines/
└── software-factory/
    ├── pipeline.json        # etapas, agentes, tipos de cambio, politica git
    └── board.template.json  # columnas, transiciones, wip, gates
```

`pipeline.json` es lo que lee el orquestador para resolver el brief de cada etapa. `board.template.json` es lo que se pasa a `board.py init --template` para crear el board de un repo: las columnas de la pipeline y las reglas que el tool aplica al mover una card.

El tool del board no sabe que pipeline estas ejecutando. Cada pipeline define las suyas, y por eso se pueden anadir mas sin tocar el tool.

## Instalar

```powershell
python install.py --list
python install.py --agent opencode
```

Las skills y los agents van a `<agente>/skills/` y `<agente>/agents/`. Las pipelines van a `<agente>/pipelines/`.

## El envoltorio

Todo lo de la factory de un repo vive en una carpeta, dentro del repo:

```
<repo>/.factory/
├── memory/          # el brain: decision, learning, architecture
└── board/           # el board de ESTE repo
    ├── board.json
    ├── cards/<id>/{spec,handoff,review,pr}.md
    └── events/YYYY-MM.jsonl
```

El board va dentro a proposito: la spec, la revision y la ficha de la PR se versionan con el codigo, asi que **quien lee el PR ve por que se hizo el cambio y quien lo valido**. Un repo, un board, un brain.

El orquestador lo crea solo la primera vez. A mano:

```powershell
$repo = "D:\gian-second-brain\dev-projects\mi-proyecto"
python "$HOME\.config\opencode\skills\factory-memory\scripts\memory_save.py" --root $repo --init
python "$HOME\.config\opencode\tools\board.py" init "$repo\.factory\board" --template "$HOME\.config\opencode\pipelines\software-factory\board.template.json" --id mi-proyecto --prefix SF
```

La plantilla importa porque el agente no puede llegar a la columna terminal (`done`): la mueve la persona.

## Crear un encargo

El brief tiene que decir **donde** se trabaja, con una linea `repo: <ruta>`:

```markdown
repo: D:\gian-second-brain\dev-projects\mi-proyecto

## Que hay que hacer

Anade un boton que exporta el board a CSV. La columna se llama "publish".
```

```powershell
$board = "D:\gian-second-brain\dev-projects\mi-proyecto\.factory\board"
python "$HOME\.config\opencode\tools\board.py" --board $board add "Exportar el board a CSV" --column intake --assignee agent:factory --body-file _briefs\encargo.md
```

Si el brief no trae `repo:`, la card se bloquea y la factory para: no adivina la ruta.

## El brain

El board guarda la memoria del **proceso** (encargos, runs, eventos, artefactos). El brain guarda la memoria del **proyecto**: lo que el codigo no dice.

```
<repo>/.factory/memory/
├── index.md          # derivado, se regenera
├── decision/         # NNNN-slug.md, inmutables, se superan con --supersedes
├── learning/         # <slug>.md, hechos concretos
└── architecture/     # architecture.md, el mapa vivo del repo
```

Un repo, un brain. Vive **en el repo** para que viaje con el codigo, se versione con git y se revise en el PR.

Las tres etapas lo consultan **antes de decidir**:

| Etapa | Consulta | Que da en su informe |
|---|---|---|
| spec | `decision`, `architecture` | un gotcha o un patron del repo |
| build | `decision`, `architecture`, `learning` | un gotcha o un patron del repo |
| validate | `decision`, `learning` | un defecto con causa raiz |

**El brain tiene un solo escritor: el orquestador.** Las etapas consultan y dan su informe; el orquestador decide que va al brain y lo escribe. Lo que no aprueba, no entra.

**La arquitectura ya esta decidida: la usamos.** Cambiarla no es cosa del agente: es una decision del **humano con el orquestador**. Y toda decision de arquitectura se guarda como ADR, sin mirar lo cara que sea de revertir. Es decision de arquitectura lo que cambia modulos, contratos publicos, formato de datos persistidos, donde vive el estado, dependencias, git/CI o los limites del repo.

**No se despacha nada sin entender la arquitectura.** El orquestador lee el brain antes de despachar: las decisiones vigentes y el mapa vivo. Si el mapa no existe o no describe el repo, lo escribe antes, leyendo lo justo del repo. Sin mapa, la etapa va a ciegas.

La regla es exigible, no una buena intencion:

1. El orquestador lee el brain y se asegura de que el mapa de arquitectura existe y describe el repo.
2. Lo que el encargo deja abierto se lo pregunta al humano, con alternativas a mano. El humano decide; el orquestador escribe el ADR.
3. La spec lleva siempre una seccion **"Decisiones de arquitectura"** con esos ids. "Ninguna" necesita justificacion.
4. Cada ADR declarado tiene que **existir** en el brain: el validador lo comprueba con `memory_query.py --id`.
5. El validador mira el diff y pregunta si el cambio **cambia la forma del sistema**. Si si y no hay un ADR que lo cubra, es un FAIL: no lo arregla, lo reporta.
6. Ni la spec ni el build deciden arquitectura: si necesitan una, lo dicen y paran.
7. El brain lo escribe solo el orquestador: las etapas dan su informe, el decide que entra.
8. El tool aplica las reglas de transicion: `board.json` las declara y `board.py` las comprueba al mover la card. Con la regla de la plantilla, **no se pasa de spec a build si la spec declara un ADR que no existe en el brain**:
   ```json
   "gates": {"spec->build": {"type": "adr_links", "artifact": "spec.md",
                              "section": "Decisiones de arquitectura",
                              "ids_in": "../memory/decision"}}
   ```
   ```
   SF-005 no puede pasar de spec a build: spec.md declara ADR-0099 y no existe en decision
   ```

La ficha de la PR lista los ADR: quien mergea ve la decision antes de aprobar.

```powershell
$s = "$HOME\.config\opencode\skills\factory-memory\scripts"
python "$s\memory_query.py" --root "<repo>" --text postgres
python "$s\memory_save.py" --root "<repo>" --type learning --slug el-repo-usa-tabs --body "..."
python "$s\memory_index.py" --root "<repo>"
```

Una decision se valida antes de escribirse (columna MADR, dos opciones minimo, consecuencias en las dos direcciones) y no se edita nunca: se supera con otra (`--supersedes`), y la vieja queda como historia.

## Lanzar la factory

En OpenCode, pidele al agente principal:

```
usa la skill factory con el encargo SF-001
```

El orquestador toma el encargo de `intake`, crea la rama en el repo, despacha las tres etapas una a una con `subagent`, y deja la card en `pr` con la ficha.

## Ver el avance

```powershell
$board = "D:\gian-second-brain\dev-projects\mi-proyecto\.factory\board"
python "$HOME\.config\opencode\tools\board.py" --board $board live          # quien trabaja en que card
python "$HOME\.config\opencode\tools\board.py" --board $board dashboard --open   # el board en el navegador
```

Desde dentro del repo, el board se encuentra solo (busca `.factory/board` hacia arriba).

## Que no hace todavia

- **Repos remotos.** No hay `push`, ni PR de GitHub, ni issues de GitHub. Todo local.
- **Rondas de revision.** Una sola pasada de validacion. No hay bucle de arreglar-y-revisar.
- **Gate de riesgo.** No hay un paso que clasifique el cambio (backend, base de datos, nucleo) y decida si necesita a una persona antes de seguir. En la v2 **todo** acaba en `pr` esperando merge: es la version conservadora.
- **Encargos en paralelo.** El orquestador procesa uno por vez. El board ya soportaria varios.
- **Cron.** No hay programacion: se lanza a mano.
- **Mapa de arquitectura generado.** El registro `architecture/` existe y se actualiza a mano; generarlo con `code-wiki` (que ya sabe sacar `architecture.md` con diagramas Mermaid de cualquier repo) es el siguiente enganche.

Esos son los siguientes escalones, no la primera tanda del dia uno.

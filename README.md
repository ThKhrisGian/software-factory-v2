# 🏭 software-factory-v2

**Una fabrica de software local: un encargo → spec → build → panel de revision → aprobacion → merge.**

<sub>La merge la autoriza el *approver* y la ejecuta el orquestador. Nada sale del disco sin que lo autorice una persona.</sub>

![Python](https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white)
![Cero dependencias](https://img.shields.io/badge/dependencias-ninguna-2D8A5A)
![Local first](https://img.shields.io/badge/push-nunca-E09F3E)
![Repos remotos](https://img.shields.io/badge/repos%20remotos-no-6B7A8F)
![Skill driven](https://img.shields.io/badge/agents%20%2B%20skills-8A6FBF)

[Agente](#la-linea) · [Instalar](#instalar) · [Ejemplo](#crear-un-encargo) · [agent-kanban](#relacionado)

---

## Que es

Una fabrica local que ejecuta encargos de principio a fin, sin intervencion humana en el medio y sin salir del disco.

- El **encargo** vive en un board (cards en Markdown).
- La **memoria** vive en el brain del repo (`.factory/memory/`).
- El **codigo** vive en el repo que dice el encargo.
- No hay repos remotos: no hay `push`, ni PR, ni issues. Todo local.

El flow es dato, no codigo: las etapas, columnas, agentes y artefactos estan en `pipelines/software-factory/pipeline.json`. Se cambian sin tocar una linea de la factory.

## La linea

```mermaid
flowchart TD
  A["encargo · card en intake"] -->|"crea la rama"| B["spec<br/>spec-writer → spec.md"]
  B -->|"mueve la card"| C["build<br/>builder → handoff.md"]
  C -->|"lee el diff y elige revisores"| D["review<br/>panel en paralelo → reviews/rol.md"]
  D -->|"espera los informes"| E["approval<br/>approver → approval.md"]
  E -->|"mergea si la decision es APPROVE"| F["done"]
```

| Etapa | Columna | Quien | Skill | Artefacto |
|---|---|---|---|---|
| spec | `spec` | `spec-writer` | `factory-spec` | `cards/<id>/spec.md` |
| build | `build` | `builder` | `factory-build` | `cards/<id>/handoff.md` |
| review | `review` | un panel: `code-reviewer`, `security-reviewer`, `ui-reviewer`, `ux-reviewer` | `factory-review` | `cards/<id>/reviews/<rol>.md` |
| approval | `approval` | `approver` | `factory-approve` | `cards/<id>/approval.md` |
| merge | — | orquestador | `factory` | `cards/<id>/merge.md` |

### El panel de revision

Los revisores se eligen **despues** del build, con el diff delante. El panel va de **1 a 4**: el revisor de codigo siempre, y el orquestador decide si mete a `security-reviewer`, `ui-reviewer` y `ux-reviewer` segun lo que toca el diff. Las senales estan en `pipeline.json` (`reviewers`), y el panel elegido queda escrito en la ficha de la merge.

Cada revisor es una card en la columna `review`, con su agente asignado, y todos trabajan **en paralelo**. El approver no se despacha hasta que estan todos los informes en disco.

### La aprobacion y la merge

| Decision | Que pasa |
|---|---|
| `APPROVE` | el orquestador escribe la ficha, commitea los artefactos y mergea la rama con `--no-ff` |
| `CHANGES` | el encargo vuelve a build, el builder arregla y se repite la revision |
| `ESCALATE` | el encargo se aparca en `blocked` y espera a que lo saque una persona |

La aprobacion es una **decision**, no una columna: vive en `cards/<id>/approval.md`. Solo el approver autoriza; solo el orquestador ejecuta. La factory no hace push.

### Cuando una etapa necesita una decision

Las etapas no deciden arquitectura. Si una necesita una decision que no tiene, **bloquea la card y falla su run**; no termina en `ok` con una pregunta suelta en el artefacto:

```powershell
python "$HOME\.config\opencode\tools\board.py" --board "<repo>/.factory/board" block <id> --kind needs_decision --question "<que decision falta y por que>"
python "$HOME\.config\opencode\tools\board.py" --board "<repo>/.factory/board" finish <id> --outcome failed --summary "..." --error "necesito una decision sobre X"
```

El orquestador la ve en `inbox`, decide (con el humano si es arquitectura, escribiendo el ADR si toca), responde con `answer <id> --text "<la decision>"` y re-despacha la etapa. Una card bloqueada **no se puede mover** por un agente: hasta que no respondes, el encargo no avanza.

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

El tipo cambia la forma de la spec (un bugfix pide sintoma, reproduccion, causa raiz y prueba de regresion; un refactor pide invariantes y plan de pasos), las reglas del build (en un bugfix, la prueba que falla va **antes** del arreglo) y el foco de la revision (en un bugfix hay que demostrar que la prueba falla **sin** el arreglo).

## Control de versiones

```
rama:    factory/<tipo>/<id>-<slug>        # factory/fix/BF-001-comillas-frontmatter
commit:  <tipo>(<id>): <que se hace>       # fix(BF-001): el frontmatter ya deshace las comillas
merge:   --no-ff, la autoriza el approver y la ejecuta el orquestador
```

1. **Una rama por encargo**, creada desde donde estas. Se anota el sha base y se pasa al build, a los revisores y al approver: el diff se revisa contra el, no contra la rama principal (que puede no tener el encargo anterior).
2. **Un commit por requisito** (o por paso del plan), con el prefijo del tipo.
3. **El id de la card va en el commit.** `git log --grep BF-001` devuelve el hilo entero del encargo.
4. **La merge la autoriza el approver y la ejecuta el orquestador.** Ningun otro agente llega a la columna terminal.
5. **Nunca push.** La merge es local: lo que sale del disco lo decide una persona.
6. **El repo se deja como estaba:** ni rebases de lo ajeno. La unica cosa que cambia la rama base es la merge autorizada.

## Piezas

| Pieza | Que es |
|---|---|
| `agents/orchestrator.md` | agente principal: el que despacha las etapas y escribe el brain |
| `agents/spec-writer.md` | subagente que escribe la especificacion |
| `agents/builder.md` | subagente que implementa la spec en la rama |
| `agents/code-reviewer.md` | subagente que revisa el codigo |
| `agents/security-reviewer.md` | subagente que revisa la seguridad |
| `agents/ui-reviewer.md` | subagente que revisa la interfaz |
| `agents/ux-reviewer.md` | subagente que revisa la experiencia |
| `agents/approver.md` | subagente que autoriza la merge |
| `skills/factory/SKILL.md` | el orquestador: ciclo, briefs, el panel, la merge, reglas |
| `skills/factory/scripts/init.py` | deja la factory lista en un repo: git, brain, board, ruido, `AGENTS.md`, `README.md` y los hechos del repo en el brain |
| `pipelines/software-factory/pipeline.json` | la pipeline como dato: etapas, revisores, politica de merge, tipos de cambio |
| `pipelines/software-factory/board.template.json` | el board de la pipeline: columnas, transiciones, wip, gates |
| `skills/factory-spec/SKILL.md` | metodo de la etapa spec |
| `skills/factory-build/SKILL.md` | metodo de la etapa build |
| `skills/factory-review/SKILL.md` | metodo de la etapa review (el mismo para los cuatro revisores) |
| `skills/factory-approve/SKILL.md` | metodo de la etapa approval |
| `skills/factory-memory/SKILL.md` | el brain: memoria durable del proyecto y su disciplina |
| `skills/factory-memory/scripts/` | `memory_save.py`, `memory_query.py`, `memory_index.py` |
| `examples/encargo-*.md` | encargos de ejemplo |
| `install.py` | instala agentes, skills y pipelines en el agente |

La factory depende del tool del board ([agent-kanban](#relacionado)), instalado global. El board es la memoria y el unico escritor del frontmatter.

### El alma del orquestador, instalada como `developer`

El orquestador (`agents/orchestrator.md`) es el agente principal: lo carga quien lanza la factory, y `install.py` no lo instala. En OpenCode ese mismo alma esta instalada ademas como el agente **`developer`** (mismo contenido, otro nombre), para que una sesion nueva pueda arrancar con el. Si se pierde, se copia `agents/orchestrator.md` a `~/.config/opencode/agents/developer.md` y se cambia el `name` a `developer`.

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

El tool del board va aparte (es global y no se toca):

```powershell
git clone https://github.com/ThKhrisGian/agent-kanban
python agent-kanban/install.py --agent opencode
```

## Iniciar un proyecto

Un repo que todavia no tiene factory se deja listo con un comando:

```powershell
python "$HOME\.config\opencode\skills\factory\scripts\init.py" --repo "<repo>"
```

| Paso | Que hace |
|---|---|
| git | si el repo no es repo git, `git init`; si no tiene commits, un commit base (para que la factory tenga un sha del que tirar) |
| brain | `.factory/memory/` con `decision/`, `learning/` y `architecture/` |
| board | `.factory/board/` con las columnas de la pipeline |
| ruido | `.factory/.gitignore`: el expediente se versiona, la bitacora no |
| `AGENTS.md` | si no existe: donde vive la factory y que reglas se aplican |
| `README.md` | si no existe: con el stack y el comando de pruebas deducidos |
| memoria | el mapa de arquitectura y los aprendizajes del repo |

Tres reglas que no se rompen:

- **No sobrescribe nada.** Si el `README.md` o el `AGENTS.md` ya estan, los deja como estaban; si el mapa de arquitectura ya existe, no lo reescribe.
- **Solo hechos.** El stack, las entradas y el comando de pruebas se deducen del repo y se escriben con su senal. Las **decisiones de arquitectura** no: esas las decide el humano con el orquestador, y se guardan como ADR.
- **Es idempotente.** Se puede repetir: lo que ya esta, se queda.

```powershell
python "$HOME\.config\opencode\skills\factory\scripts\init.py" --repo "<repo>" --dry-run   # que haria, sin escribir
```

## El envoltorio

Todo lo de la factory de un repo vive en una carpeta, dentro del repo:

```
<repo>/.factory/
├── .gitignore         # la politica de ruido: expediente si, bitacora no
├── memory/          # el brain: decision, learning, architecture
└── board/           # el board de ESTE repo
    ├── board.json
    ├── cards/<id>/{spec,handoff,approval,merge}.md
    ├── cards/<id>/reviews/<rol>.md
    └── events/YYYY-MM.jsonl
```

El board va dentro a proposito: la spec, los informes y la ficha se versionan con el codigo, asi que **quien lee el cambio ve por que se hizo y quien lo aprobo**. Un repo, un board, un brain.

El `.gitignore` de `.factory/` separa lo que se versiona de lo que no: **el expediente** (artefactos, runs, registros del brain) viaja con el codigo; **la bitacora** (el estado de las cards, el log de eventos y el indice derivado del brain) cambia en cada movimiento del board y se queda en disco. Con esa politica el arbol solo ensucia con lo que el encargo produce.

El orquestador lo crea solo la primera vez. A mano:

```powershell
$repo = "D:\gian-second-brain\dev-projects\mi-proyecto"
python "$HOME\.config\opencode\skills\factory-memory\scripts\memory_save.py" --root $repo --init
python "$HOME\.config\opencode\tools\board.py" init "$repo\.factory\board" --template "$HOME\.config\opencode\pipelines\software-factory\board.template.json" --id mi-proyecto --prefix SF
```

La plantilla declara las clases de actor (`orchestrator`, `worker`, `human`) y sus transiciones: los workers no mueven columnas, y la terminal solo la mueve el orquestador.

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

Las etapas lo consultan **antes de decidir**:

| Etapa | Consulta | Que da en su informe |
|---|---|---|
| spec | `decision`, `architecture` | un gotcha o un patron del repo |
| build | `decision`, `architecture`, `learning` | un gotcha o un patron del repo |
| review | `decision`, `learning` | una convencion que el cambio rompe |
| approval | `decision` | un hecho que el repo no tiene registrado |

**El brain tiene un solo escritor: el orquestador.** Las etapas consultan y dan su informe; el orquestador decide que va al brain y lo escribe. Lo que no aprueba, no entra.

**La arquitectura ya esta decidida: la usamos.** Cambiarla no es cosa del agente: es una decision del **humano con el orquestador**. Y toda decision de arquitectura se guarda como ADR, sin mirar lo cara que sea de revertir. Es decision de arquitectura lo que cambia modulos, contratos publicos, formato de datos persistidos, donde vive el estado, dependencias, git/CI o los limites del repo.

**No se despacha nada sin entender la arquitectura.** El orquestador lee el brain antes de despachar: las decisiones vigentes y el mapa vivo. Si el mapa no existe o no describe el repo, lo escribe antes, leyendo lo justo del repo. Sin mapa, la etapa va a ciegas.

La regla es exigible, no una buena intencion:

1. El orquestador lee el brain y se asegura de que el mapa de arquitectura existe y describe el repo.
2. Lo que el encargo deja abierto se lo pregunta al humano, con alternativas a mano. El humano decide; el orquestador escribe el ADR.
3. La spec lleva siempre una seccion **"Decisiones de arquitectura"** con esos ids. "Ninguna" necesita justificacion.
4. Cada ADR declarado tiene que **existir** en el brain: el approver lo comprueba con `memory_query.py --id`.
5. El approver mira el diff y pregunta si el cambio **cambia la forma del sistema**. Si si y no hay un ADR que lo cubra, no lo aprueba: lo escala a la persona.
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

La ficha de la merge lista los ADR: quien lea el cambio ve la decision antes de aprobar.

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

El orquestador toma el encargo de `intake`, crea la rama en el repo, despacha spec y build, elige los revisores con el diff delante y los lanza en paralelo, espera a todos sus informes, despacha al approver, y mergea la rama si la decision es `APPROVE`.

## Ver el avance

```powershell
$board = "D:\gian-second-brain\dev-projects\mi-proyecto\.factory\board"
python "$HOME\.config\opencode\tools\board.py" --board $board live          # quien trabaja en que card
python "$HOME\.config\opencode\tools\board.py" --board $board dashboard --open   # el board en el navegador
```

Desde dentro del repo, el board se encuentra solo (busca `.factory/board` hacia arriba).

## Que no hace todavia

- **Repos remotos.** No hay `push`, ni PR de GitHub, ni issues de GitHub. Todo local.
- **Encargos en paralelo.** El orquestador procesa uno por vez. El board ya soportaria varios.
- **Cron.** No hay programacion: se lanza a mano.
- **Mapa de arquitectura generado.** El registro `architecture/` existe y se actualiza a mano; generarlo con `code-wiki` (que ya sabe sacar `architecture.md` con diagramas Mermaid de cualquier repo) es el siguiente enganche.

Esos son los siguientes escalones, no la primera tanda del dia uno.

---

## Relacionado

### 🧩 [agent-kanban](https://github.com/ThKhrisGian/agent-kanban)

La factory no mueve cards por su cuenta: usa **agent-kanban** como tool del board. `board.py` es el unico escritor del frontmatter y del log de eventos, y aplica las transiciones declaradas en `board.json` (columnas, wip, gates, clases de actor).

| Aqui · software-factory-v2 | Ahi · agent-kanban |
|---|---|
| **que** se hace y en que orden: etapas, agentes, skills, panel | **como** se mueve una card: transiciones, wip, log, dashboard |
| `pipelines/software-factory/pipeline.json` | `board.json` de cada board |
| el orquestador, que despacha | `board.py` + la skill `board` |
| el brain (`.factory/memory/`) | el board (`.factory/board/`) |

Se instalan los dos:

```powershell
python install.py --agent opencode          # la factory: agentes, skills, pipelines
python agent-kanban/install.py --agent opencode   # el tool del board
```

La factory **necesita** el tool del board: sin el, no hay donde vivir el encargo.

### 🧠 El brain de la fabrica

Este repo tambien es su propio cliente: la memoria de la fabrica vive en [`/.factory/memory/`](.factory/memory) — 18 decisiones (ADR), 2 aprendizajes y el mapa de arquitectura. Se lee con `memory_query.py` y se escribe con `memory_save.py`.

---

<sub>Hecho con <code>install.py</code>, <code>board.py</code> y muchas reglas que no se rompen.</sub>

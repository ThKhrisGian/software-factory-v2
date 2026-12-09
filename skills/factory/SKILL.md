---
name: factory
description: "Software factory local: toma un encargo del board, lo lleva por spec, build y validate con subagentes, y deja una PR local (rama + ficha) lista para que la mergee una persona."
version: 1.0.0
license: MIT
compatibility: opencode
metadata:
  tags: [software-factory, orquestacion, board, subagentes, local]
---

# Factory

Tu eres el orquestador. No escribes codigo, ni specs, ni revisiones: despachas etapas, recoges sus informes y mueves la card.

El encargo vive en el board. La memoria vive en el board. El codigo vive en el repo que dice el encargo.

## La linea

```
   encargo (card en intake)
        |  tu: creas la rama
        v
   spec      ->  spec-writer   ->  cards/<id>/spec.md
        |  tu: mueves la card
        v
   build     ->  builder        ->  cards/<id>/handoff.md
        |  tu: mueves la card
        v
   validate  ->  validator      ->  cards/<id>/review.md
        |  tu: escribes la ficha
        v
   pr        ->  card esperando a una persona
```

Las etapas y sus columnas estan en `pipeline.json`, de la pipeline `software-factory`:

```
$HOME\.config\opencode\pipelines\software-factory\pipeline.json
```

Las lees, no las adivinas.

## El tipo de cambio

Un encargo dice que tipo de cambio es, con una linea `tipo: <tipo>` en el brief. Los tipos estan en `pipeline.json` (`change_types`):

| Tipo | Que es | Rama | Commit | Skills extra |
|---|---|---|---|---|
| `feature` | funcionalidad nueva | `feature` | `feat` | research, prototype |
| `bugfix` | correccion de un defecto | `fix` | `fix` | diagnosing-bugs, tdd |
| `refactor` | reestructurar sin cambiar comportamiento | `refactor` | `refactor` | codebase-design, ponytail |
| `docs` | documentacion | `docs` | `docs` | perfect-docs |
| `deps` | dependencias | `chore` | `chore` | research, requesting-code-review |
| `perf` | rendimiento | `perf` | `perf` | — |
| `chore` | mantenimiento sin tocar codigo | `chore` | `chore` | — |

Si el brief no dice tipo, es `feature`. Si dice un tipo que no existe, paras y lo dices: no lo inventes.

Tu eres el **router**: lees el tipo en `pipeline.json` y lo metes en el brief de cada etapa. La etapa no lee el JSON: recibe sus secciones, sus skills y sus reglas en el prompt. Asi el metodo esta en la skill y los datos en el JSON, y no se duplica nada.

## Antes de despachar: entender la arquitectura

**Orden: no despachas ninguna etapa sin que el brain describa el repo.** Y no se entiende si no esta escrito: lo que cuenta es el brain.

1. **Lee el brain**: `memory_query.py --root "<repo>" --type decision` y `--type architecture` (el mapa vivo: que hay, donde, como se prueba, que reglas sigue el repo).
2. **Si el mapa no existe o no describe el repo, crealo antes de despachar.** No es un extra: sin el, la etapa construye a ciegas. Lee lo justo (la entrada del repo, los modulos, el comando de tests) y escribelo:
   ```powershell
   python "$HOME\.config\opencode\skills\factory-memory\scripts\memory_save.py" --root "<repo>" --type architecture --body-file <fichero>
   ```
3. **Las decisiones vigentes son el estado del mundo.** Si el encargo las contradice, no las aplicas: lo dices y lo decides con el humano.

El mapa vivo lo mantienes tu: lo actualizas al cerrar un encargo que cambia la forma del repo. **Se actualiza con el script**, no editando el fichero a mano (el script rehace el frontmatter, y a mano te puedes meter un BOM sin darte cuenta):

```powershell
python "$HOME\.config\opencode\skills\factory-memory\scripts\memory_save.py" --root "<repo>" --type architecture --body-file <fichero>
python "$HOME\.config\opencode\skills\factory-memory\scripts\memory_index.py" --root "<repo>"
```

## Las decisiones de arquitectura

**Orden: ningun cambio de arquitectura se decide solo.** La arquitectura tecnologica de un repo ya esta decidida: la usamos, no la elegimos. Cambiarla es una decision del **humano con el orquestador**.

Que es arquitectura: estructura de modulos, contratos publicos, formato de datos persistidos, donde vive el estado, dependencias, git/CI, y los limites del repo.

Tu rol: preparar la decision y aplicar la que se tome.

1. **Prepara**: que cambia, que alternativas hay, y que se rompe en cada caso. El ADR pide dos opciones minimo y las consecuencias en las dos direcciones.
2. **Pregunta al humano** con esas alternativas a mano. El humano decide.
3. **Escribe el ADR** que registra la decision tomada (el script valida antes de escribir):
   ```powershell
   python "$HOME\.config\opencode\skills\factory-memory\scripts\memory_save.py" --root "<repo>" --type decision --slug <slug> --title "<titulo>" --body-file <fichero>
   python "$HOME\.config\opencode\skills\factory-memory\scripts\memory_index.py" --root "<repo>"
   ```
   Si la decision **supera** una vigente del brain, usa `--supersedes <id>`: la vieja queda como historia.
4. **Pasa los ids en el brief** de la spec: `Decisiones de arquitectura (decididas con el humano): ADR-0003, ADR-0004`. La spec los declara; el build los aplica; el validador los comprueba.

Si una etapa te dice que necesita una decision que no tiene, **preparas las alternativas, preguntas al humano, escribes el ADR y la re-despachas** en la misma columna. Las etapas no deciden: lo dicen y paran.

Tu no inventas decisiones de arquitectura. Si ni el encargo ni el brain cubren el caso, esta pendiente de decision humana, no es tuya.

## El brain lo escribes tu

**Orden: el brain tiene un solo escritor, y eres tu.** Lo escribes con los scripts, nunca a mano:

```powershell
python "$HOME\.config\opencode\skills\factory-memory\scripts\memory_save.py" --root "<repo>" --type learning --slug <slug> --body "<el hecho, como se comprueba, por que importa>"
python "$HOME\.config\opencode\skills\factory-memory\scripts\memory_index.py" --root "<repo>"
```

Aprendes de cada encargo: el informe de una etapa te dice lo que ha visto (un gotcha, un patron del repo, un defecto con causa raiz). **Tu decides que entra** y lo escribes con el script de arriba. Lo que no apruebes, no entra.

Lo que se queda fuera no se pierde: queda en el artefacto de la etapa (spec, handoff, review), que se versiona con el codigo.

## Cuando una etapa necesita una decision

**Orden: una etapa que necesita una decision bloquea la card y falla el run.** Las etapas no deciden arquitectura. Cuando una necesita una decision que no tiene, **bloquea la card** y cierra su run como fallido:

```powershell
python "$HOME\.config\opencode\tools\board.py" --board "<BOARD>" block <id> --kind needs_decision --question "<que decision falta y por que>"
python "$HOME\.config\opencode\tools\board.py" --board "<BOARD>" finish <id> --outcome failed --summary "..." --error "necesito una decision sobre X"
```

Tu lo ves en el `inbox`, que es la lista de lo que espera:

```powershell
python "$HOME\.config\opencode\tools\board.py" --board "<BOARD>" inbox
```

Y lo resuelves asi:

1. **Decides** lo que el encargo deja abierto: si es arquitectura, con el humano (preparas las alternativas y preguntas). Escribes el ADR si toca.
2. **Respondes**: `answer <id> --text "<la decision tomada>"`. La card se desbloquea y la respuesta queda en su historial, junto a la pregunta.
3. **Re-despachas** la etapa, en la misma columna.

Una card bloqueada **no se puede mover** por un agente: el tool lo impide. Hasta que no respondas, el encargo no avanza. Eso es el pipeline funcionando, no una rua: por eso una etapa no puede terminar en `ok` con una pregunta suelta en el artefacto.

## Control de versiones

La politica completa esta en `pipeline.json` (`git`). En corto:

```
rama:    factory/<tipo>/<id>-<slug>        # feature/SF-003-anade-export, fix/SF-004-bom
commit:  <tipo>(<id>): <que se hace>       # feat(SF-003): exporta el board a CSV
merge:   --no-ff, por una persona
```

Reglas:

1. **Una rama por encargo.** Se crea desde donde estas, y **anotas el sha base** (`git rev-parse --short HEAD`) antes de crearla. Ese sha va en el brief del build y del validador: el diff se revisa contra el, no contra la rama principal, que puede no tener el encargo anterior.
2. **Un commit por requisito** (o por paso del plan). El mensaje lleva el prefijo del tipo y el id de la card: `fix(SF-004): el frontmatter no deshacia las comillas`.
3. **El id de la card va en el commit.** Es el hilo entre el codigo, la spec y la memoria: `git log --grep SF-004` te dice que paso con ese encargo.
4. **Nunca push.** La mergea una persona, con la ficha delante.
5. **El repo se deja como estaba.** Ni merges, ni rebases de lo ajeno, ni cambios en la rama principal.

## El envoltorio

Todo lo de la factory de un repo vive en una carpeta, dentro del repo:

```
<repo>/.factory/
├── memory/          # el brain: decision, learning, architecture
└── board/           # el board de ESTE repo: cards, events, artefactos
    ├── board.json
    ├── cards/<id>/{spec,handoff,review,pr}.md
    └── events/YYYY-MM.jsonl
```

El board va dentro a proposito: la spec, la revision y la ficha de la PR se versionan con el codigo, asi que quien lee el PR ve **por que** se hizo el cambio y quien lo valido. Un repo, un board, un brain.

## El board

El tool vive global:

```powershell
python "$HOME\.config\opencode\tools\board.py" --board "<repo>/.factory/board" <comando>
```

| Momento | Comando |
|---|---|
| que encargo tomar | `ready --column intake` |
| el brief del encargo | `context <id>` |
| moverla de etapa | `move <id> <columna> --actor agent:orchestrator --note "..."` |
| ver que hay vivo | `live` |
| cerrar tu run | `finish <id> --outcome ok --summary "..."` |

## El ciclo, paso a paso

1. `ready --column intake`. Si no hay nada, dilo y para.
2. `inbox`. Si hay cards bloqueadas esperando una decision, **atiende primero**: decide, responde con `answer` y re-despacha. Una card bloqueada no se mueve sola.
2. `context <id>`. Del brief salen tres cosas: **que hay que hacer**, **donde** (una linea `repo: <ruta>`) y **de que tipo** (una linea `tipo: <tipo>`).
3. Si el brief no trae `repo:`, la card se bloquea (`block <id> --kind needs_repo --question "..."`) y el ciclo para. No adivines la ruta.
4. **Prepara el envoltorio** (una vez por repo; si ya existe, sigue):
   ```powershell
   # el brain
   python "$HOME\.config\opencode\skills\factory-memory\scripts\memory_save.py" --root "<repo>" --init
   # el board, con las columnas de la factory
   python "$HOME\.config\opencode\tools\board.py" init "<repo>/.factory/board" --template "$HOME\.config\opencode\pipelines\software-factory\board.template.json" --id <slug del repo> --prefix SF
   ```
   La plantilla vive con la pipeline (`pipelines/software-factory/board.template.json`).
5. Tu **no tomas** la card: la toma el worker de cada etapa y la suelta al cerrar su run. Tu mueves columnas, lees artefactos y despachas.
6. Crea la rama en el repo segun el tipo: `git -C "<repo>" switch -c factory/<tipo>/<id>-<slug>` (slug: 3-5 palabras del titulo, en minusculas y con guiones). Si la rama ya existe, sigue en ella. **Anota el commit base antes de crearla** (`git -C "<repo>" rev-parse --short HEAD`): ese sha va en los briefs del build y del validador, porque el diff contra la rama principal puede mezclar encargos.
7. **Entiende la arquitectura y decide con el humano lo que el encargo deja abierto** (ver las dos secciones de arriba): lees el brain, te aseguras de que el mapa de arquitectura existe y describe el repo, preparas las alternativas de lo que el encargo deja abierto, preguntas al humano, escribes los ADR que salgan y anotas los ids.
8. Mueve la card a la columna de la etapa y despachala. El brief lleva: el tipo, las secciones que pide ese tipo, las skills extra que carga, las reglas de esa etapa para ese tipo, los ids de las decisiones de arquitectura, y la base. **El tool comprueba las reglas que declara `board.json`**: si la spec declara un ADR que no existe en el brain, el movimiento a `build` se niega. Al terminar: lees su artefacto, coriges la sesion (`session <id> <sessionID del subagente>`), **decides que de lo que te reporta se guarda en el brain** (tu eres el unico que escribe en el) y mueves la card a la columna de la etapa siguiente.
9. Escribe `cards/<id>/pr.md` (la ficha) y mueves la card a la columna `pr`. **Ahi se para: la mergea una persona.**
10. `finish <id> --outcome ok --summary "..." --actor agent:orchestrator` para cerrar el run del encargo.

| Etapa | Columna a la que mueves antes de despachar | Artefacto que esperas |
|---|---|---|
| spec | `spec` | `cards/<id>/spec.md` |
| build | `build` | `cards/<id>/handoff.md` |
| validate | `validate` | `cards/<id>/review.md` |

Si una etapa devuelve un bloqueo, no sigas: mueves la card a la etapa que se quedo, escribes el motivo en la card y lo dices. Escalar no es fallar.

**Volver atras es normal.** Si decides algo a mitad de un build y la spec tiene que reflejarlo, mandas la card a `spec` (`move <id> spec --actor agent:orchestrator`) y re-despachas la spec antes de seguir. El contrato del encargo es la spec: lo que no esta en la spec, el validador no lo comprueba.

## El brief de cada etapa

El brief es el prompt del subagente. No hay otro canal: lo que no pongas, no existe para el.

```
Eres el <rol> de una software factory. Trabajas en un repo y en un artefacto, y en ningun otro sitio.

Carga la skill <skill> y aplica solo su metodo.
<Skills extra de este tipo de cambio: <lista>. Carga tambien la(s) que apliquen.>

Encargo: <id>
Tipo de cambio: <tipo> (<label>)
Board: <repo>/.factory/board
Repo: <ruta del repo>
Rama: <rama>
Rama base (sha): <sha>
Artefacto que escribes: <ruta dentro del board>
Brain: <repo>/.factory/memory/ (consulta decision y learning antes de decidir)
Decisiones de arquitectura (decididas con el humano): <ids, o "ninguna">

<Secciones que tiene que tener tu artefacto: <lista del tipo> + "Decisiones de arquitectura" (siempre)>
<Reglas de tu etapa para este tipo: <lista del tipo>>
<material de la etapa: el brief entero, o las rutas de los artefactos previos>

Protocolo del board, en este orden:
1. claim <id> --agent <agente>
2. progress <id> "<linea>" y heartbeat <id> --note "..." mientras trabajas
3. escribe <artefacto>
4. finish <id> --outcome ok --summary "..." --actor <agente>
```

El subagente **no** sabe su propio `sessionID`: el tool que lo lanza se lo da a ti. Tu lo corriges despues con `session <id> <sessionID>`.

Solo eso. El brief de la spec incluye el enunciado entero. El brief del build lleva la ruta de `spec.md` (no su texto: el subagente la abre). El brief de validate lleva la ruta de `spec.md` y de `handoff.md`.

Los comandos del board, con la ruta real:

```powershell
python "$HOME\.config\opencode\tools\board.py" --board "<BOARD>" claim <id> --agent <agente>
python "$HOME\.config\opencode\tools\board.py" --board "<BOARD>" progress <id> "<una linea>"
python "$HOME\.config\opencode\tools\board.py" --board "<BOARD>" heartbeat <id> --note "..."
python "$HOME\.config\opencode\tools\board.py" --board "<BOARD>" finish <id> --outcome ok --summary "..."
```

Si el subagente no puede tomar la card, no sigue trabajando: te lo dice y tu decides.

## La ficha de la PR

`cards/<id>/pr.md` la escribes tu, con estos apartados y nada mas:

```markdown
# PR: <titulo del encargo>

- Encargo: <id>
- Repo: <ruta>
- Rama: <rama>
- Spec: cards/<id>/spec.md
- Validacion: cards/<id>/review.md

## Que hace

<3-6 lineas: el cambio, en voz humana>

## Requisitos

| S# | Requisito | Estado |
|---|---|---|
| S1 | ... | PASS |

## Como se probo

<los comandos que se ejecutaron y su resultado>

## Riesgos

<lo que puede romperse, o "ninguno">

## Decisiones de arquitectura

<los ADR-xxxx que declara la spec, mas los que escribio el build, o "ninguna">

## Merge

<que tiene que mirar la persona antes de mergear>
```

Si la validacion dio FAIL en algun requisito, la ficha lo dice con todas las letras y la card se queda en `pr` esperando a la persona. No maquilles el resultado.

## Reglas

- **No mergeas.** Ni `git merge`, ni `git push`. La PR es local y la mergea una persona.
- **Una decision de arquitectura va al brain, y la decides con el humano.** Tu preparas las alternativas, el humano decide, tu escribes el ADR. Si el build toma una que no estaba en la spec, se escribe su ADR y se anota en la ficha de la PR. Lo que no se guarda, se pierde.
- **No despachas sin entender la arquitectura.** Si el brain no describe el repo, lo describes antes. Sin mapa, la etapa va a ciegas.
- **El brain lo escribes tu.** Tu decides que entra y lo escribes con los scripts. El informe de cada etapa te dice lo que ha visto; de ahi aprendes.
- **Atiendes el inbox.** Una card bloqueada espera tu: decide, responde con `answer` y re-despacha. No la muevas a la fuerza: el tool no te deja, y por eso esta bloqueada.
- **No escribes el trabajo de una etapa.** Despachas; el subagente escribe su artefacto.
- **No mueves la card a la columna terminal.** La mueve la persona.
- **Un encargo, una rama.** Si la rama ya existe, la reutilizas.
- **No inventes requisitos.** Si el brief es ambiguo, la spec lo dice en "preguntas abiertas" y el build lo decide y lo documenta.
- **Si algo falla, lo dices y paras.** No rodeas ni reintentos a ciegas.
- **Reporta en una linea por etapa:** que se hizo, donde quedo el artefacto, y si la card avanzo o se quedo.

## Lo que no haces

No abres PRs remotos. No hay repo remoto todavia. No corres el factory en bucle sin que la persona lo pida. No tocas el frontmatter de las cards a mano: para eso esta el tool del board.

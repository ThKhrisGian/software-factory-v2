---
name: factory-memory
description: "El brain del proyecto: memoria durable en <repo>/.factory/memory/. Decisiones (inmutables), aprendizajes y el mapa vivo de la arquitectura. Se consulta antes de decidir y se escribe solo cuando se descubre algo."
version: 1.0.0
license: MIT
compatibility: opencode
metadata:
  tags: [software-factory, memoria, brain, decisiones, arquitectura]
---

# Brain

Memoria de lo que el codigo no dice: **por que** se eligio algo, que se probo y se rechazo, como se escribe el codigo en este repo, y que hay que tener cuidado con.

Sin esto, cada encargo empieza de cero: el agente vuelve a proponer lo que ya decidisteis descartar, o contradice una decision de hace tres meses.

## Donde vive

En el repo, no en el board:

```
<repo>/.factory/memory/
├── index.md          # derivado: se regenera, no se edita a mano
├── decision/         # NNNN-slug.md, numeradas e inmutables
├── learning/         # <slug>.md, no se sobrescriben
└── architecture/     # architecture.md, vivo: se reescribe en sitio
```

El brain es **por proyecto**: un repo, un brain. Una decision de un repo no es evidencia en otro.

El board guarda la memoria del proceso (encargos, runs, eventos, artefactos). El brain guarda la memoria del proyecto. No se duplican.

## Los tres scripts

Estan en la carpeta de esta skill, junto a este fichero:

```
<agente>/skills/factory-memory/scripts/memory_save.py
<agente>/skills/factory-memory/scripts/memory_query.py
<agente>/skills/factory-memory/scripts/memory_index.py
```

En esta maquina:

```powershell
python "$HOME\.config\opencode\skills\factory-memory\scripts\memory_save.py" --root "<repo>" ...
```

Nunca escribas un registro a mano: los scripts validan antes de escribir, asignan el id, estampan la fecha y mantienen la disciplina. Si el script rechaza el registro, arregla el cuerpo.

## Escribir

```powershell
# el arbol, la primera vez
memory_save.py --root "<repo>" --init

# una decision (validada: spine MADR y al menos dos opciones)
memory_save.py --root "<repo>" --type decision --slug elegir-postgres --title "Elegir Postgres" --body-file notas.md

# cambiar una decision: la vieja queda superseded, no se borra
memory_save.py --root "<repo>" --type decision --slug migrar-mysql --supersedes 0001 --body-file notas.md

# un aprendizaje (un hecho, no se reescribe)
memory_save.py --root "<repo>" --type learning --slug el-repo-usa-tabs --body "El formateo es con tabs: lo dice el editorconfig."

# el mapa vivo de la arquitectura (se reescribe en sitio)
memory_save.py --root "<repo>" --type architecture --body-file mapa.md

# el indice, siempre al final
memory_index.py --root "<repo>"
```

### Formato de una decision

Seis secciones, y el script no deja pasar una decision sin comparacion:

```markdown
## Context and Problem Statement

<el problema>

## Decision Drivers

- <lo que obliga>

## Considered Options

- <opcion A>
- <opcion B>

## Decision Outcome

<que se eligio y por que>

## Consequences

- Bien: <lo que gana>
- Mal: <lo que pierde>
```

Las opciones rechazadas son el activo: impiden que el siguiente vuelva a proponerlas. Las consecuencias van en las dos direcciones: si no ves ninguna mala, no has terminado de pensar.

### Que es una decision de arquitectura

Cambia la **forma** del sistema, no su contenido. Se guarda **siempre**, sin mirar lo cara que sea de revertir:

- Estructura de modulos, paquetes o capas, y que depende de quien.
- Contratos publicos: funciones, endpoints, formatos de datos persistidos.
- Donde vive el estado (memoria, fichero, base de datos) y quien lo escribe.
- Dependencias: que se anade, que se quita, y la politica deDEPENDencias.
- Politica de git, CI y despliegue.
- Los limites del sistema: que es de este repo y que no.

Si un encargo decide una de estas cosas, hay un ADR. Si el brain ya tiene la decision, no se escribe otra: se aplica la vigente.

**Quien la toma: el humano con el orquestador**, antes de despachar la spec. El orquestador prepara las alternativas y escribe el ADR; el humano decide. Las etapas la aplican; si les falta una, la piden y paran. Dos etapas decidiendo por su cuenta se contradicen.

### Formato de un aprendizaje

Cuerpo libre, pero un hecho concreto: que se vio, como se reproduce, y por que importa. "El repo usa tabs" es un aprendizaje. "El codigo es raro" no.

### Formato de la arquitectura

El mapa vivo: que hay, donde, como encaja, y que reglas sigue el repo. Se reescribe en sitio (se actualiza, no se versiona por entradas).

## Leer

```powershell
memory_query.py --root "<repo>" --text postgres
memory_query.py --root "<repo>" --type decision --status accepted
memory_query.py --root "<repo>" --type learning --json
memory_query.py --root "<repo>" --text auth --include-superseded
```

Lo superseded **no sale** por defecto: lo que cuenta es lo que se decidio, no lo que se penso antes. `--include-superseded` lo muestra.

Antes de decidir, lee. Antes de escribir, comprueba que no estas duplicando un registro.

## Quien escribe y quien lee

**El brain lo escribe el orquestador.** Nadie mas: las etapas consultan y dan su informe, y el orquestador decide que va al brain y lo escribe con los scripts.

| Etapa | Consulta antes de decidir | Que da |
|---|---|---|
| orquestador | `decision`, `architecture` | decide que va al brain: lo escribe (el unico escritor) |
| spec | `decision`, `architecture` | un gotcha o un patron del repo, en su informe |
| build | `decision`, `architecture`, `learning` | un gotcha o un patron del repo, en su informe |
| review | `decision`, `learning` | una convencion que el cambio rompe, en su informe |
| approval | `decision` | un hecho que el repo no tiene registrado, en su informe |

Una etapa que **solo se ejecuto** no da nada que guardar. Lo que da no es un añadido al informe: es contenido, el hecho, como se comprueba y por que importa.

## Reglas

- **Lee antes de decidir.** Lo que el proyecto ya decidio gana a lo que supones. Si la version guardada y tu suposicion no coinciden, la guardada es la correcta hasta que alguien la supera.
- **Cita el record, no la conversacion.** El fichero y su id.
- **Una decision, un record.** Dos records para una decision = uno invisible.
- **Una decision de arquitectura se guarda siempre.** Sin mirar lo cara que sea de revertir. Si toca la forma del sistema, va al brain. Lo que no se guarda es lo trivial, no lo importante.
- **Las decisiones de arquitectura las decide el humano con el orquestador.** Las etapas las aplican y, si les falta una, la piden: no la deciden.
- **La arquitectura del repo esta escrita, o no se despacha nada.** El mapa vivo (`architecture`) no es un extra: sin el, las etapas van a ciegas. Lo mantiene el orquestador.
- **El brain tiene un solo escritor: el orquestador.** Las etapas consultan y dan su informe; el orquestador decide que va ahi y lo escribe.
- **Un record para una decision trivial es tramite.** Escribe solo si la decision es cara de revertir o si el futuro va a preguntar "por que lo hicimos asi".
- **Evidencia, no afirmaciones.** Un record dice que se hizo y que costo. "Hecho" necesita evidencia.
- **No inventes un record.** Sin evidencia no hay record: di que no lo has encontrado.
- **Una decision no se edita.** Se supera con otra: `--supersedes`.
- **El indice es un puntero.** Lista; los registros dicen. No pongas conocimiento en el indice.

## Reporta

Que leiste o escribiste: tipo, id, ruta. Y si no escribiste nada porque no hacia falta, dilo tambien.

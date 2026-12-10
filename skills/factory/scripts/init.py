#!/usr/bin/env python3
"""Prepara la factory en un repo: git, brain, board, AGENTS.md, README.md y la memoria inicial.

Lo llama el orquestador (o la persona que hace de orquestador). El brain sigue
teniendo un solo escritor: las escrituras pasan por memory_save.py, nunca a mano.

Es idempotente: se puede repetir. Nunca sobrescribe un fichero que ya existe
(README.md, AGENTS.md, el mapa de arquitectura), nunca hace push y nunca toca
la configuracion de git de la maquina.

Uso:
  init.py --repo <ruta> [--dry-run]
  init.py --repo <ruta> --board-tool <board.py> --template <board.template.json>
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
from datetime import date
from pathlib import Path

COLLECTION = Path(__file__).resolve().parents[3]
SCRIPTS = COLLECTION / "skills" / "factory-memory" / "scripts"
SAVE = SCRIPTS / "memory_save.py"
INDEX = SCRIPTS / "memory_index.py"
TEMPLATE_REL = Path("pipelines") / "software-factory" / "board.template.json"

NOISE_GITIGNORE = """# La memoria de la factory dentro del repo: el expediente se versiona, la bitacora no.
board/cards/*.md
board/events/
memory/index.md
"""

AGENTS_MD = """# AGENTS.md

Este repo lo trabaja una software factory: un encargo entra por el board, se
construye, se revisa y se mergea en local.

## Donde vive la factory

| Que | Donde |
|---|---|
| el brain: memoria del proyecto (decisiones, aprendizajes, mapa) | `.factory/memory/` |
| el board: encargos, runs y artefactos | `.factory/board/` |
| las etapas, columnas y agentes | la pipeline `software-factory` (la skill `factory`) |

## Las reglas

No estan aqui: estan en el alma de cada agente (`agents/<rol>.md` y
`skills/factory-<etapa>/SKILL.md`). Este fichero las documenta, no las aplica.

1. El brain se consulta **antes** de decidir, y se escribe con los scripts.
2. La arquitectura ya esta decidida: se usa. Cambiarla es decision del humano
   con el orquestador, y se guarda como ADR.
3. Una rama por encargo, un commit por requisito, el id de la card en el commit.
   Nunca push.
4. Los artefactos del encargo (spec, handoff, informes, ficha) viajan con el codigo.
5. El estado de todo esta en el board. Nada en variables ni en la cabeza de nadie.

## Como se trabaja

- El orquestador es el agente principal: la skill `factory`.
- El tool del board (`board.py`) es el unico que escribe el frontmatter de las cards.
- La memoria se consulta con `memory_query.py` y se escribe con `memory_save.py`.
"""

README_MD = """# {name}

{desc}

## Como se trabaja

Este repo lo trabaja una software factory: los encargos entran por
`.factory/board/` y salen como una merge en local.

- Brain del proyecto: `.factory/memory/` (decisiones, aprendizajes, mapa).
- Board: `.factory/board/` (encargos, runs y artefactos).

## Comandos

{pruebas}

## Documentacion

- `AGENTS.md`: donde vive la factory y que reglas se aplican.
"""

STACKS = [
    ("Python", ["pyproject.toml", "setup.py", "setup.cfg", "requirements.txt", "Pipfile"]),
    ("Node", ["package.json"]),
    ("Go", ["go.mod"]),
    ("Rust", ["Cargo.toml"]),
    (".NET", ["*.csproj", "*.fsproj", "*.sln"]),
    ("Java", ["pom.xml", "build.gradle", "build.gradle.kts"]),
    ("PHP", ["composer.json"]),
    ("Ruby", ["Gemfile"]),
]

ENTRY_NAMES = ["main.py", "app.py", "__main__.py", "cli.py", "server.py", "manage.py",
                "main.js", "index.js", "server.js", "main.go", "main.rs",
                "Program.cs", "index.php", "manage.py"]
ENTRY_DIRS = ["src", "app", "cmd", "lib", "server", "api"]
EXT_STACK = {".py": "Python", ".js": "Node", ".ts": "Node", ".tsx": "Node",
             ".jsx": "Node", ".go": "Go", ".rs": "Rust", ".cs": ".NET",
             ".java": "Java", ".php": "PHP", ".rb": "Ruby"}
NOISE = {".git", ".factory", "node_modules", ".venv", "venv", "env", "__pycache__",
         "dist", "build", "target", ".next", ".cache", ".idea", ".vscode",
         ".pytest_cache", ".mypy_cache", "coverage", ".tox"}


def die(msg: str) -> "None":
    print(f"error: {msg}", file=sys.stderr)
    raise SystemExit(1)


def slug(text: str) -> str:
    out = re.sub(r"[^a-zA-Z0-9]+", "-", text.strip().lower()).strip("-")
    return out or "repo"


def run(cmd: list[str], cwd: Path | None = None):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8",
                          errors="replace", cwd=str(cwd) if cwd else None)


def git(root: Path, *args: str):
    return run(["git", "-C", str(root), *args])


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8-sig", errors="replace")
    except OSError:
        return ""


def code_files(root: Path) -> list[Path]:
    out = []
    for path in root.rglob("*"):
        if not path.is_file() or path.suffix not in EXT_STACK:
            continue
        if any(part in NOISE or part.startswith(".") for part in path.parts):
            continue
        out.append(path)
    return out


def detect_stack(root: Path) -> list[tuple[str, str]]:
    out = []
    for language, signals in STACKS:
        for signal in signals:
            if "*" in signal:
                if list(root.glob(signal)):
                    out.append((language, signal))
                    break
            elif (root / signal).is_file():
                out.append((language, signal))
                break
    if out:
        return out
    # Sin manifiesto: el stack se deduce de los ficheros de codigo.
    counts: dict[str, int] = {}
    for path in code_files(root):
        counts[path.suffix] = counts.get(path.suffix, 0) + 1
    if counts:
        suffix = sorted(counts, key=lambda s: (-counts[s], s))[0]
        out.append((EXT_STACK[suffix], f"ficheros {suffix}"))
    return out


def detect_entries(root: Path) -> list[str]:
    out = []
    for name in ENTRY_NAMES:
        if (root / name).is_file():
            out.append(f"`{name}`")
    for folder in ENTRY_DIRS:
        if (root / folder).is_dir():
            out.append(f"`{folder}/`")
    package = root / "package.json"
    if package.is_file():
        try:
            data = json.loads(read_text(package) or "{}")
        except json.JSONDecodeError:
            data = {}
        main = data.get("main")
        if isinstance(main, str) and main:
            out.append(f"`{main}` (package.json)")
    return out


def detect_tests(root: Path) -> tuple[str | None, str | None]:
    package = root / "package.json"
    if package.is_file():
        try:
            scripts = json.loads(read_text(package) or "{}").get("scripts", {})
        except json.JSONDecodeError:
            scripts = {}
        if isinstance(scripts, dict) and scripts.get("test"):
            return str(scripts["test"]), "package.json (scripts.test)"
    if (root / "pytest.ini").is_file():
        return "pytest", "pytest.ini"
    if (root / "tox.ini").is_file():
        return "pytest", "tox.ini"
    pyproject = root / "pyproject.toml"
    if pyproject.is_file() and "[tool.pytest" in read_text(pyproject):
        return "pytest", "pyproject.toml"
    makefile = root / "Makefile"
    if makefile.is_file() and re.search(r"^test:", read_text(makefile), re.M):
        return "make test", "Makefile"
    workflows = root / ".github" / "workflows"
    if workflows.is_dir():
        known = ["pytest", "npm test", "npm run test", "go test", "dotnet test",
                 "mvn test", "cargo test", "bundle exec rspec"]
        for path in sorted(workflows.glob("*.y*ml")):
            text = read_text(path)
            for command in known:
                if command in text:
                    return command, f"{path.name} (workflow)"
    return None, None


def detect_layout(root: Path) -> list[str]:
    return sorted(f"`{p.name}/`" for p in root.iterdir()
                  if p.is_dir() and p.name not in NOISE and not p.name.startswith("."))


def has_code(root: Path) -> bool:
    return bool(code_files(root))


class Report:
    def __init__(self) -> None:
        self.rows: list[tuple[str, str]] = []

    def add(self, estado: str, texto: str) -> None:
        self.rows.append((estado, texto))

    def show(self) -> None:
        width = max((len(e) for e, _ in self.rows), default=0)
        for estado, texto in self.rows:
            print(f"  {estado:<{width}}  {texto}")


def find_board_tool(explicit: str) -> Path | None:
    if explicit:
        path = Path(explicit).expanduser()
        return path if path.is_file() else None
    home = Path.home()
    for candidate in (home / ".config" / "opencode" / "tools" / "board.py",
                      home / ".claude" / "tools" / "board.py"):
        if candidate.is_file():
            return candidate
    return None


def find_template(explicit: str) -> Path | None:
    if explicit:
        path = Path(explicit).expanduser()
        return path if path.is_file() else None
    for candidate in (COLLECTION / TEMPLATE_REL,
                      COLLECTION.parent / TEMPLATE_REL,
                      Path(__file__).resolve().parents[3] / TEMPLATE_REL):
        if candidate.is_file():
            return candidate
    return None


def save_memory(root: Path, tipo: str, slug_text: str, body: str, title: str = "") -> bool:
    """Escribe en el brain con memory_save.py. True si se escribio."""
    if not SAVE.is_file():
        return False
    with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False,
                                     encoding="utf-8") as handle:
        handle.write(body)
        path = handle.name
    args = [sys.executable, str(SAVE), "--root", str(root), "--type", tipo]
    if tipo != "architecture":
        args += ["--slug", slug_text]
    if title:
        args += ["--title", title]
    args += ["--body-file", path]
    res = run(args)
    Path(path).unlink(missing_ok=True)
    return res.returncode == 0


def build_map(root: Path, stack: list[tuple[str, str]], entries: list[str],
              tests: tuple[str | None, str | None], layout: list[str]) -> str:
    name = root.name
    languages = ", ".join(l for l, _ in stack) if stack else "sin stack deducido"
    lines = [
        "# Mapa del repo",
        "",
        f"Primera version, escrita por `init.py` el {date.today().isoformat()}. "
        "El orquestador la mantiene al dia: este fichero se reescribe, no se parchea.",
        "",
        "## Que es",
        "",
        f"{name}: {languages}.",
        "",
        "## Stack",
        "",
        "| Lenguaje | Senal |",
        "|---|---|",
    ]
    if stack:
        for language, signal in stack:
            lines.append(f"| {language} | `{signal}` |")
    else:
        lines.append("| (ninguno) | no hay manifiesto en el repo |")
    lines += ["", "## Como se entra", ""]
    if entries:
        lines += [f"- {e} (candidato)" for e in entries]
    else:
        lines.append("- no hay entradas obvias: mira el README y los scripts de arranque")
    lines += ["", "## Como se prueba", ""]
    if tests[0]:
        lines.append(f"- `{tests[0]}` (senal: {tests[1]})")
    else:
        lines.append("- el comando de pruebas no aparece en el repo: no se deduce")
    lines += ["", "## Como esta repartido", ""]
    if layout:
        lines += [f"- {item}" for item in layout]
    else:
        lines.append("- el repo esta vacio")
    lines += ["", "## Lo que el repo no dice", ""]
    if not tests[0]:
        lines.append("- como se corren las pruebas")
    lines.append("- las decisiones de arquitectura: las decide el humano con el orquestador")
    return "\n".join(lines) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repo", default="", help="repo donde preparar la factory")
    ap.add_argument("--dry-run", action="store_true", help="no escribe nada")
    ap.add_argument("--board-tool", default="", help="ruta de board.py")
    ap.add_argument("--template", default="", help="ruta de board.template.json")
    args = ap.parse_args()

    root = Path(args.repo).expanduser().resolve() if args.repo else Path.cwd().resolve()
    if not root.is_dir():
        die(f"no existe el repo: {root}")

    report = Report()
    print(f"factory para {root}")

    # --- git -----------------------------------------------------------
    if git(root, "rev-parse", "--git-dir").returncode != 0:
        if args.dry_run:
            report.add("git", "se haria git init")
        else:
            res = git(root, "init")
            if res.returncode != 0:
                report.add("git", f"git init fallo: {res.stderr.strip()[:120]}")
            else:
                report.add("git", "repo nuevo")
    else:
        report.add("git", "ya era repo")

    if git(root, "rev-parse", "--verify", "HEAD").returncode != 0:
        if args.dry_run:
            report.add("git", "se haria el commit base (no hay commits)")
        else:
            res = git(root, "commit", "--allow-empty", "-m", "chore: base del repo")
            if res.returncode == 0:
                sha = git(root, "rev-parse", "--short", "HEAD").stdout.strip()
                branch = git(root, "symbolic-ref", "--short", "HEAD").stdout.strip()
                report.add("git", f"commit base {sha} en {branch}")
            else:
                report.add("git", f"sin commit base: {res.stderr.strip().splitlines()[-1][:120] if res.stderr.strip() else 'git fallo'}")

    # --- brain ---------------------------------------------------------
    if not SAVE.is_file():
        report.add("brain", f"no se pudo crear: falta {SAVE}")
    elif args.dry_run:
        report.add("brain", "se haria .factory/memory/")
    else:
        res = run([sys.executable, str(SAVE), "--root", str(root), "--init"])
        if res.returncode == 0:
            report.add("brain", ".factory/memory/ (decision, learning, architecture)")
        else:
            report.add("brain", f"fallo: {res.stderr.strip()[:120]}")

    # --- board ---------------------------------------------------------
    board = root / ".factory" / "board"
    if (board / "board.json").is_file():
        report.add("board", "ya estaba")
    else:
        tool = find_board_tool(args.board_tool)
        template = find_template(args.template)
        if tool is None:
            report.add("board", "sin tool: instala agent-kanban y repite")
        elif template is None:
            report.add("board", "sin plantilla: pasa --template")
        elif args.dry_run:
            report.add("board", f"se haria con {tool.name}")
        else:
            res = run([sys.executable, str(tool), "init", str(board),
                       "--template", str(template), "--id", slug(root.name),
                       "--prefix", "SF"])
            if res.returncode == 0:
                report.add("board", f".factory/board/ (columnas de la pipeline)")
            else:
                report.add("board", f"fallo: {res.stderr.strip().splitlines()[-1][:120] if res.stderr.strip() else 'board.py fallo'}")

    # --- politica de ruido ---------------------------------------------
    noise = root / ".factory" / ".gitignore"
    if noise.is_file():
        report.add("ruido", "ya estaba")
    elif args.dry_run:
        report.add("ruido", "se haria .factory/.gitignore")
    else:
        noise.parent.mkdir(parents=True, exist_ok=True)
        noise.write_text(NOISE_GITIGNORE, encoding="utf-8")
        report.add("ruido", ".factory/.gitignore")

    # --- AGENTS.md -----------------------------------------------------
    agents = root / "AGENTS.md"
    if agents.is_file():
        report.add("AGENTS.md", "ya estaba (no se toca)")
    elif args.dry_run:
        report.add("AGENTS.md", "se haria")
    else:
        agents.write_text(AGENTS_MD, encoding="utf-8")
        report.add("AGENTS.md", "creado")

    # --- README.md -----------------------------------------------------
    readme = root / "README.md"
    stack = detect_stack(root)
    entries = detect_entries(root)
    tests = detect_tests(root)
    layout = detect_layout(root)
    if readme.is_file():
        report.add("README.md", "ya estaba (no se toca)")
    elif args.dry_run:
        report.add("README.md", "se haria")
    else:
        languages = ", ".join(l for l, _ in stack) if stack else "proyecto nuevo"
        pruebas = f"- Pruebas: `{tests[0]}`." if tests[0] else "- Pruebas: (por definir)."
        readme.write_text(
            README_MD.format(name=root.name, desc=f"Proyecto {languages}.",
                             pruebas=pruebas),
            encoding="utf-8")
        report.add("README.md", "creado")

    # --- memoria -------------------------------------------------------
    architecture = root / ".factory" / "memory" / "architecture" / "architecture.md"
    if architecture.is_file():
        report.add("memoria", "el mapa ya estaba (no se toca)")
    elif not has_code(root):
        report.add("memoria", "proyecto vacio: el mapa se escribe cuando tenga codigo")
    elif args.dry_run:
        report.add("memoria", "se haria el mapa y los aprendizajes")
    else:
        written = save_memory(root, "architecture", "architecture",
                              build_map(root, stack, entries, tests, layout),
                              title="Arquitectura")
        learnings = 0
        if stack:
            signals = ", ".join(s for _, s in stack)
            if save_memory(root, "learning", f"el-repo-usa-{slug(stack[0][0])}",
                           f"El repo es {stack[0][0]}. Se deduce de {signals}. "
                           "Importa: saber el stack antes de tocar nada."):
                learnings += 1
        if tests[0]:
            if save_memory(root, "learning", f"las-pruebas-coran-con-{slug(tests[0])}",
                           f"Las pruebas se corren con `{tests[0]}`. "
                           f"Señal: {tests[1]}. Importa: el builder tiene que saberlo."):
                learnings += 1
        report.add("memoria", f"mapa {'escrito' if written else 'no se pudo escribir'}"
                             f" + {learnings} aprendizaje(s)")

    # --- indice --------------------------------------------------------
    if INDEX.is_file() and not args.dry_run:
        run([sys.executable, str(INDEX), "--root", str(root)])

    print()
    report.show()
    print()
    print("Las decisiones de arquitectura no se inventan: las decides tu con el humano")
    print("y se guardan como ADR (memory_save.py --type decision).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

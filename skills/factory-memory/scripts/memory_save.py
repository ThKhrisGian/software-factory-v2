#!/usr/bin/env python3
"""Escribe un registro en el brain del proyecto: <repo>/.factory/memory/.

  decision     NNNN-slug.md, numerado e inmutable. Se cambia con --supersedes.
  learning     <slug>.md. No se sobrescribe: un aprendizaje es un hecho.
  architecture architecture.md, vivo: se reescribe en sitio.

El formato se valida ANTES de escribir. Un registro invalido no se escribe:
se arregla el cuerpo, no el script.

Uso:
  memory_save.py --init [--root <repo>]
  memory_save.py --type decision --slug elegir-postgres --title "..." --body-file d.md
  memory_save.py --type decision --slug migrar --supersedes 0001 --body "..."
  memory_save.py --type learning --slug api-paginacion --body "..."
  memory_save.py --type architecture --body-file mapa.md
"""

from __future__ import annotations

import argparse
import re
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from memory_common import (  # noqa: E402
    DECISION_SECTIONS,
    MEMORY_SUBPATH,
    TYPES,
    bullets,
    die,
    extract_section,
    find_root,
    render_frontmatter,
    slugify,
    split_frontmatter,
)


def validate_decision(body: str) -> None:
    missing = [s for s in DECISION_SECTIONS if extract_section(body, s) is None]
    if missing:
        die("decision: faltan secciones obligatorias: " + ", ".join(missing)
            + "\n  esperadas: " + ", ".join("## " + s for s in DECISION_SECTIONS))
    options = bullets(extract_section(body, "Considered Options") or "")
    if len(options) < 2:
        die("decision: 'Considered Options' necesita al menos dos opciones. "
            "Una decision sin comparacion no es una decision, es una suposicion.")
    if not bullets(extract_section(body, "Consequences") or ""):
        die("decision: 'Consequences' necesita al menos una linea. "
            "Si no ves ninguna consecuencia, no has terminado de pensar.")


def next_decision_id(folder: Path) -> str:
    highest = 0
    if folder.is_dir():
        for path in folder.glob("*.md"):
            m = re.match(r"(\d+)-", path.name)
            if m:
                highest = max(highest, int(m.group(1)))
    return f"{highest + 1:04d}"


def read_body(args) -> str:
    if args.body_file:
        path = Path(args.body_file).expanduser()
        if not path.is_file():
            die(f"no existe el fichero de cuerpo: {path}")
        body = path.read_text(encoding="utf-8-sig", errors="replace")
    else:
        body = args.body
    if not body.strip():
        die("el cuerpo esta vacio: un registro sin cuerpo no dice nada")
    return body.strip()


def supersede(memory: Path, old_id: str, new_id: str) -> Path:
    folder = memory / "decision"
    matches = [p for p in sorted(folder.glob("*.md")) if p.name.startswith(old_id + "-")]
    if not matches:
        die(f"no hay ninguna decision con id {old_id} en {folder}")
    path = matches[0]
    fields, body = split_frontmatter(path.read_text(encoding="utf-8", errors="replace"))
    fields["status"] = f"superseded by ADR-{new_id}"
    path.write_text(render_frontmatter(fields, body), encoding="utf-8")
    return path


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=None, help="repo donde vive el brain")
    ap.add_argument("--init", action="store_true", help="crea el arbol del brain")
    ap.add_argument("--type", choices=sorted(TYPES))
    ap.add_argument("--slug", default="")
    ap.add_argument("--title", default="")
    ap.add_argument("--status", default="accepted")
    ap.add_argument("--body", default="")
    ap.add_argument("--body-file", default="")
    ap.add_argument("--supersedes", default="", help="id de la decision a la que sustituye")
    args = ap.parse_args()

    root = find_root(Path.cwd(), args.root, create=args.init)
    memory = root / MEMORY_SUBPATH

    if args.init:
        memory.mkdir(parents=True, exist_ok=True)
        for folder, _mode in TYPES.values():
            (memory / folder).mkdir(parents=True, exist_ok=True)
        print(f"brain inicializado en {memory}")
        return 0

    if not args.type:
        die("falta --type (decision, learning o architecture)")
    folder, mode = TYPES[args.type]
    target = memory / folder
    target.mkdir(parents=True, exist_ok=True)
    body = read_body(args)

    if mode == "living":
        path = target / "architecture.md"
        record_id = "architecture"
        if not args.slug:
            args.slug = "architecture"
        title = args.title or "Arquitectura"
    else:
        if not args.slug:
            die(f"--slug es obligatorio para el tipo '{args.type}'")
        slug = slugify(args.slug)
        if mode == "numbered":
            record_id = next_decision_id(target)
            path = target / f"{record_id}-{slug}.md"
        else:
            record_id = f"{args.type}-{slug}"
            path = target / f"{slug}.md"
        title = args.title or slug
        if path.exists():
            die(f"{path.name} ya existe: los registros no se sobrescriben")

    if args.type == "decision":
        validate_decision(body)
        if args.supersedes:
            body = body.rstrip() + f"\n\nSupersedes ADR-{args.supersedes}.\n"

    fields = {
        "type": args.type,
        "title": title,
        "id": record_id,
        "date": date.today().isoformat(),
        "status": args.status,
    }
    path.write_text(render_frontmatter(fields, body), encoding="utf-8")

    if args.supersedes:
        old = supersede(memory, args.supersedes, record_id)
        print(f"superada: {old.name} -> status 'superseded by ADR-{record_id}'")

    print(f"escrito {path.relative_to(root).as_posix()}")
    print("  reconstruye el indice: memory_index.py --root <repo>")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Piezas comunes del brain del proyecto.

El brain vive en <repo>/.factory/memory/ y lo escriben scripts, no manos.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

MEMORY_SUBPATH = Path(".factory") / "memory"

# tipo -> (carpeta, modo)
#   numbered : NNNN-slug.md, numerado
#   unique   : <slug>.md, no se sobrescribe
#   living   : un solo archivo, se reescribe en sitio
TYPES = {
    "decision": ("decision", "numbered"),
    "learning": ("learning", "unique"),
    "architecture": ("architecture", "living"),
}

DECISION_SECTIONS = (
    "Context and Problem Statement",
    "Decision Drivers",
    "Considered Options",
    "Decision Outcome",
    "Consequences",
)


def die(msg: str) -> "None":
    print(f"error: {msg}", file=sys.stderr)
    raise SystemExit(1)


def slugify(text: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", text.strip().lower()).strip("-")
    return slug or "untitled"


def find_root(start: Path, explicit: str | None, create: bool = False) -> Path:
    """El repo del brain: el que digan, o el primero hacia arriba que lo tenga."""
    if explicit:
        candidate = Path(explicit).expanduser()
        if not candidate.is_dir():
            die(f"no existe el repo: {candidate}")
        return candidate.resolve()
    cur = start.resolve()
    for candidate in [cur, *cur.parents]:
        if (candidate / MEMORY_SUBPATH).is_dir():
            return candidate
    if create:
        return cur
    die(f"no encuentro {MEMORY_SUBPATH.as_posix()} hacia arriba desde {cur}. "
        f"Usa --root o --init.")


def split_frontmatter(text: str) -> tuple[dict, str]:
    if not text.startswith("---"):
        return {}, text
    m = re.match(r"^---[ \t]*\r?\n(.*?)\r?\n---[ \t]*\r?\n?", text, re.S)
    if not m:
        return {}, text
    fields = {}
    for line in m.group(1).splitlines():
        if not line.strip() or ":" not in line:
            continue
        key, _, value = line.partition(":")
        fields[key.strip()] = value.strip().strip('"')
    return fields, text[m.end():]


def render_frontmatter(fields: dict, body: str) -> str:
    lines = ["---"]
    for key, value in fields.items():
        if key == "title":
            lines.append(f'title: "{value}"')
        else:
            lines.append(f"{key}: {value}")
    lines.append("---")
    return "\n".join(lines) + "\n\n" + body.strip() + "\n"


def extract_section(body: str, name: str) -> str | None:
    m = re.search(rf"^##\s+{re.escape(name)}\s*$(.*?)(?=^##\s|\Z)", body, re.S | re.M)
    return m.group(1).strip() if m else None


def bullets(text: str) -> list[str]:
    return [l.strip() for l in text.splitlines() if l.strip().startswith("-")]


def records(memory: Path) -> list[dict]:
    """Todos los registros del brain, con sus campos y su ruta."""
    out = []
    if not memory.is_dir():
        return out
    for path in sorted(memory.rglob("*.md")):
        if path.name == "index.md":
            continue
        fields, body = split_frontmatter(path.read_text(encoding="utf-8-sig", errors="replace"))
        fields["_path"] = str(path)
        fields["_body"] = body
        fields["_rel"] = path.relative_to(memory).as_posix()
        out.append(fields)
    return out

#!/usr/bin/env python3
"""Reconstruye el indice del brain: <repo>/.factory/memory/index.md.

El indice es derivado: lista lo que hay, los registros dicen lo que significa.
Un solo proceso lo reconstruye, para que dos etapas que escriben a la vez no
se pisen en el mismo fichero.

Uso:
  memory_index.py --root <repo>
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from memory_common import MEMORY_SUBPATH, TYPES, die, find_root, records  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", default=None, help="repo donde vive el brain")
    args = ap.parse_args()

    root = find_root(Path.cwd(), args.root)
    memory = root / MEMORY_SUBPATH
    if not memory.is_dir():
        die(f"este repo no tiene brain: {MEMORY_SUBPATH.as_posix()} no existe en {root}. "
            "Inicializalo con memory_save.py --init.")
    all_records = records(memory)

    lines = [
        "# Indice del brain",
        "",
        "Derivado de los registros en disco. Se regenera con `memory_index.py`; no se edita a mano.",
        "",
    ]
    total = 0
    for kind in sorted(TYPES):
        rows = [r for r in all_records if r.get("type") == kind]
        total += len(rows)
        lines.append(f"## {kind}")
        lines.append("")
        if not rows:
            lines.append("_sin registros_")
            lines.append("")
            continue
        lines.append("| id | titulo | status | fecha | ruta |")
        lines.append("|---|---|---|---|---|")
        for row in rows:
            lines.append(f"| {row.get('id', '')} | {row.get('title', '')} | "
                         f"{row.get('status', '')} | {row.get('date', '')} | "
                         f"`{row['_rel']}` |")
        lines.append("")

    index = memory / "index.md"
    index.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    print(f"indexados {total} registro(s) -> {index}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

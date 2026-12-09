#!/usr/bin/env python3
"""Busca en el brain del proyecto.

Por defecto no salen los registros superados: lo que cuenta es lo que se
decidio, no lo que se penso antes.

Uso:
  memory_query.py --root <repo> --text postgres
  memory_query.py --root <repo> --type decision --status accepted
  memory_query.py --root <repo> --type learning --json
  memory_query.py --root <repo> --text auth --include-superseded
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from memory_common import MEMORY_SUBPATH, die, find_root, records  # noqa: E402


def is_superseded(record: dict) -> bool:
    return str(record.get("status", "")).startswith("superseded")


def id_matches(record_id: str, wanted: str) -> bool:
    """Compara ids de decision: '0002' y 'ADR-0002' son el mismo."""
    wanted = wanted.strip()
    if wanted.lower().startswith("adr-"):
        wanted = wanted[4:]
    return record_id == wanted


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=None, help="repo donde vive el brain")
    ap.add_argument("--text", default="", help="busca este texto en los registros")
    ap.add_argument("--type", default="", help="filtra por tipo")
    ap.add_argument("--status", default="", help="filtra por status")
    ap.add_argument("--id", default="", help="filtra por id (0002 o ADR-0002)")
    ap.add_argument("--include-superseded", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--body", action="store_true", help="muestra el cuerpo entero")
    args = ap.parse_args()

    root = find_root(Path.cwd(), args.root)
    memory = root / MEMORY_SUBPATH
    if not memory.is_dir():
        die(f"este repo no tiene brain: {MEMORY_SUBPATH.as_posix()} no existe en {root}. "
            "Inicializalo con memory_save.py --init.")
    found = []
    for record in records(memory):
        if args.type and record.get("type") != args.type:
            continue
        if args.status and record.get("status") != args.status:
            continue
        if args.id and not id_matches(str(record.get("id", "")), args.id):
            continue
        if is_superseded(record) and not args.include_superseded:
            continue
        if args.text:
            haystack = (record.get("_body", "") + " " + record.get("title", "")).lower()
            if args.text.lower() not in haystack:
                continue
        found.append(record)

    if args.json:
        print(json.dumps([{k: v for k, v in r.items() if not k.startswith("_")} |
                          {"path": r["_rel"]} for r in found], ensure_ascii=False, indent=2))
        return 0

    if not found:
        print("sin registros")
        return 0
    for record in found:
        print(f"{record.get('type', '?'):12} {record.get('id', '?'):18} "
              f"{record.get('title', '')} [{record.get('status', '')}]")
        print(f"             {record['_rel']}")
        body = record.get("_body", "").strip()
        if args.body:
            print(body)
        else:
            snippet = " ".join(body.split())
            print(f"             {snippet[:160]}")
        print()
    print(f"{len(found)} registro(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

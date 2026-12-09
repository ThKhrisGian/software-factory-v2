#!/usr/bin/env python3
"""Instala los agentes y las skills de la software factory en un agente.

Los agentes van a `<agente>/agents/` y las skills a `<agente>/skills/`. Un solo
proceso: el tool del board ya es global y no se toca.

Uso:
  install.py --list
  install.py --agent opencode [--dry-run]
  install.py --agent opencode --uninstall
"""

from __future__ import annotations

import argparse
import os
import shutil
import sys
from pathlib import Path

COLLECTION = Path(__file__).resolve().parent
AGENTS_DIR = COLLECTION / "agents"
SKILLS_DIR = COLLECTION / "skills"
PIPELINES_DIR = COLLECTION / "pipelines"

# El orquestador es el agente principal: el que lanza la factory. No se
# instala como subagente.
NOT_INSTALLED = {"orchestrator.md"}

# Agentes que se retiraron de la coleccion: se limpian al instalar, para que
# no quede un subagente fantasma en el runtime.
RETIRED = {"validator.md"}

# Lo mismo con las skills.
RETIRED_SKILLS = {"factory-validate"}

AGENTS = {
    "opencode": {
        "label": "OpenCode",
        "agents": "~/.config/opencode/agents",
        "skills": "~/.config/opencode/skills",
        "pipelines": "~/.config/opencode/pipelines",
        "enabled": True,
    },
    "claude-code": {
        "label": "Claude Code",
        "agents": "~/.claude/agents",
        "skills": "~/.claude/skills",
        "pipelines": "~/.claude/pipelines",
        "enabled": False,
    },
}


def die(msg: str) -> "None":
    print(f"error: {msg}", file=sys.stderr)
    raise SystemExit(1)


def expand(path: str) -> Path:
    return Path(os.path.expandvars(path)).expanduser()


def agent_files() -> list[Path]:
    if not AGENTS_DIR.is_dir():
        return []
    return sorted(p for p in AGENTS_DIR.glob("*.md") if p.name not in NOT_INSTALLED)


def skill_dirs() -> list[Path]:
    if not SKILLS_DIR.is_dir():
        return []
    return sorted(p for p in SKILLS_DIR.iterdir() if (p / "SKILL.md").is_file())


def pipeline_dirs() -> list[Path]:
    if not PIPELINES_DIR.is_dir():
        return []
    return sorted(p for p in PIPELINES_DIR.iterdir() if (p / "pipeline.json").is_file())


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--agent", default="")
    ap.add_argument("--all", action="store_true", help="incluye los agentes apagados")
    ap.add_argument("--list", action="store_true", help="lista lo que se instala")
    ap.add_argument("--dry-run", action="store_true", help="no escribe nada")
    ap.add_argument("--uninstall", action="store_true", help="quita lo instalado")
    args = ap.parse_args()

    if args.list:
        print("agentes:")
        for path in agent_files():
            print(f"  {path.name:20} -> <agente>/agents/{path.name}")
        print("skills:")
        for path in skill_dirs():
            print(f"  {path.name:20} -> <agente>/skills/{path.name}/")
        print("pipelines:")
        for path in pipeline_dirs():
            print(f"  {path.name:20} -> <agente>/pipelines/{path.name}/")
        print()
        print("destinos:")
        for name, info in sorted(AGENTS.items()):
            flag = "habilitado" if info.get("enabled") else "apagado"
            print(f"  {name:12} {flag:11} {expand(info['agents'])} | {expand(info['skills'])} | {expand(info['pipelines'])}")
        return 0

    targets = []
    for name, info in sorted(AGENTS.items()):
        if args.agent and name != args.agent:
            continue
        if not args.agent and not args.all and not info.get("enabled"):
            continue
        targets.append((name, info))
    if not targets:
        die(f"ningun agente instalable para '{args.agent or 'todos'}'")

    for name, info in targets:
        agents_target = expand(info["agents"])
        skills_target = expand(info["skills"])
        for path in agent_files():
            destination = agents_target / path.name
            if args.uninstall:
                if destination.is_file():
                    destination.unlink()
                    print(f"  quitado {name:12} {destination}")
                continue
            if args.dry_run:
                print(f"  {path.name:20} -> {name:12} {destination}")
                continue
            agents_target.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, destination)
            print(f"  {path.name:20} -> {name:12} {destination}")
        for name_retired in sorted(RETIRED):
            destination = agents_target / name_retired
            if not destination.is_file():
                continue
            if args.uninstall or args.dry_run:
                print(f"  {name_retired:20} -> {name:12} (retirado)")
                continue
            destination.unlink()
            print(f"  {name_retired:20} -> {name:12} (retirado, borrado)")
        for path in skill_dirs():
            destination = skills_target / path.name
            if args.uninstall:
                if destination.is_dir():
                    shutil.rmtree(destination)
                    print(f"  quitado {name:12} {destination}")
                continue
            if args.dry_run:
                print(f"  {path.name:20} -> {name:12} {destination}/")
                continue
            skills_target.mkdir(parents=True, exist_ok=True)
            if destination.exists():
                shutil.rmtree(destination)
            shutil.copytree(path, destination)
            print(f"  {path.name:20} -> {name:12} {destination}/")
        for retired in sorted(RETIRED_SKILLS):
            destination = skills_target / retired
            if not destination.is_dir():
                continue
            if args.uninstall or args.dry_run:
                print(f"  {retired:20} -> {name:12} (retirada)")
                continue
            shutil.rmtree(destination)
            print(f"  {retired:20} -> {name:12} (retirada, borrada)")
        pipelines_target = expand(info["pipelines"])
        for path in pipeline_dirs():
            destination = pipelines_target / path.name
            if args.uninstall:
                if destination.is_dir():
                    shutil.rmtree(destination)
                    print(f"  quitado {name:12} {destination}")
                continue
            if args.dry_run:
                print(f"  {path.name:20} -> {name:12} {destination}/")
                continue
            pipelines_target.mkdir(parents=True, exist_ok=True)
            if destination.exists():
                shutil.rmtree(destination)
            shutil.copytree(path, destination)
            print(f"  {path.name:20} -> {name:12} {destination}/")

    print()
    print("La factory se lanza con la skill `factory`. El board es la memoria:")
    print("el tool global board.py, y un board con las columnas de la pipeline.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

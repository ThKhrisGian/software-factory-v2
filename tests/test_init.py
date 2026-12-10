"""Tests de init: dejar la factory lista en un repo.

stdlib unittest: la factory no depende de pytest.

Se prueba lo que la promesa de init sostiene:
- crea el envoltorio (brain, board, politica de ruido)
- inicia git y deja un commit base
- crea AGENTS.md y README.md solo si no existen
- no sobrescribe nada que ya exista
- llena la memoria con los hechos del repo, no con decisiones
- sin tool del board, sigue y lo dice

  python tests/test_init.py
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INIT = ROOT / "skills" / "factory" / "scripts" / "init.py"

FAKE_BOARD = """import json, pathlib, sys

args = sys.argv[1:]
if args and args[0] == "init":
    args = args[1:]
path = pathlib.Path(args[0])
path.mkdir(parents=True, exist_ok=True)
(path / "cards").mkdir(exist_ok=True)
(path / "events").mkdir(exist_ok=True)
(path / "board.json").write_text(json.dumps({"id": "x", "prefix": "SF"}))
"""


class InitCase(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="init-test-"))
        self.repo = self.tmp / "repo"
        self.repo.mkdir()
        self.gitconfig = self.tmp / "gitconfig"
        self.gitconfig.write_text(
            "[user]\n\tname = Test\n\temail = test@example.com\n"
            "[init]\n\tdefaultBranch = main\n",
            encoding="utf-8",
        )
        self.fake_board = self.tmp / "fake_board.py"
        self.fake_board.write_text(FAKE_BOARD, encoding="utf-8")
        self.env = os.environ.copy()
        self.env["GIT_CONFIG_GLOBAL"] = str(self.gitconfig)
        self.env["HOME"] = str(self.tmp)
        self.env["USERPROFILE"] = str(self.tmp)

    # --- ayudas -------------------------------------------------------

    def init(self, *args, board=True):
        argv = [sys.executable, str(INIT), "--repo", str(self.repo), *args]
        if board:
            argv += ["--board-tool", str(self.fake_board)]
        return subprocess.run(argv, capture_output=True, text=True,
                              encoding="utf-8", errors="replace", env=self.env)

    def git(self, *args):
        return subprocess.run(["git", "-C", str(self.repo), *args],
                              capture_output=True, text=True, encoding="utf-8",
                              errors="replace", env=self.env)

    def memory(self, *parts):
        return self.repo / ".factory" / "memory" / Path(*parts)


class TestWrapper(InitCase):
    def test_it_creates_the_wrapper(self):
        res = self.init()
        self.assertEqual(res.returncode, 0, res.stderr)
        for folder in ("decision", "learning", "architecture"):
            self.assertTrue(self.memory(folder).is_dir(), folder)
        self.assertTrue((self.repo / ".factory" / ".gitignore").is_file())
        self.assertTrue((self.repo / ".factory" / "board" / "board.json").is_file())

    def test_it_inits_git_with_a_base_commit(self):
        self.init()
        self.assertTrue((self.repo / ".git").is_dir())
        log = self.git("log", "--oneline")
        self.assertEqual(log.returncode, 0, log.stderr)
        self.assertEqual(len(log.stdout.strip().splitlines()), 1)

    def test_it_creates_agents_and_readme(self):
        self.init()
        self.assertTrue((self.repo / "AGENTS.md").is_file())
        self.assertTrue((self.repo / "README.md").is_file())
        self.assertIn("factory", (self.repo / "README.md").read_text(encoding="utf-8").lower())

    def test_dry_run_writes_nothing(self):
        res = self.init("--dry-run")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertFalse((self.repo / ".factory").exists())
        self.assertFalse((self.repo / "AGENTS.md").exists())
        self.assertFalse((self.repo / "README.md").exists())
        self.assertFalse((self.repo / ".git").exists())

    def test_without_a_board_tool_it_continues_and_says_so(self):
        res = self.init(board=False)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("sin tool", res.stdout)
        self.assertFalse((self.repo / ".factory" / "board" / "board.json").exists())
        self.assertTrue((self.repo / "AGENTS.md").is_file())


class TestNoOverwrite(InitCase):
    def test_it_does_not_overwrite_readme_or_agents(self):
        (self.repo / "README.md").write_text("mi readme\n", encoding="utf-8")
        (self.repo / "AGENTS.md").write_text("mis reglas\n", encoding="utf-8")
        self.init()
        self.assertEqual((self.repo / "README.md").read_text(encoding="utf-8"), "mi readme\n")
        self.assertEqual((self.repo / "AGENTS.md").read_text(encoding="utf-8"), "mis reglas\n")

    def test_it_does_not_overwrite_the_architecture_map(self):
        self.memory("architecture").mkdir(parents=True)
        map_path = self.memory("architecture", "architecture.md")
        map_path.write_text("mapa del ano pasado\n", encoding="utf-8")
        (self.repo / "package.json").write_text('{"name": "x"}', encoding="utf-8")
        (self.repo / "main.js").write_text("console.log(1)\n", encoding="utf-8")
        self.init()
        self.assertEqual(map_path.read_text(encoding="utf-8"), "mapa del ano pasado\n")

    def test_running_twice_changes_nothing(self):
        self.init()
        readme = (self.repo / "README.md").read_text(encoding="utf-8")
        res = self.init()
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertEqual((self.repo / "README.md").read_text(encoding="utf-8"), readme)
        self.assertIn("ya estaba", res.stdout)


class TestMemory(InitCase):
    def test_it_fills_the_memory_with_the_facts_of_the_repo(self):
        (self.repo / "package.json").write_text(
            '{"name": "x", "scripts": {"test": "vitest"}}', encoding="utf-8")
        (self.repo / "src").mkdir()
        (self.repo / "src" / "index.js").write_text("export default 1\n", encoding="utf-8")
        res = self.init()
        self.assertEqual(res.returncode, 0, res.stderr)
        map_text = (self.memory("architecture", "architecture.md")).read_text(encoding="utf-8")
        self.assertIn("Node", map_text)
        self.assertIn("vitest", map_text)
        learnings = list(self.memory("learning").glob("*.md"))
        self.assertTrue(learnings, "no hay aprendizajes")
        body = "\n".join(p.read_text(encoding="utf-8") for p in learnings)
        self.assertIn("vitest", body)

    def test_it_writes_no_decision_on_its_own(self):
        (self.repo / "package.json").write_text('{"name": "x"}', encoding="utf-8")
        (self.repo / "main.js").write_text("console.log(1)\n", encoding="utf-8")
        self.init()
        self.assertEqual(list(self.memory("decision").glob("*.md")), [])

    def test_the_stack_is_deduced_from_the_code_when_there_is_no_manifest(self):
        (self.repo / "main.py").write_text("print('hola')\n", encoding="utf-8")
        self.init()
        learnings = [p.name for p in self.memory("learning").glob("*.md")]
        self.assertIn("el-repo-usa-python.md", learnings)
        map_text = self.memory("architecture", "architecture.md").read_text(encoding="utf-8")
        self.assertIn("Python", map_text)

    def test_an_empty_repo_gets_no_map(self):
        res = self.init()
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertFalse((self.memory("architecture", "architecture.md")).exists())
        self.assertIn("vacio", res.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)

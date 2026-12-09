"""Tests del brain: los scripts que escriben y leen la memoria del proyecto.

stdlib unittest: la factory no depende de pytest.

Se prueba el comportamiento que la disciplina del brain da por hecho:
- una decision invalida no se escribe (faltan secciones, falta comparacion, falta consecuencia)
- una decision es inmutable: se supera con otra, y la vieja queda como historia
- un learning no se sobrescribe
- la arquitectura se reescribe en sitio
- lo superseded no sale por defecto
- el indice es derivado

  python tests/test_memory.py
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills" / "factory-memory" / "scripts"
SAVE = SCRIPTS / "memory_save.py"
QUERY = SCRIPTS / "memory_query.py"
INDEX = SCRIPTS / "memory_index.py"

VALIDA = """## Context and Problem Statement

El problema de verdad, con sus dos caras.

## Decision Drivers

- lo que obliga
- lo que no puede romperse

## Considered Options

- la opcion A
- la opcion B

## Decision Outcome

Se elige la opcion A, porque sale mas barata.

## Consequences

- Bien: se gana claridad
- Mal: se pierde automatizacion
"""


def run(script: Path, *args, cwd=None):
    return subprocess.run(
        [sys.executable, str(script), *args],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
        cwd=str(cwd) if cwd else None,
    )


class BrainCase(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="brain-test-"))
        self.repo = self.tmp / "repo"
        (self.repo / ".factory").mkdir(parents=True)
        self.memory = self.repo / ".factory" / "memory"

    # --- ayudas -------------------------------------------------------

    def init_brain(self):
        res = run(SAVE, "--root", str(self.repo), "--init")
        self.assertEqual(res.returncode, 0, res.stderr)
        return res

    def body_file(self, text: str, name="cuerpo.md") -> Path:
        path = self.tmp / name
        path.write_text(text, encoding="utf-8")
        return path

    def save_decision(self, slug, title="Una decision", body=VALIDA, extra=()):
        args = ["--root", str(self.repo), "--type", "decision", "--slug", slug,
                "--title", title, "--body-file", str(self.body_file(body)),
                *extra]
        return run(SAVE, *args)

    def decision_files(self):
        folder = self.memory / "decision"
        if not folder.is_dir():
            return []
        return sorted(p.name for p in folder.glob("*.md"))

    def record(self, name):
        text = (self.memory / name).read_text(encoding="utf-8")
        front = text.split("---")[1]
        fields = {}
        for line in front.splitlines():
            if ":" in line:
                key, _, value = line.partition(":")
                fields[key.strip()] = value.strip().strip('"')
        return fields, text


class TestInit(BrainCase):
    def test_init_creates_the_tree(self):
        self.init_brain()
        for folder in ("decision", "learning", "architecture"):
            self.assertTrue((self.memory / folder).is_dir(), folder)

    def test_init_is_idempotent(self):
        self.init_brain()
        res = self.init_brain()
        self.assertEqual(res.returncode, 0, res.stderr)


class TestDecisionValidation(BrainCase):
    def setUp(self):
        super().setUp()
        self.init_brain()

    def test_a_valid_decision_is_written(self):
        res = self.save_decision("elegir-postgres")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertEqual(self.decision_files(), ["0001-elegir-postgres.md"])

    def test_the_frontmatter_has_type_id_and_date(self):
        self.save_decision("elegir-postgres", title="Elegir Postgres")
        fields, _ = self.record("decision/0001-elegir-postgres.md")
        self.assertEqual(fields["type"], "decision")
        self.assertEqual(fields["id"], "0001")
        self.assertEqual(fields["status"], "accepted")
        self.assertEqual(fields["title"], "Elegir Postgres")
        self.assertRegex(fields["date"], r"^\d{4}-\d{2}-\d{2}$")

    def test_the_decisions_are_numbered(self):
        self.save_decision("primera")
        self.save_decision("segunda")
        self.assertEqual(self.decision_files(),
                         ["0001-primera.md", "0002-segunda.md"])

    def test_a_decision_without_the_sections_is_refused(self):
        res = self.save_decision("incompleta", body="## Context and Problem Statement\n\nSolo esto.")
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("faltan secciones obligatorias", res.stderr)
        self.assertEqual(self.decision_files(), [])

    def test_a_decision_without_comparison_is_refused(self):
        body = VALIDA.replace("- la opcion A\n- la opcion B", "- la opcion A")
        res = self.save_decision("sin-comparacion", body=body)
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("al menos dos opciones", res.stderr)
        self.assertEqual(self.decision_files(), [])

    def test_a_decision_without_consequences_is_refused(self):
        body = VALIDA.replace("- Bien: se gana claridad\n- Mal: se pierde automatizacion\n", "")
        res = self.save_decision("sin-consecuencias", body=body)
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("Consequences", res.stderr)
        self.assertEqual(self.decision_files(), [])

    def test_an_empty_body_is_refused(self):
        res = self.save_decision("vacia", body="   ")
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("vacio", res.stderr.lower())


class TestSupersede(BrainCase):
    def setUp(self):
        super().setUp()
        self.init_brain()
        self.save_decision("primera", title="La primera")
        self.save_decision("segunda", title="La segunda", extra=("--supersedes", "0001"))

    def test_the_old_decision_is_marked_as_superseded(self):
        fields, _ = self.record("decision/0001-primera.md")
        self.assertEqual(fields["status"], "superseded by ADR-0002")

    def test_the_new_decision_mentions_what_it_supersedes(self):
        _, text = self.record("decision/0002-segunda.md")
        self.assertIn("Supersedes ADR-0001", text)

    def test_superseding_a_decision_that_does_not_exist_fails(self):
        res = self.save_decision("tercera", extra=("--supersedes", "9999"))
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("no hay ninguna decision", res.stderr)


class TestLearning(BrainCase):
    def setUp(self):
        super().setUp()
        self.init_brain()

    def test_a_learning_is_written_once(self):
        res = run(SAVE, "--root", str(self.repo), "--type", "learning",
                  "--slug", "el-repo-usa-unittest", "--body", "La suite es unittest.")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertTrue((self.memory / "learning" / "el-repo-usa-unittest.md").is_file())

    def test_a_learning_is_not_overwritten(self):
        run(SAVE, "--root", str(self.repo), "--type", "learning", "--slug", "uno", "--body", "El primero.")
        res = run(SAVE, "--root", str(self.repo), "--type", "learning", "--slug", "uno", "--body", "El segundo.")
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("ya existe", res.stderr)
        text = (self.memory / "learning" / "uno.md").read_text(encoding="utf-8")
        self.assertIn("El primero.", text)
        self.assertNotIn("El segundo.", text)

    def test_a_learning_does_not_need_the_decision_format(self):
        res = run(SAVE, "--root", str(self.repo), "--type", "learning",
                  "--slug", "corto", "--body", "Un hecho.")
        self.assertEqual(res.returncode, 0, res.stderr)


class TestArchitecture(BrainCase):
    def setUp(self):
        super().setUp()
        self.init_brain()

    def test_the_architecture_is_rewritten_in_place(self):
        path = self.body_file("# Mapa\n\n- `a.py`: lo primero.\n", "mapa.md")
        res = run(SAVE, "--root", str(self.repo), "--type", "architecture", "--body-file", str(path))
        self.assertEqual(res.returncode, 0, res.stderr)
        target = self.memory / "architecture" / "architecture.md"
        self.assertIn("lo primero", target.read_text(encoding="utf-8"))

        path2 = self.body_file("# Mapa\n\n- `b.py`: lo segundo.\n", "mapa2.md")
        res = run(SAVE, "--root", str(self.repo), "--type", "architecture", "--body-file", str(path2))
        self.assertEqual(res.returncode, 0, res.stderr)
        text = target.read_text(encoding="utf-8")
        self.assertIn("lo segundo", text)
        self.assertNotIn("lo primero", text)
        self.assertEqual(len(list((self.memory / "architecture").glob("*.md"))), 1)


class TestQuery(BrainCase):
    def setUp(self):
        super().setUp()
        self.init_brain()
        self.save_decision("elegir-postgres", title="Elegir Postgres")
        self.save_decision("migrar-mysql", title="Migrar a MySQL",
                           extra=("--supersedes", "0001"))
        run(SAVE, "--root", str(self.repo), "--type", "learning",
            "--slug", "el-repo-usa-unittest", "--body", "La suite es unittest discovery.")

    def query(self, *args):
        res = run(QUERY, "--root", str(self.repo), *args)
        self.assertEqual(res.returncode, 0, res.stderr)
        return res.stdout

    def test_superseded_is_hidden_by_default(self):
        out = self.query("--type", "decision")
        self.assertIn("Migrar a MySQL", out)
        self.assertNotIn("Elegir Postgres", out)

    def test_superseded_can_be_included(self):
        out = self.query("--type", "decision", "--include-superseded")
        self.assertIn("Elegir Postgres", out)
        self.assertIn("superseded by ADR-0002", out)

    def test_filter_by_status(self):
        out = self.query("--type", "decision", "--status", "accepted")
        self.assertIn("Migrar a MySQL", out)

    def test_filter_by_id_with_and_without_prefix(self):
        for wanted in ("0002", "ADR-0002"):
            out = self.query("--id", wanted)
            self.assertIn("Migrar a MySQL", out, wanted)

    def test_an_id_that_does_not_exist_returns_nothing(self):
        self.assertIn("sin registros", self.query("--id", "0009"))

    def test_search_by_text_finds_the_body(self):
        out = self.query("--text", "unittest")
        self.assertIn("el-repo-usa-unittest", out)

    def test_json_output_has_the_records(self):
        data = json.loads(self.query("--type", "learning", "--json"))
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]["type"], "learning")
        self.assertEqual(data[0]["path"], "learning/el-repo-usa-unittest.md")


class TestIndex(BrainCase):
    def setUp(self):
        super().setUp()
        self.init_brain()

    def test_the_index_lists_the_records(self):
        self.save_decision("primera")
        run(SAVE, "--root", str(self.repo), "--type", "learning", "--slug", "uno", "--body", "Un hecho.")
        res = run(INDEX, "--root", str(self.repo))
        self.assertEqual(res.returncode, 0, res.stderr)
        text = (self.memory / "index.md").read_text(encoding="utf-8")
        self.assertIn("decision/0001-primera.md", text)
        self.assertIn("learning/uno.md", text)
        # el indice es un puntero: no copia el cuerpo de los registros
        self.assertNotIn("Un hecho", text)

    def test_the_index_is_derived_and_not_the_source(self):
        self.save_decision("primera")
        run(INDEX, "--root", str(self.repo))
        text = (self.memory / "index.md").read_text(encoding="utf-8")
        self.assertIn("no se edita a mano", text)


class TestFindRoot(BrainCase):
    def test_the_root_is_found_by_walking_up(self):
        self.init_brain()
        deep = self.repo / "sub" / "dir"
        deep.mkdir(parents=True)
        res = run(QUERY, "--type", "decision", cwd=deep)
        self.assertEqual(res.returncode, 0, res.stderr)

    def test_a_root_that_does_not_exist_fails(self):
        res = run(QUERY, "--root", str(self.tmp / "nada"), "--type", "decision")
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("no existe el repo", res.stderr)

    def test_a_repo_without_a_brain_says_so_instead_of_pretending_it_is_empty(self):
        res = run(QUERY, "--root", str(self.repo), "--type", "decision")
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("no tiene brain", res.stderr)

    def test_without_a_root_it_looks_up_and_says_so(self):
        res = run(QUERY, "--type", "decision", cwd=self.repo)
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("no encuentro", res.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)

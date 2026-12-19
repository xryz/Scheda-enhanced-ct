#!/usr/bin/env python3
"""Verify Enhanced-CT: translate with the .ct-written translator, compile with the core
ClearText compiler, run, compare stdout with the expected answer."""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CORE_SRC = os.environ.get("CLEARTEXT_CORE_SRC", "/opt/cleartext-core/src")


def compile_ct_source(source: str) -> str:
    with tempfile.TemporaryDirectory(prefix="enhct-") as td:
        path = os.path.join(td, "prog.ct")
        with open(path, "w") as fh:
            fh.write(source)
        env = dict(os.environ, PYTHONPATH=CORE_SRC)
        r = subprocess.run([sys.executable, "-m", "cleartext.cli", "compile", path, "--stdout"],
                           capture_output=True, text=True, env=env)
        if r.returncode != 0:
            raise RuntimeError(f"cleartext compile failed:\n{r.stdout}{r.stderr}\n---\n{source}")
        return r.stdout


def load_translator():
    with open(os.path.join(HERE, "enhanced", "translate.ct")) as fh:
        py = compile_ct_source(fh.read())
    ns: dict = {}
    exec(compile(py, "translate.ct", "exec"), ns)
    return ns["translate_text"]


def run_py(py_source: str) -> str:
    with tempfile.TemporaryDirectory(prefix="enhct-run-") as td:
        path = os.path.join(td, "prog.py")
        with open(path, "w") as fh:
            fh.write(py_source)
        p = subprocess.run([sys.executable, path], capture_output=True, text=True, timeout=10)
        if p.returncode != 0:
            raise RuntimeError(p.stderr)
        return p.stdout


CASES = [
    (open(os.path.join(HERE, "samples", "sample.enhct")).read(), "21\n51\na#b\n"),
    (open(os.path.join(HERE, "samples", "showcase.enhct")).read(), "100\n29\nlea\n"),
    ("using core.\nusing io.\nShow 1;\n", "1\n"),
    ("using core.\nusing io.\n# only a comment\nShow (2 plus 3) times 4.\n", "20\n"),
    ("using core.\nusing io.\nSet x to 5;\nSet y to (x plus 1) times (x minus 1);\nShow y;\n", "24\n"),
    ("using core.\nusing io.\nShow \"(\";\n", "(\n"),
    ("using core.\nusing io.\nSet x to (1 plus\n  2) times 3;\nShow x;\n", "9\n"),
    ('using core.\nusing io.\nusing reverse.\nSet n to length of using "a(b";\nShow n;\n', "3\n"),
    ("using core.\nusing io.\nSet x to ((1 plus\n 2) times\n (3 plus 4));\nShow x;\n",
     "21\n"),
    ("using core.\nusing io.\nTo clamp2:\n  expect a as integer.\n  Set result to 0.\n"
     "  If a is greater than 100, Set result to 100; Otherwise, Set result to a.\n"
     "  return result.\nShow clamp2 using 250.\nShow clamp2 using 50.\n", "100\n50\n"),
    ("using core.\nusing io.\nTo f:\n  expect a as integer.\n  Set x to a.\n"
     "  If a is less than 0, Set x to 0.\n  return x.\nShow f using 5.\n"
     "Set m to 0 minus 5.\nSet z to f using m.\nShow z.\n", "5\n0\n"),
    ("using core.\nusing io.\nTo demo:\n  expect a as integer.\n"
     "  Set base to 10, doubled to (base times 2) plus 1, and nested to (base plus (doubled times 2)) minus 1;\n"
     "  return base plus doubled plus nested.\nShow demo using 0.\n", "82\n"),
    ("using core.\nusing reverse.\nusing io.\nSet s to \"hello\".\nSet i to 1.\nSet j to 4.\n"
     "Set ch to slice of using: s, i, j;\nShow ch.\n", "ell\n"),
    ("using core.\nusing reverse.\nusing io.\nSet s to \"hello\".\nSet i to 1.\n"
     "Set ch to slice of using: s, (i plus 1), (i plus 3);\nShow ch.\n", "ll\n"),
]


def main() -> int:
    translate = load_translator()
    failed = 0
    for i, (src, want) in enumerate(CASES):
        try:
            ct = translate(src)
            py = compile_ct_source(ct)
            got = run_py(py)
        except Exception as exc:  # noqa: BLE001
            print(f"case {i}: ERROR {exc}")
            failed += 1
            continue
        if got == want:
            print(f"case {i}: ok")
        else:
            failed += 1
            print(f"case {i}: MISMATCH want={want!r} got={got!r}\n--- translated ---\n{ct}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

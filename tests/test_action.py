"""The gate step of ``action.yml``, run with bash as GitHub runs it.

The CI ``action`` job covers the action end to end; this covers the outputs
when the gate itself cannot run.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import textwrap
from pathlib import Path

import pytest

from toolkit_rag_quality.cli import main

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests" / "fixtures" / "action"


@pytest.mark.skipif(
    sys.platform == "win32" or not shutil.which("bash"), reason="needs a POSIX bash"
)
def test_action_verdict_follows_the_exit_code_not_an_old_report(tmp_path: Path) -> None:
    script = (ROOT / "action.yml").read_text(encoding="utf-8").split("      run: |\n")[1]
    script = textwrap.dedent(script.split("    - name:")[0])
    shim = tmp_path / "toolkit-rag"
    shim.write_text(f'#!/bin/sh\nexec "{sys.executable}" -m toolkit_rag_quality "$@"\n')
    shim.chmod(0o755)
    for name in ("base", "worse"):
        args = ["--retrieved", str(FIXTURES / f"{name}.trec"), "--out", str(tmp_path / name)]
        assert main(["score", "--queries", str(FIXTURES / "qrels.trec"), *args]) == 0

    def gate(candidate: str) -> list[str]:
        out = tmp_path / "outputs"
        out.write_text("")
        env = dict.fromkeys(("MAX_OTHER", "BUDGETS", "ALPHA"), "") | {
            "PATH": f"{tmp_path}{os.pathsep}{os.environ['PATH']}",
            "PYTHONPATH": str(ROOT / "src"),
            "BASELINE": "base",
            "CANDIDATE": candidate,
            "MAX_RECALL": "2.0",
            "TEST": "permutation",
            "REPORT": "rag-compare.json",
            "GITHUB_OUTPUT": str(out),
            "GITHUB_STEP_SUMMARY": str(tmp_path / "summary"),
        }
        subprocess.run(["bash", "-e", "-c", script], cwd=tmp_path, env=env, check=True)
        return out.read_text().splitlines()[:2]

    assert gate("base") == ["verdict=pass", "exit-code=0"]
    assert gate("worse") == ["verdict=fail", "exit-code=4"]
    assert gate("base") == ["verdict=pass", "exit-code=0"]
    # No report is written for a missing input, so the passing one is still there.
    assert gate("missing") == ["verdict=error", "exit-code=2"]

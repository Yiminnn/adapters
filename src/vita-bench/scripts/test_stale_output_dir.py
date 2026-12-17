"""Self-check: generating a selection into a directory that holds other tasks fails
(run: python3 -I scripts/test_stale_output_dir.py; needs the vitabench data checkout)."""

import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def gen(out: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["uv", "run", "--project", str(ROOT), "vita-bench", "--output-dir", str(out), *args],
        capture_output=True, text=True,
    )


with tempfile.TemporaryDirectory() as tmp:
    out = Path(tmp) / "ds"
    r = gen(out, "--split", "parity")
    assert r.returncode == 0, r.stderr
    assert len(list(out.iterdir())) == 20
    # Same directory, smaller selection: must refuse and leave the directory unchanged.
    r = gen(out, "--task-ids", "vita-delivery-80715001", "--overwrite")
    assert r.returncode != 0 and "outside this selection" in r.stderr, (r.returncode, r.stderr[-500:])
    assert len(list(out.iterdir())) == 20
    # Regenerating the same selection with --overwrite still works.
    r = gen(out, "--split", "parity", "--overwrite")
    assert r.returncode == 0, r.stderr
print("test_stale_output_dir: OK")

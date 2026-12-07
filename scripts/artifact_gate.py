#!/usr/bin/env python3
"""Build the wheel, install it in a clean venv that cannot see the source tree, and probe."""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path


def run(cmd: list[str], **kw) -> subprocess.CompletedProcess[str]:
    print("+", " ".join(cmd), flush=True)
    return subprocess.run(cmd, check=False, text=True, capture_output=True, **kw)


SHOW_INSTALLED = """
import importlib.resources as r
import shop

p = r.files("shop") / "templates" / "refund_receipt.html"
print(f"installed_shop={shop.__file__}")
print(f"installed_template_is_file={p.is_file()}")
"""


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--src", default=".", help="repo root")
    parser.add_argument("--python", default=sys.executable)
    args = parser.parse_args()
    src = Path(args.src).resolve()
    os.chdir(src)

    subprocess.run([args.python, "-m", "pip", "install", "-q", "build"], check=True)
    built = run([args.python, "-m", "build", "--wheel", "--outdir", "dist"])
    sys.stdout.write(built.stdout)
    sys.stderr.write(built.stderr)
    if built.returncode != 0:
        print("GATE_FAIL reason=build")
        return 1

    wheels = sorted((src / "dist").glob("*.whl"))
    if not wheels:
        print("GATE_FAIL reason=no_wheel")
        return 1
    wheel = wheels[-1]
    print(f"WHEEL={wheel.name}")
    with zipfile.ZipFile(wheel) as zf:
        names = zf.namelist()
    print("WHEEL_FILES_BEGIN")
    for n in names:
        print(n)
    print("WHEEL_FILES_END")
    templates = [n for n in names if "refund_receipt.html" in n or n.endswith(".html")]
    print("WHEEL_FILES_HTML=" + (",".join(templates) if templates else "<none>"))
    print("WHEEL_HAS_TEMPLATE=" + str(any("refund_receipt.html" in n for n in names)))

    with tempfile.TemporaryDirectory(prefix="artifact-gate-") as td:
        tdp = Path(td)
        venv = tdp / "venv"
        subprocess.run([args.python, "-m", "venv", str(venv)], check=True)
        pip = venv / "bin" / "pip"
        py = venv / "bin" / "python"
        inst = run([str(pip), "install", str(wheel)])
        sys.stdout.write(inst.stdout)
        sys.stderr.write(inst.stderr)
        if inst.returncode != 0:
            print("GATE_FAIL reason=install")
            return 1
        # Run from a directory that is not the repo, so cwd cannot supply templates.
        work = tdp / "cwd"
        work.mkdir()
        probe = src / "scripts" / "probe_receipt.py"
        env = os.environ.copy()
        env.pop("PYTHONPATH", None)
        env.pop("PYTHONHOME", None)
        # Copy only the probe script into the temp cwd so we don't execute from the repo.
        target = work / "probe_receipt.py"
        target.write_text(probe.read_text(encoding="utf-8"), encoding="utf-8")
        probed = run([str(py), str(target)], cwd=work, env=env)
        sys.stdout.write(probed.stdout)
        sys.stderr.write(probed.stderr)
        # Print where the installed package lives. The -c source is a triple-quoted
        # constant (SHOW_INSTALLED) so nested quotes cannot SyntaxError the gate.
        show = run([str(py), "-c", SHOW_INSTALLED], cwd=work, env=env)
        sys.stdout.write(show.stdout)
        sys.stderr.write(show.stderr)
        if probed.returncode != 0:
            print("GATE_FAIL reason=probe")
            return 1
        print("GATE_OK")
        return 0


if __name__ == "__main__":
    raise SystemExit(main())

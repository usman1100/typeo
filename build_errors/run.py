#!/usr/bin/env python3
"""Checks that each wrong program in cases/ stops the build with its expected message.

The first line of a case is `// error: <part of the message>` or `// ok`. Each error of the case
must have that text. The script copies typeo and the cases into a temporary
workspace and runs one `blood check` for all of them. Use `-v` to print each message.
"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
BSON = re.search(r'Dep \{ name: "bson".*', (ROOT / "typeo/package.blood").read_text()).group(0)
TOOLCHAIN = re.search(r'toolchain: "[^"]+"', (ROOT / "workspace.blood").read_text()).group(0)


def diagnostics(work):
    shutil.copytree(ROOT / "typeo", work / "typeo", ignore=shutil.ignore_patterns("*_tests.blood"))
    shutil.copytree(HERE / "cases", work / "cases")
    shutil.copy(ROOT / "package.lock", work)
    (work / "workspace.blood").write_text(f'Workspace {{\n    {TOOLCHAIN}\n    members: ["typeo", "cases"]\n}}\n')
    (work / "cases/package.blood").write_text(
        f'Package {{\n    name: "cases"\n    caps: []\n    deps: [\n        {BSON}\n        Dep {{ name: "typeo", caps: [] }}\n    ]\n}}\n'
    )
    subprocess.run(["blood", "pkg", "lock"], cwd=work, check=True, stdout=subprocess.DEVNULL)
    run = subprocess.run(["blood", "--json", "--all-errors", "check", "cases"], cwd=work, capture_output=True, text=True)
    report = json.loads(run.stdout)
    if "diagnostics" not in report:
        sys.exit(f"the compiler did not check the cases: {report.get('message', run.stdout)}")
    return report["diagnostics"]


def main():
    with tempfile.TemporaryDirectory() as work:
        found = diagnostics(Path(work))
    cases = sorted((HERE / "cases").glob("*.blood"))
    failed = 0
    placed = 0
    for case in cases:
        first = case.read_text().splitlines()[0]
        mine = [d for d in found if re.search(rf"cases/{re.escape(case.name)}:\d+", d)]
        placed += len(mine)
        if first == "// ok":
            good = not mine
        elif first.startswith("// error: "):
            want = first.removeprefix("// error: ")
            good = bool(mine) and all(want in d.split("\n")[0] for d in mine)
        else:
            sys.exit(f"{case.name}: the first line must be `// error: ...` or `// ok`")
        if not good or "-v" in sys.argv:
            print(f"{'ok' if good else 'FAILED'} {case.name}: {first}")
            for d in mine:
                print("    " + d.split("\n")[0])
        failed += not good
    print(f"{len(cases) - failed} of {len(cases)} programs gave the expected result")
    if placed != len(found):
        print(f"FAILED: {len(found) - placed} errors are not in exactly one case")
        for d in found:
            if not re.search(r"cases/\w+\.blood:\d+", d):
                print("    " + d)
        failed += 1
    sys.exit(1 if failed else 0)


main()

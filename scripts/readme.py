#!/usr/bin/env python3
"""Follows the README: builds its files in an empty folder, runs the program, compares the output.

`MONGO_URL` names the server. It also checks that `f.stok` stops the build, as the README says, and
that the recorder test of the README passes.
"""
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
README = (ROOT / "README.md").read_text()
FILES = dict(re.findall(r"```\w+ file=(\S+)\n(.*?)```", README, re.S))


def blood(work, *args):
    return subprocess.run(["blood", *args], cwd=work, capture_output=True, text=True)


def need(ok, what, run):
    if not ok:
        raise SystemExit(f"README: {what}\n{run.stdout}{run.stderr}")


with tempfile.TemporaryDirectory() as folder:
    work = Path(folder)
    for name in ("typeo", "typeo_mongo"):
        shutil.copytree(ROOT / name, work / name)
    expected = FILES.pop("output")
    for name, text in FILES.items():
        (work / name).parent.mkdir(exist_ok=True)
        (work / name).write_text(text)
    run = blood(work, "pkg", "lock")
    need(run.returncode == 0, "the packages do not lock", run)
    run = blood(work, "run", "shop.main")
    need(run.returncode == 0 and run.stdout == expected, "the program gave a different output", run)

    main = work / "shop/main.blood"
    code = main.read_text()
    main.write_text(code.replace("f.stock.lt(5)", "f.stok.lt(5)"))
    run = blood(work, "check")
    need(run.returncode != 0 and "stok" in run.stdout + run.stderr, "`f.stok` did not stop the build", run)
    main.write_text(code)

    test = re.search(r'```blood\n(test ".*?)```', README, re.S).group(1)
    (work / "shop/shop_tests.blood").write_text("namespace shop\n\n" + test)
    bson = re.search(r'Dep \{ name: "bson".*', (ROOT / "typeo/package.blood").read_text()).group(0)
    package = work / "shop/package.blood"
    package.write_text(package.read_text().replace("deps: [", f"deps: [\n        {bson}"))
    blood(work, "pkg", "lock")
    run = blood(work, "test", "shop")
    need(run.returncode == 0, "the recorder test failed", run)
print("ok: the README works")

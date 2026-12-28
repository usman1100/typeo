#!/usr/bin/env python3
"""Checks README.md and docs/: each code block, each link and each printed output.

- A page with `file=` blocks is a project. The script builds it in an empty folder, runs its tests
  and its program, and compares the output. This needs a server: set `MONGO_URL`. Without it, the
  script only compiles the project.
- All other `blood` blocks go into one package. Declarations stay as they are. Statements go into a
  function that has the names of the guides, such as `f`. The tests of the blocks run too.
- The packages come from a temporary Git repository with the working files and the tag of this version,
  so this also checks that a user can install typeo.
- A block with `error="text"` must stop the build with this text. A `text error` block shows the error of the block
  before it, on more than one line if necessary.
- `docs/images/build-error.svg` shows the code and the error of one of these blocks.
- A `part` block repeats lines of the program on the same page.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from xml.etree import ElementTree
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES = [ROOT / "README.md", ROOT / "CONTRIBUTING.md", ROOT / "SECURITY.md", *sorted((ROOT / "docs").glob("*.md"))]
BLOCK = re.compile(r"^```(\w*) ?([^\n]*)\n(.*?)^```$", re.S | re.M)
DECLARATION = re.compile(r"(///|@|pub |priv |fn |struct |enum |type |test )")
WRAPPER = """
fn {name}(client: mongo.Client, id: typeo.Id<Item>, from: typeo.Id<Item>, to: typeo.Id<Item>) needs {{ mongo.Io, typeo.Store, std.sys.Stdio }} fails {{ mongo.Error, bson.Error, typeo.Error, std.sys.IoError }} {{
    let (f, c, a, l) = (Item.fields(), Customer.fields(), Address.fields(), Line.fields())
{body}
    return
}}
"""
URL = "https://github.com/usman1100/typeo"
failures = []


def fail(text):
    failures.append(text)
    print(f"FAILED {text}")


def blood(work, *args):
    env = os.environ | {"BLOOD_PKG_ALLOW_LOCAL": "1"}
    return subprocess.run(["blood", *args], cwd=work, capture_output=True, text=True, env=env)


def make_repository(folder):
    """Makes the Git repository that the pages install from. Returns the tag of this version."""
    versions = {re.search(r'version: "([^"]+)"', (ROOT / name / "package.blood").read_text())[1] for name in ("typeo", "typeo_mongo")}
    if len(versions) != 1:
        sys.exit(f"typeo and typeo_mongo have different versions: {versions}")
    for name in ("typeo", "typeo_mongo", "examples"):
        shutil.copytree(ROOT / name, folder / name, ignore=shutil.ignore_patterns(".blood"))
    for name in ("workspace.blood", "package.lock"):
        shutil.copy(ROOT / name, folder)
    tag = f"v{versions.pop()}"
    user = ["-c", "user.name=docs", "-c", "user.email=docs@example.com", "-c", "commit.gpgsign=false", "-c", "tag.gpgsign=false"]
    for step in (["init", "-q"], ["add", "-A"], ["commit", "-qm", "docs"], ["tag", tag]):
        subprocess.run(["git", *user, *step], cwd=folder, check=True)
    return tag


def installed(text):
    """Points the `typeo` dependencies of a package at the temporary repository."""
    if set(re.findall(rf'"{URL}", tag: "([^"]+)"', text)) != {TAG}:
        fail(f"a package in the documentation does not install typeo {TAG}")
    return text.replace(URL, f"file://{REPOSITORY}")


def project(page, files):
    """Follows a page that shows a full program."""
    url = os.environ.get("MONGO_URL")
    with tempfile.TemporaryDirectory() as folder:
        work = Path(folder)
        expected = files.pop("output")
        for name, text in files.items():
            (work / name).parent.mkdir(exist_ok=True)
            (work / name).write_text(installed(text) if name.endswith("package.blood") else text)
        steps = [("pkg", "lock"), ("check",)]
        if any(name.endswith("_tests.blood") for name in files):
            steps.append(("test", "shop"))
        for step in steps:
            run = blood(work, *step)
            if run.returncode != 0:
                return fail(f"{page.name}: blood {' '.join(step)}\n{run.stdout}{run.stderr}")
        if url:
            run = blood(work, "run", "shop.main")
            if run.returncode != 0 or run.stdout != expected:
                return fail(f"{page.name}: the program gave a different output\n{run.stdout}{run.stderr}")
        print(f"ok: the project of {page.name} {'gives the output of the page' if url else 'compiles'}")


def snippets(blocks):
    """Compiles all other blocks in one package."""
    tutorial = dict((i.removeprefix("file="), text) for p, _, i, text in blocks if p.name == "tutorial.md" and i.startswith("file="))
    with tempfile.TemporaryDirectory() as folder:
        work = Path(folder)
        (work / "shop").mkdir()
        (work / "workspace.blood").write_text(tutorial["workspace.blood"])
        package = tutorial["shop/package.blood"].replace('    entry: "shop.main"\n', "")
        (work / "shop/package.blood").write_text(installed(package))
        (work / "shop/sell.blood").write_text(tutorial["shop/stock.blood"])
        wrong, count = {}, 0
        for page, line, info, text in blocks:
            if info.startswith("file=") or page.name == "reference.md":
                continue
            name = f"{page.stem.lower().replace('-', '_')}_{line}"
            body = text if DECLARATION.match(text) else WRAPPER.format(name=name, body="".join(f"    {x}\n" if x else "\n" for x in text.rstrip().split("\n")))
            suffix = "_tests" if text.startswith(("test ", "@tag")) else ""
            (work / f"shop/{name}{suffix}.blood").write_text(f"namespace shop\n\n{body}")
            count += 1
            if info.startswith("error="):
                wrong[f"{name}.blood"] = (info[7:-1], f"{page.name}:{line}")
        run = blood(work, "pkg", "lock")
        if run.returncode != 0:
            return fail(f"the snippets do not lock\n{run.stdout}{run.stderr}")
        run = blood(work, "--json", "--all-errors", "check")
        report = json.loads(run.stdout)
        if "diagnostics" not in report and run.returncode != 0:
            return fail(f"the snippets were not checked\n{run.stdout}")
        seen = set()
        for d in report.get("diagnostics", []):
            file = next((x for x in re.findall(r"shop/(\w+\.blood):", d)), "")
            if file in wrong and wrong[file][0] in d:
                seen.add(file)
            else:
                fail(f"{file or 'snippets'}: {d}")
        for file, (text, place) in wrong.items():
            if file not in seen:
                fail(f"{place}: this block must stop the build with `{text}`")
            (work / "shop" / file).unlink()
        run = blood(work, "test", "shop", *([] if os.environ.get("MONGO_URL") else ["--skip-tag", "live"]))
        if run.returncode != 0:
            return fail(f"the tests of the snippets\n{run.stdout}{run.stderr}")
        print(f"ok: {count} blocks compile, or stop the build as the page says; {run.stdout.strip().splitlines()[-1]}")


def picture(blocks):
    """The picture in the README has no compiler behind it, so it must repeat a block that has one."""
    texts = ElementTree.parse(ROOT / "docs/images/build-error.svg").iter("{http://www.w3.org/2000/svg}text")
    shown = " ".join("".join(t.itertext()) for t in texts)
    if not any(i.startswith("error=") and text.strip() in shown and i[7:-1] in shown for _, _, i, text in blocks):
        fail("build-error.svg: no page has this code with this error")


def slug(heading):
    return re.sub(r"[^\w\- ]", "", heading.strip().lower()).replace(" ", "-")


def links():
    anchors = {}
    for page in PAGES:
        text = BLOCK.sub("", page.read_text())
        anchors[page] = {slug(h) for h in re.findall(r"^#+ (.*)$", text, re.M)} | set(re.findall(r'<a id="([^"]+)"', text))
    count = 0
    for page in PAGES:
        for target in re.findall(r"\]\(([^)\s]+)\)", BLOCK.sub("", page.read_text())):
            if target.startswith("http"):
                continue
            count += 1
            path, _, part = target.partition("#")
            to = (page.parent / path).resolve() if path else page
            if not to.exists():
                fail(f"{page.name}: no file {target}")
            elif part and part not in anchors.get(to, set()):
                fail(f"{page.name}: no heading {target}")
    print(f"ok: {count} links" if not failures else "checked the links")


blocks = []
for page in PAGES:
    text = page.read_text()
    for m in BLOCK.finditer(text):
        if m.group(2) == "error":
            blocks[-1] = (*blocks[-1][:2], f'error="{" ".join(m.group(3).split())}"', blocks[-1][3])
        elif m.group(2) == "part":
            if m.group(3) not in text[: m.start()] + text[m.end() :]:
                fail(f"{page.name}: a `part` block is different from the program")
        elif m.group(1) == "blood" or m.group(2) == "file=output":
            blocks.append((page, text[: m.start()].count("\n") + 1, m.group(2), m.group(3)))
links()
picture(blocks)
temporary = tempfile.TemporaryDirectory()
REPOSITORY = Path(temporary.name).resolve()
TAG = make_repository(REPOSITORY)
with ThreadPoolExecutor() as pool:
    parts = [pool.submit(snippets, blocks)]
    for page in PAGES:
        files = {i.removeprefix("file="): text for p, _, i, text in blocks if p == page and i.startswith("file=")}
        if files:
            parts.append(pool.submit(project, page, files))
    for part in parts:
        part.result()
sys.exit(1 if failures else 0)

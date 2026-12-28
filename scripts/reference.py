#!/usr/bin/env python3
"""Writes docs/reference.md from the comments in the code. `--check` only tells if it is old.

It fails if a public item has no comment. It leaves out the functions that only generated code calls.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs/reference.md"
SECTIONS = [
    ("Models", ["model"]),
    ("IDs", ["id"]),
    ("Fields", ["field"]),
    ("Filters", ["filter"]),
    ("Reads", ["find", "part"]),
    ("Totals", ["group"]),
    ("References", ["load"]),
    ("Writes", ["write", "upsert"]),
    ("Rules", ["check"]),
    ("Indexes", ["index"]),
    ("Raw BSON", ["raw"]),
    ("Errors", ["error"]),
    ("The live layer", ["../typeo_mongo/live", "../typeo_mongo/transaction"]),
    ("The recorder", ["recorder"]),
    ("The store", ["store"]),
]
ITEM = re.compile(r"pub (?:fn|struct|enum|trait|const|service|layer|type) ([\w.]+)")


def anchor(name):
    """`Find` and `find` are different items, so a function without an owner gets `-fn`."""
    text = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return text if name[0].isupper() else f"{text}-fn"


def body(lines, start):
    """The full text of an item that has a block, without its private parts."""
    out, depth = [], 0
    for line in lines[start:]:
        depth += line.count("{") - line.count("}")
        out.append(line)
        if depth <= 0:
            break
    shown, private, comment = [], False, []
    for line in out:
        text = line.strip()
        if text.startswith("///"):
            comment.append(line)
        elif text.startswith("priv "):
            private, comment = True, []
        else:
            shown += comment + [line]
            comment = []
    if private:
        shown.insert(len(shown) - 1 if len(shown) > 1 else 1, "    // private fields")
    return "\n".join(shown)


def items(path):
    lines = path.read_text().splitlines()
    comment = []
    for i, line in enumerate(lines):
        if line.startswith("///"):
            comment.append(line[3:].removeprefix(" "))
            continue
        found = ITEM.match(line)
        if found:
            name = found.group(1)
            hidden = name.startswith("typeo.internal.") or ".derived" in name
            if not hidden:
                if not comment:
                    sys.exit(f"{path.relative_to(ROOT) if path.is_relative_to(ROOT) else path}:{i + 1}: `{name}` has no comment")
                kind = line.split()[1]
                if kind in ("fn", "const"):
                    code = re.sub(r" \{( .*)?$", "", line) if kind == "fn" else line
                elif kind == "layer":
                    code = re.sub(r" \{$", "", line)
                else:
                    code = body(lines, i)
                yield name, comment, code
        # An attribute, or the arguments of one, stays between a comment and its item.
        if found or not line.strip() or line.startswith("namespace"):
            comment = []


def main():
    found = [(title, [x for f in files for x in items((ROOT / "typeo" / f"{f}.blood").resolve())]) for title, files in SECTIONS]
    known = {name for _, entries in found for name, _, _ in entries}

    def link(match):
        name = match.group(1)
        base = name if name in known else name.split(".")[0]
        if base not in known:
            sys.exit(f"[[{name}]] names no public item")
        return f"[`{name}`](#{anchor(base)})"

    out = [
        "# Reference",
        "",
        "<!-- Written by scripts/reference.py from the comments in the code. Do not change it here. -->",
        "",
        "Each public item of `typeo` and `typeo.mongo`. The guides in [this folder](README.md) show how to use them.",
        "",
    ]
    for title, entries in found:
        names = ", ".join(f"[`{name}`](#{anchor(name)})" for name, _, _ in entries)
        out.append(f"- **{title}:** {names}")
    for title, entries in found:
        out += ["", f"## {title}"]
        for name, comment, code in entries:
            text = re.sub(r"\[\[([\w.]+)\]\]", link, "\n".join(comment))
            out += ["", f'<a id="{anchor(name)}"></a>', "", f"### `{name}`", "", "```blood reference", code, "```", "", text]
    text = "\n".join(out) + "\n"
    if "--check" in sys.argv:
        if not OUT.exists() or OUT.read_text() != text:
            sys.exit("docs/reference.md is old: run scripts/reference.py")
        print("ok: the reference is current")
    else:
        OUT.write_text(text)


main()

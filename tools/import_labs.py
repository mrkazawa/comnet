# -*- coding: utf-8 -*-
"""Bring the lab pages of the mikrotik-guide project into this site.

    python tools/import_labs.py ../mikrotik-guide

Text and pictures are edited and tested in mikrotik-guide. This script only reads that project. It changes links and
names, so that the pages fit in this course, and writes book/labs/*.md and docs/labs/img/*.png."""
import os, posixpath, re, shutil, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "rps"))
from labs import LABS, SETUP, NAME  # noqa: E402

SRC = os.path.join(sys.argv[1], "docs")
OUT, IMG = os.path.join(ROOT, "book", "labs"), os.path.join(ROOT, "docs", "labs", "img")
PAGE = {s: p for p, *_, s in LABS} | {s: p for p, _, s in SETUP} | {"index.md": "index"}
FIX = [("Lab 1 is a line of three routers", "The network is a line of three routers"), ("(end of Lab 1)", "(end of this week's labs)"),
       ("Lab 1 is complete", "the network is complete"), ("In Lab 1: ", "In the Ports lab: "),
       ("`LAB=1` is Lab 1; each lab page gives its own command", "`LAB=1` picks the first network; each lab page gives its own command"), ("In Lab 1, run", "In the first network, run")]


def convert(src, text, used):
    here = posixpath.dirname(src)
    text = re.sub(r"\A# .*\n+", "", text)
    text = re.sub(r"(?m)^Next: .*\n?", "", text)
    text = re.sub(r" Next: \[[^\n]*", "", text)
    for a, b in FIX: text = text.replace(a, b)

    def link(m):
        label, url = m[1], m[2]
        if re.match(r"https?:|#", url): return m[0]
        path, _, anchor = url.partition("#")
        full = posixpath.normpath(posixpath.join(here, path))
        if full.startswith("img/"):
            used.add(full[4:]); return f"{label}(img/{full[4:]})"
        page = PAGE[full]
        label = re.sub(r"\[Lab \d+[^\]]*\]$", f"[{NAME.get(page, 'Labs')}]", label)
        return f"{label}({page}.md{'#' + anchor if anchor else ''})"
    return re.sub(r"(\[[^\[\]]*\]|\])\(([^)\s]+)\)", link, text)


def main():
    os.makedirs(OUT, exist_ok=True); os.makedirs(IMG, exist_ok=True); used, left = set(), []
    for src, page in PAGE.items():
        if page == "index": continue
        with open(os.path.join(SRC, src), encoding="utf-8") as f: text = convert(src, f.read(), used)
        for i, line in enumerate(text.split("\n"), 1):
            if re.search(r"\bLabs? \d", line) and not re.search(r"Lab \d+ (ready\.|network:)", line): left.append(f"{page}: {line.strip()[:150]}")
        with open(os.path.join(OUT, page + ".md"), "w", encoding="utf-8", newline="\n") as f: f.write(text.strip() + "\n")
    for x in os.listdir(IMG):
        if x not in used: os.remove(os.path.join(IMG, x))
    for x in used: shutil.copyfile(os.path.join(SRC, "img", x), os.path.join(IMG, x))
    print(len(PAGE) - 1, "pages,", len(used), "pictures"); print("\n".join(["Lab numbers that are still in the text:"] + left if left else []))


main()

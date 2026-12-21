#!/usr/bin/env python3
"""Rebuilds the site files at the repo root from src/.

    python3 src/build.py

- index.html   = terminal.src.html with data.js put in place of /*DATA*/
- terminal.svg = the animated README preview, written by make_svg.py

Edit projects in data.js (the terminal page) and in the lists in
make_svg.py (the SVG), then run this script and commit the results.
"""
import os
import subprocess
import sys

SRC = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(SRC)

with open(os.path.join(SRC, "terminal.src.html"), encoding="utf-8") as f:
    page = f.read()
with open(os.path.join(SRC, "data.js"), encoding="utf-8") as f:
    data = f.read()

if "/*DATA*/" not in page:
    sys.exit("terminal.src.html is missing the /*DATA*/ placeholder")

with open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8") as f:
    f.write(page.replace("/*DATA*/", data))
print("wrote index.html")

subprocess.run([sys.executable, os.path.join(SRC, "make_svg.py")], check=True)

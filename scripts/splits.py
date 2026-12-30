"""Sentence pieces that end or begin inside a sentence: py -3.13 scripts/splits.py [slug ...] (default: every finished section)."""
import json
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[1]
CLEAN = re.compile(r"<[^>]+>|\^\{\w+\}\)|\{tn:\w+\}|\[p\. \w+\]")
found = 0
for slug in sys.argv[1:] or sorted(p.name for p in (ROOT / "data/entries").iterdir()):
    sides = {n: json.loads((ROOT / f"data/entries/{slug}/{n}.json").read_text("utf-8"))["main"] for n in ("de", "en")}
    for i in range(len(sides["de"]) - 1):
        why = []
        for n, rows in sides.items():
            a, b = (re.sub(r"\s+", " ", CLEAN.sub("", rows[k]["text"])).strip() for k in (i, i + 1))
            if rows[i]["para"] != rows[i + 1]["para"] or rows[i]["type"] == "heading":
                continue
            if not re.search(r"[.!?:…][”“\"'’)\]]*\s*[—–-]*$", a) or re.match(r"[”“\"„'(]*[a-zäöü]", b) or a.count("(") != a.count(")"):
                why.append(f"{n}: …{a[-45:]!r} | {b[:45]!r}")
        if why:
            found += 1
            print(f"{slug} {i + 1}/{i + 2} p. {sides['de'][i]['page']}", *why, sep="\n    ")
print(found, "places")

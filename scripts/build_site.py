"""Builds docs/ from data/entries: German beside English, with Bacher's notes after the text of the chapter.

  py -3.13 scripts/build_site.py

The builder is the kit's (oskit.german; its docstring lists the files of data/). Here is only what is Bacher's own: the notes are numbered
anew on each page of the print (^{7_4}) = p. 7, note 4: the address keeps both numbers, the page shows "4"), the pages of the first edition,
and the places named by pages, not by paragraphs."""
import html
import re
import sys
from pathlib import Path

from oskit import german, toc

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[1]
GERMAN = "Die Agada der Tannaiten"
ENGLISH = "The Aggadah of the Tannaim"
ITEM = "https://archive.org/details/dieagadadertanna{vol:02d}bach"
VOLUMES = {1: "From Hillel to Akiva, 30 BCE to 135 CE", 2: "From Akiva’s death to the completion of the Mishnah, 135 to 220 CE"}
ITKIN = ('Igor Mendel Itkin (ed.), <i>Wilhelm Bacher – digital transcriptions</i>, version 1.0.1 (2026), '
         '<a href="https://github.com/mitkin89/bacher-works">github.com/mitkin89/bacher-works</a>, CC BY 4.0')


# "vol. I, p. 85" behind one of these names is the first volume of another work, not of Bacher's (list of all the places: data/pieces/w/main/vol1.py)
OTHERS = re.compile(r"(?:\b(?:Levy|Kohut|Brüll|ha-Midrasch|Jellinek|Jahrbücher|Bet[h]? Talmud|Beiträge|Alterthumskunde|Aruch|Wörterbuch|Zeitschrift|Psalmen|Bibliographie|Religionsgeschichte"
                    r"|Mischna|Abhandlungen|ha-Takkanot\]|Soferim on the passage|Ibid\.), |Rabbinowicz(?: on Berakhot 29b)? \(|Field on the verse \()$")


class Roman(int):
    """A page of a preface: V. As a number it is smaller than every page with a scan."""
    def __new__(cls, name: str):
        self = super().__new__(cls, -1)
        self.name = name
        return self

    def __format__(self, spec: str) -> str:
        return self.name

    __str__ = lambda self: self.name                           # noqa: E731


class Bacher(german.Reader):
    SLUG, AUTHOR, GERMAN, SHORT = "bacher-tannaiten", "Wilhelm Bacher", GERMAN, f"Bacher, {GERMAN}"
    ITEM, SOURCE = ITEM, ITKIN
    ABBREVIATIONS = """The short names under which Bacher cites {n} works, with the full titles, and the number of places. In the German text,
point at a short name to see its title."""
    HOME = f"""<header class="home">
<h1>{ENGLISH}</h1>
<p class="title-he src" lang="de">{GERMAN}</p>
<p class="sub">Wilhelm Bacher · two volumes (Strassburg, 1890–1903)</p>
</header>
<article>
<p>Bacher collects the aggadah of the Tannaim, the sages of the time of the Mishnah: their interpretations of the Bible, sayings, parables and debates.
He goes sage by sage, in the order of time. The first volume runs from Hillel to Akiva (30 BCE to 135 CE), the second from Akiva’s death to the
completion of the Mishnah (135 to 220 CE). His notes give the sources and compare their versions. The German text stands beside an English translation.</p>
{{about}}{{contents}}
<p class="source-attrib">First volume: second edition, 1903; second volume: 1890. Scans: Internet Archive, <a href="{ITEM.format(vol=1)}">vol. I</a>,
<a href="{ITEM.format(vol=2)}">vol. II</a>. German text: {ITKIN}.</p>
</article>
"""

    def scan(self, vol: int, page: int) -> str:
        """P. 1 of vol. I is missing in the scan of 1903 (its image shows the table of contents): the link goes to the unaltered reprint."""
        if (vol, page) != (1, 1):
            return super().scan(vol, page)
        return ('<a class="scanlink" href="https://archive.org/details/dieagadadertanna0000bach/page/n12/mode/1up" data-scan-label="Vol. I, p. 1" '
                'title="Scan of Vol. I, p. 1 (from the reprint)">p.&nbsp;1</a>')

    def convert(self, t: str, lang: str, vol: int, before: str = "", second=None) -> str:
        t = self.here(t, lang, vol)
        t = re.sub(r" ?\[p\. ([IVX]+)\]", r' <span class="pg">p.&nbsp;\1</span>' if lang == "de" else "", t)          # the prefaces: no scan
        if vol == 2:                                           # volume II cites volume I by the pages of 1884
            t = re.sub(r"\bvol\. I, pp?\. (\d+)" if lang == "en" else r"\boben I, (\d+)", self.first, t)
        t = re.sub(r'<e n="(\d+)"></e>', r'<span class="ed1" id="ed1-\1" title="Page \1 of the first edition (1884) begins here">[1884: \1]</span>' if lang == "de" else "", t)
        return super().convert(t, lang, vol, before, second)

    def first(self, m) -> str:
        """vol. I, p. 407: the place where p. 407 of the first edition begins."""
        if not hasattr(self, "ed1"):
            self.ed1 = {int(n): p["file"] for p in self.pages if p["vol"] == 1 for s in p["slugs"]
                        for x in self.data(f"entries/{s}/de.json")["main"] for n in re.findall(r'<e n="(\d+)">', x["text"])}
        if OTHERS.search(re.sub(r"<[^>]+>", "", m.string[max(0, m.start() - 400):m.start()])):
            return m[0]
        file = self.ed1.get(int(m[1]))
        return f'<a class="xref" href="{file}#ed1-{m[1]}" title="Page {m[1]} of the first edition (1884) of volume I">{m[0]}</a>' if file else m[0]

    def prepare(self, p: dict, slug: str, de: dict, en: dict) -> None:
        for x in de["main"] + de["notes"]:
            if not isinstance(x["page"], int):
                x["page"] = Roman(x["page"])
        super().prepare(p, slug, de, en)

    def here(self, t: str, lang: str, vol: int) -> str:
        """The cross-references to notes of the same volume: a link when the page is on the site."""
        def one(m) -> str:
            file = next((p["file"] for p in self.pages if p["vol"] == vol and f"^{{{m[1]}}})" in self.calls_of(p)), None)
            return f'<a class="xref" href="{file}#{lang}-n{m[1]}">{m[2]}</a>' if file else m[2]
        return re.sub(r'<a r="here:(\w+)">(.*?)</a>', one, t)

    def calls_of(self, p: dict) -> set:
        if "calls" not in p:
            p["calls"] = {x["marker"] for s in p["slugs"] for x in self.data(f"entries/{s}/de.json")["notes"]}
        return p["calls"]

    def where(self, p: dict, about: str) -> str:
        c = p["chapter"]
        pages = f"pp. {p['from']}–{p['to']}" if p["to"] > p["from"] else f"p. {p['to']}"
        if not p["to"]:
            return f"Volume {'I' * c['vol']}"                 # a preface
        name = "" if not c["n"] else f", chapter {c['n']}" + (f", {c['en']}" if c["en"] != p["en"] else "")
        return f"Volume {'I' * c['vol']}{name} · {pages}"

    def write(self, name: str, head: str, body: str) -> None:
        body = re.sub(r'<p class="contents"></p>\n', "", body)
        body = self.here(body, "en", next((p["vol"] for p in self.pages if p["file"] == name), 1))    # in the translator's notes
        body = re.sub(r'<a r="([^"]*)">(.*?)</a>', lambda m: f'<a class="ref sef" href="{html.escape(self.sefaria(m[1]))}">{m[2]}</a>', body)
        body = re.sub(r">\w+_(\w+)</a>", r">\1</a>", body)                                       # the number of a note as it is printed
        body = re.sub(r"note (\d+)_(\w+)(, p\. \d+)?", r"note \2, p. \1", body)
        body = re.sub(r'id="u(\d+)" data-label="§ \d+, (p\. \w+)"', r'id="u\1" data-label="row \1, \2"', body)
        super().write(name, head, body)

    def label(self, p: dict) -> str:
        return f"Vol. {'I' * p['vol']}, ch. {p['chapter']['n']}" if p["chapter"]["n"] else f"Vol. {'I' * p['vol']}, {p['en']}"

    def index(self) -> None:
        """The contents: a group for each volume, a line for each page; no German titles (owner, 30-Dec-2026)."""
        groups = []
        for vol in sorted({c["vol"] for c in self.plan}):
            items = []
            for c, q in ((c, q) for c in self.plan if c["vol"] == vol for q in c["parts"]):
                p = next(p for p in self.layout if p["key"] == q["key"])
                count = "" if not p["to"] else f"pp. {p['from']}–{p['to']}" if p["to"] > p["from"] else f"p. {p['to']}"
                items.append({"href": p["file"] if p["done"] else "", "n": c["n"], "title": f'{" · ".join(q.get("all", [q["en"]]))} <span class="cnt">{count}</span>'})
            groups.append({"title": f"Volume {'I' * vol}", "desc": VOLUMES[vol], "open": any(p["done"] for p in self.layout if p["vol"] == vol), "sections": [{"label": None, "items": items}]})
        done, whole = len(self.pages), len(self.layout)
        note = "" if done == whole else f"{done} of {whole} pages are translated. About {self.percent()}% of the work is done, counted in words."
        contents = re.sub(r'<a href="">(.*?)</a>', r'<span class="todo">\1</span>', toc.render(groups, extras=("Lists", self.LISTS), note=note))
        about = '<p class="about-link"><a href="background.html">Background for the reader →</a></p>\n' if (self.root / "BACKGROUND.md").exists() else ""
        self.write("index.html", f"{self.AUTHOR}, {self.GERMAN}: German and English", self.HOME.format(about=about, contents=contents))

    def work(self) -> dict:
        first = next((p for p in self.pages if p["chapter"]["n"]), self.pages[0])
        return {
            "schema": 1, "slug": self.SLUG, "order": 73, "kind": "translation", "source_lang": "de",
            "title": f"Wilhelm Bacher, *{GERMAN}*", "short_title": f"*{GERMAN}*", "author": "Wilhelm Bacher (1850–1913)",
            "status_label": self.status("Complete · two volumes"),
            "start": first["file"], "start_label": first["en"],
            "summary": "The aggadah of the Tannaim, sage by sage, from Hillel to Judah the Prince (Strassburg, 1890–1903): the German text with its notes and an English translation.",
            "base_edition": {"label": "Strassburg: vol. I, 2nd ed., 1903; vol. II, 1890; scan: Internet Archive", "scan_url": ITEM.format(vol=1), "scan_rights": {"name": "public domain"}},
            "method": "German text from Igor Mendel Itkin (ed.), Wilhelm Bacher – digital transcriptions (version 1.0.1, 2026, CC BY 4.0), "
                      "compared with the scan and corrected; English translation with AI models.",
            "cite": f"Wilhelm Bacher, *{GERMAN}*, German text with English translation, ed. Ezra Brand. Open Seforim",
            "url": f"https://openseforim.org/{self.SLUG}/", "repo": f"https://github.com/openseforim/{self.SLUG}",
            "licence": {"name": "CC BY-SA 4.0 (texts and translations); code: MIT", "url": "https://creativecommons.org/licenses/by-sa/4.0/"}}


if __name__ == "__main__":
    Bacher(ROOT).main()

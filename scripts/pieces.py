"""The pieces for the translating agents: the kit's `oskit.pieces` on Bacher's *Die Agada der Tannaiten* (commands: see the kit).

  py -3.13 scripts/pieces.py plan 3 4             py -3.13 scripts/pieces.py split 3:hillel --auto

A section is a number in Itkin's edition (corpora/bacher-itkin/data/texts/agada-der-tannaiten.json, CC BY 4.0): 3 = Hillel; data/layout.json
has the number and the slug of each. What stays of its marks:
  ^{7_4})                          the call of note 4 of p. 7 (the notes of the print begin again with 1 on each page); the page shows "4"
  [p. 7]                           a printed page begins here
  <e n="10"></e>                   p. 10 of the first edition (1884) begins here (volume I; volume II cites it by these pages). Only in the German
  <a r="here:7_4">S. 7, Anm. 4</a> a cross-reference to a note of the same volume
  <abbr t="...">Weiß</abbr>        an abbreviation with its explanation"""
import functools
import json
import re
import sys
from pathlib import Path

from oskit.pieces import Work

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[1]
JUDAICA = [ROOT.parent]
SUP, NOTE = '<sup class="footnote-marker">', '<i class="footnote">'
JOIN = {(13, 4), (23, 24), (38, 3), (41, 3), (58, 12), (59, 49), (69, 3), (98, 11), (99, 23)}               # (section, paragraph): the digital text begins a paragraph where only a page begins, inside a sentence
ED1 = [(19, 'chluß der Sage, ', 173, 174), (23, 'en.</i> Akiba ', 207, 297)]      # wrong page numbers of 1884 in the digital text: section, the words before, the number, the right one
PAGE = re.compile(r"\[(?:II, )?S\. ([\dIVX]+)\]")


@functools.cache
def itkin() -> dict:
    path = next(p for p in (j / "corpora/bacher-itkin/data/texts/agada-der-tannaiten.json" for j in JUDAICA) if p.exists())
    out = {i: s for i, s in enumerate(json.loads(path.read_text("utf-8"))["text"], 1)}
    for n, words, bad, good in ED1:
        k = [i for i, x in enumerate(out[n]) if f"{words}<small>[¹{bad}]" in x]
        assert len(k) == 1, (n, bad, k)
        out[n][k[0]] = out[n][k[0]].replace(f"{words}<small>[¹{bad}]", f"{words}<small>[¹{good}]")
    k = next(i for i, x in enumerate(out[23]) if "in folgenden drei Regeln<sup" in x)      # p. 275 ends inside "Regeln" (scan): the mark goes before the word, its note 1 is on p. 276
    out[23][k] = out[23][k].replace(" <small>[S. 276]</small>", "", 1).replace("folgenden drei Regeln<sup", "folgenden drei <small>[S. 276]</small> Regeln<sup", 1)
    return out


def marks(t: str) -> str:
    t = re.sub(r'<a class="aref" data-sref="Agada der Tannaiten [^"]*"[^>]*>(S\. (\d+))</a>, Anm\. (\d+)', r'<a r="here:\2_\3">\1, Anm. \3</a>', t)
    t = re.sub(r'<a class="aref"[^>]*>(.*?)</a>', r"\1", t)                 # other links inside Itkin's library
    t = re.sub(r'<abbr class="gab kbib" data-t="([^"]*)">(.*?)</abbr>(\w*)', r'<abbr t="\1">\2\3</abbr>', t)
    t = re.sub(r"<small>\[¹(\d+)\]</small>", r'<e n="\1"></e>', t)
    t = re.sub(r"<small>(\[(?:II, )?S\. [\dIVX]+\])</small>", r"\1", t)
    t = PAGE.sub(r"[p. \1]", t)
    t = re.sub(r" (\[p\. \w+\])([,;.:])", r"\2 \1", t)                       # the comma belongs to the page before
    return re.sub(r"\s+", " ", t.replace("<br>", " ")).strip()


def early_pages(t: str, page) -> str:
    """Where the numbers of the notes begin again before the page mark, the digital text has the mark a word too late (pp. 94, 122, 275):
    it goes before the word that has the note."""
    last = 0
    for m in re.finditer(re.escape(SUP) + r"(\d+)</sup>|" + PAGE.pattern, t):
        if m[1] is None:
            last = 0
        elif int(m[1]) <= last:
            mark = next(x for x in re.finditer(r" ?<small>" + PAGE.pattern + "</small>", t[m.end():]))
            word = t.rindex(" ", 0, m.start()) + 1
            a, b = m.end() + mark.start(), m.end() + mark.end()
            return early_pages(t[:word] + mark[0].strip() + " " + t[word:a] + t[b:], page)
        else:
            last = int(m[1])
    return t


def take_notes(t: str, page) -> tuple:
    """The notes stand in the text, behind their numbers, in an <i> that can hold others. -> text, notes, the last page."""
    out, notes, at = [], [], 0
    t = early_pages(t, page)
    for m in re.finditer(re.escape(SUP) + r"(\w+)</sup>", t):
        before = t[at:m.start()]
        page = ([page] + PAGE.findall(before))[-1]
        if not t.startswith(NOTE, m.end()):
            raise SystemExit(f"p. {page}: a call without its note: {m[1]}")
        out.append(before + f"^{{{page}_{m[1]}}})")
        at, depth = m.end(), 0
        for x in re.finditer(r"<i\b[^>]*>|</i>", t[at:]):
            depth += -1 if x[0] == "</i>" else 1
            if not depth:
                notes.append({"marker": f"^{{{page}_{m[1]}}})", "page": int(page), "text": marks(t[at + len(NOTE):at + x.start()])})
                at += x.end()
                break
    out.append(t[at:])
    return marks("".join(out)), notes, ([page] + PAGE.findall(t[at:]))[-1]


def first_page(n: int):
    """The page on which section n begins: the last mark before it, when it has none at its head."""
    head = PAGE.match(re.sub(r"<[^>]+>", "", itkin()[n][0]))
    if head:
        return head[1]
    return next(p[-1] for k in range(n - 1, 0, -1) if (p := PAGE.findall(" ".join(itkin()[k]))))


def source(key: str) -> dict:
    main, notes, page = [], [], first_page(int(key))
    for t in itkin()[int(key)]:
        start = page
        text, own, page = take_notes(t, page)
        notes += own
        m = re.match(r"\[p\. (\w+)\] ", text)
        if m:
            start, text = m[1], text[m.end():]
        head = re.fullmatch(r'<b>(?:(?!</b>).)*</b>(?:\^\{\w+\}\)|<e n="\d+"></e>|\s|\.)*', text)
        main.append({"type": "heading" if head else "body", "page": int(start) if start.isdigit() else start, "sec": int(key), "text": text})
    for i in sorted((i for n, i in JOIN if n == int(key)), reverse=True):    # the page goes into the text
        x = main.pop(i - 1)
        main[i - 2]["text"] += f" [p. {x['page']}] {x['text']}"
    return {"main": main, "notes": notes, "meta": {"section": key}}


class Tannaiten(Work):
    # a full stop behind these words ends no sentence
    ABBR = frozenset("""Ab Ag Am Amor Anf Aufl Ausg Bar Bech Ber Berach Berachoth Cap cap Chag Chron citirt Comm Dan Deut Dikd Einl erg Erub Esth Ex Exod Ez Ezech Gen gew
        Gitt Hadd Hebr hebr Hoh Hos Jahrg Jalk Jeb Jebam jer Jer Jerm Jes Jos jerus Jeruschalmi jüd Kap Kel Keth Kid Kidd Kil Klagel Koh Kohel Kön Lev Mal Mas Matth Mech Meg Men
        Mich Midr Mischn Mon Monatsschr mor Ned Nedar Neg Nr Num pal Pes Pesach Pesik Prov Ps Rabb Rosch s.v S Sam Sanh Schebuoth Seb Sabb Sifr Sit Sopher spr st St Sukk
        Taan Tanch Tos Tossaf unt Us v viell Vgl vgl Vorr Z Zach Zeb Zebach z.B d.h a.a.O""".split())


WORK = Tannaiten(ROOT, source, SRC="de", WORDS=4500, CHAPTER=13000, MARK=re.compile(r"\^\{\w+_\w+\}\)"))

if __name__ == "__main__":
    raise SystemExit(WORK.main())

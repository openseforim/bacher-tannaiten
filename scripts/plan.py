"""data/plan.json (the chapters), data/layout.json (the pages of the site) and data/images.json, from Itkin's edition, which stays outside
the repository; the build reads only the files.

  py -3.13 scripts/plan.py

One section of the edition is a chapter, or one sage of a chapter that has several. A page of the site is one long section or a run of short
ones of the same chapter, at most PAGE words. from, to = the printed pages. The names here are the names that the English uses."""
import json
import re

from pieces import ROOT, WORK, itkin, source

PAGE = 9000
OFFSET = {1: 10, 2: 12}                                  # number of the image file = printed page + OFFSET
# Itkin's number -> slug, English name. The short sections of volume II (71-136) get their names when their turn comes.
NAMES = {
    1: ("preface-1", "Preface"), 3: ("hillel", "Hillel"), 4: ("schools", "The schools of Hillel and Shammai"), 5: ("yohanan-ben-zakkai", "Yoḥanan ben Zakkai"),
    6: ("ch-4", "The contemporaries and disciples of Yoḥanan ben Zakkai"), 7: ("zadok", "Zadok"), 8: ("eleazar-ben-zadok", "Eleazar ben Zadok"),
    9: ("hanina-deputy", "Ḥanina, the deputy high priest"), 10: ("nehunya", "Neḥunya ben ha-Kanah"), 11: ("nahum", "Naḥum of Gimzo"), 12: ("ben-petura", "Ben Petura"),
    13: ("eliezer-ben-jacob", "Eliezer ben Jacob"), 14: ("yose-ha-kohen", "Yose ha-Kohen"), 15: ("eleazar-ben-arakh", "Eleazar ben Arakh"), 16: ("gamaliel-2", "Gamaliel II"),
    17: ("eliezer", "Eliezer ben Hyrcanus"), 18: ("eliezer-and-joshua", "Eliezer ben Hyrcanus and Joshua ben Ḥananiah"), 19: ("joshua", "Joshua ben Ḥananiah"),
    20: ("eleazar-of-modiin", "Eleazar of Modi'in"), 21: ("eleazar-ben-azariah", "Eleazar ben Azariah"), 22: ("ishmael", "Ishmael ben Elisha"), 23: ("akiva", "Akiva ben Joseph"),
    24: ("ch-13", "The contemporaries and older disciples of Akiva"), 25: ("tarfon", "Tarfon"), 26: ("yose-the-galilean", "Yose the Galilean"), 27: ("yohanan-ben-nuri", "Yoḥanan ben Nuri"),
    28: ("eleazar-hisma", "Eleazar Ḥisma"), 29: ("samuel-ha-katan", "Samuel ha-Katan"), 30: ("hanina-ben-antigonus", "Ḥanina ben Antigonus"), 31: ("judah-ben-betera", "Judah ben Betera"),
    32: ("mattiah-ben-heresh", "Mattiah ben Ḥeresh"), 33: ("hananiah-nephew", "Ḥananiah, the nephew of Joshua"), 34: ("yose-ben-durmaskit", "Yose ben Durmaskit"),
    35: ("hanina-ben-teradyon", "Ḥanina ben Teradyon"), 36: ("yose-ben-kisma", "Yose ben Kisma"), 37: ("eleazar-ben-perata", "Eleazar ben Perata"), 38: ("judah-ben-bava", "Judah ben Bava"),
    39: ("ben-azzai", "Shimon ben Azzai"), 40: ("ben-zoma", "Shimon ben Zoma"), 41: ("elisha-ben-avuyah", "Elisha ben Avuyah"), 42: ("hananiah-ben-hakhinai", "Ḥananiah ben Ḥakhinai"),
    43: ("hanina-ben-gamaliel", "Ḥanina (Ḥananiah) ben Gamaliel"), 44: ("hananiah-ben-judah", "Ḥananiah ben Judah"), 45: ("eleazar-of-bartota", "Eleazar ben Judah of Bartota"),
    46: ("levitas", "Levitas of Yavneh"), 47: ("shimon-ha-timni", "Shimon ha-Timni"), 48: ("shimon-of-shikmona", "Shimon of Shikmona"), 49: ("hidka", "Ḥidka"),
    50: ("shimon-ben-tarfon", "Shimon ben Tarfon"), 51: ("yohanan-ben-beroka", "Yoḥanan ben Beroka"), 52: ("appendix-1", "Appendix I"),
    53: ("appendix-2", "Appendix II: Aggadah as one of the three branches of the ancient Jewish study of tradition"), 54: ("corrections-1", "Corrections and additions"),
    57: ("preface-2", "Preface"), 58: ("meir", "Meir"), 59: ("shimon-bar-yohai", "Shimon bar Yoḥai"), 60: ("yose-ben-halafta", "Yose ben Ḥalafta"), 61: ("judah-bar-ilai", "Judah bar Ilai"),
    62: ("judah-and-nehemiah", "Judah and Nehemiah"), 63: ("eleazar-ben-shammua", "Eleazar ben Shammua"), 64: ("eliezer-ben-jacob-2", "Eliezer ben Jacob II"),
    65: ("eliezer-ben-yose", "Eliezer, the son of Yose the Galilean"), 66: ("joshua-ben-korha", "Joshua ben Korḥa"), 67: ("shimon-ben-gamaliel-2", "Shimon ben Gamaliel II"),
    68: ("school-of-ishmael", "From the school of Ishmael"), 69: ("josiah-and-jonathan", "Josiah and Jonathan"), 70: ("ch-2-13", "Other Tannaim of the first period after Hadrian"),
    71: ("yohanan-ha-sandlar", "Yoḥanan ha-Sandlar"), 72: ("abba-saul", "Abba Saul"), 73: ("ishmael-ben-yohanan", "Ishmael, the son of Yoḥanan ben Beroka"),
    74: ("hananiah-ben-akavyah", "Ḥananiah ben Akavyah"), 75: ("issi-ben-akavyah", "Issi ben Akavyah"), 76: ("issi-ben-judah", "Issi ben Judah"),
    77: ("hananiah-ben-akashyah", "Ḥananiah ben Akashyah"), 78: ("nehorai", "Nehorai"), 79: ("reuben-ben-aristobulus", "Reuben ben Aristobulus"), 80: ("yannai", "Yannai"),
    81: ("dostai-ben-yannai", "Dostai ben Yannai"), 82: ("abba-yose-ben-dostai", "Abba Yose ben Dostai"), 83: ("dosa", "Dosa"), 84: ("dostai-ben-judah", "Dostai ben Judah"),
    85: ("shimon-ben-judah", "Shimon ben Judah of Kefar Ikos"), 86: ("ahai-ben-josiah", "Aḥai ben Josiah"), 87: ("jacob", "Jacob"), 88: ("symmachus", "Symmachus ben Joseph"),
    89: ("yitzhak", "Isaac"), 91: ("eleazar-ben-shimon", "Eleazar ben Shimon"), 92: ("ishmael-ben-yose", "Ishmael ben Yose"), 93: ("eleazar-ben-yose", "Eleazar ben Yose"),
    94: ("menahem-ben-yose", "Menaḥem ben Yose"), 95: ("eurydemus-ben-yose", "Eurydemus ben Yose"), 96: ("yose-ben-judah", "Yose ben Judah"),
    101: ("shimon-ben-yose", "Shimon ben Yose ben Lakonya"), 102: ("shimon-ben-menasia", "Shimon ben Menasia"), 103: ("judah-ben-lakish", "Judah ben Lakish"),
    104: ("pinhas-ben-yair", "Pinḥas ben Yair"), 105: ("eleazar-ha-kappar", "Eleazar ha-Kappar"), 106: ("bar-kappara", "Bar Kappara"), 107: ("hiyya", "Ḥiyya"),
    108: ("shimon-ben-halafta", "Shimon ben Ḥalafta"), 109: ("levi-ben-sisi", "Levi ben Sisi"), 110: ("benaiah", "Benaiah (or Bannaiah, Bannaah)"), 111: ("simai", "Simai"),
    113: ("abba-benjamin", "Abba Benjamin"), 114: ("abba-doresh", "Abba Doresh"), 115: ("abba-yose-of-mahoz", "Abba Yose of Maḥoz"), 116: ("abba-kohen", "Abba Kohen of Bardela"),
    117: ("avshalom", "Avshalom the Elder"), 118: ("aha", "Aḥa"), 119: ("antigonus", "Antigonus"), 120: ("halafta-of-kefar-hananyah", "Ḥalafta of Kefar Ḥananyah"),
    121: ("hananiah-of-tibeim", "Ḥananiah of Tibeim"), 122: ("hanina-ben-idi", "Ḥanina ben Idi"), 123: ("eleazar-ben-ahvai", "Eleazar ben Aḥvai"), 124: ("eliezer-ben-thaddai", "Eliezer ben Thaddai"),
    125: ("gamaliel-3", "Gamaliel III"), 126: ("jacob-of-kefar-hittaya", "Jacob of Kefar Ḥittaya"), 127: ("judah-ben-hananiah", "Judah ben Ḥananiah"), 128: ("judah-ben-tema", "Judah ben Tema"),
    129: ("yohanan-ben-torta", "Yoḥanan ben Torta"), 130: ("yose-ben-assi", "Yose ben Assi"), 131: ("yose-ben-hanina", "Yose ben Ḥanina"), 132: ("yose-ben-eleazar", "Yose ben Eleazar"),
    133: ("yose-ben-elisha", "Yose ben Elisha"), 134: ("menahem-of-gallaya", "Menaḥem of Gallaya"), 135: ("shimon-of-kitron", "Shimon of Kitron"), 136: ("theodosius", "Theodosius (Theudas?) of Rome"),
    90: ("ch-2-14", "The sons of Akiva's disciples"), 97: ("shimon-ben-eleazar", "Shimon ben Eleazar"), 98: ("nathan", "Nathan"), 99: ("judah-the-prince", "Judah I, the Patriarch"),
    100: ("ch-2-18", "The contemporaries of Judah I"), 112: ("ch-2-19", "Tannaim of various and uncertain times"), 137: ("additions-2", "Additions to the first volume"),
}
# a long section in parts for several agents: number -> the last paragraph of each part but the last; slug-1, slug-2, ... on one page
CUTS = {5: [6], 16: [5], 17: [10, 20], 18: [8, 19], 19: [8, 19], 20: [14, 23], 21: [4], 22: [15, 24], 23: [9, 22, 29, 41, 48, 57, 63], 26: [7], 39: [6], 52: [7],
        58: [5, 11, 15, 21, 25, 30, 34], 59: [7, 15, 23, 29, 42, 48, 54, 59], 60: [7, 18, 35, 41], 61: [5, 12, 20], 62: [9, 17, 19, 21, 37], 65: [4], 66: [5], 68: [4], 69: [2],
        97: [6], 98: [8], 99: [9, 20], 106: [5]}
# a very long section on several pages of the site: number -> (file, name, the last of its parts in CUTS). The file names stay for ever.
SPLIT = {23: [("akiva", "Akiva: Maxims. Israel", 3), ("akiva-exegesis", "Akiva: Study and exegesis", 5), ("akiva-homiletics", "Akiva: Homiletics. God and the world", 8)],
         58: [("meir", "Meir: Life, maxims, study", 3), ("meir-exegesis", "Meir: Israel and the nations. Exegesis", 6), ("meir-homiletics", "Meir: Homiletics. God and the world", 8)],
         59: [("shimon-bar-yohai", "Shimon bar Yoḥai: Life, maxims, study", 3), ("shimon-bar-yohai-exegesis", "Shimon bar Yoḥai: Israel. Exegesis", 5),
              ("shimon-bar-yohai-homiletics", "Shimon bar Yoḥai: Biblical figures. Homiletics", 7), ("shimon-bar-yohai-parables", "Shimon bar Yoḥai: Parables. God and the world", 9)],
         60: [("yose-ben-halafta", "Yose ben Ḥalafta: Life, maxims, dialogues", 3), ("yose-ben-halafta-exegesis", "Yose ben Ḥalafta: Exegesis and homiletics", 5)],
         61: [("judah-bar-ilai", "Judah bar Ilai: Life, maxims, Israel", 2), ("judah-bar-ilai-exegesis", "Judah bar Ilai: Exegesis and homiletics", 4)],
         62: [("judah-and-nehemiah", "Judah and Nehemiah: Dialogues", 2), ("judah-and-nehemiah-exegesis", "Judah and Nehemiah: Exegesis", 6)],
         99: [("judah-the-prince", "Judah I, the Patriarch: Life and sayings", 2), ("judah-the-prince-exegesis", "Judah I, the Patriarch: Exegesis", 3)]}
LEFT_OUT = {2, 55, 56, 138, 139}                         # tables of contents and indexes
FRONT, BACK = {1, 57}, {52, 53, 54, 137}
ROMAN = re.compile(r"^([IVX]+)\. ")


def lines(rows: list) -> str:
    return "[\n" + ",\n".join(" " + json.dumps(r, ensure_ascii=False) for r in rows) + "\n]\n"


def main() -> None:
    chapters, parts = [], []
    for n in itkin():
        if n in LEFT_OUT:
            continue
        d, vol = source(str(n)), 1 if n < 56 else 2
        de = re.sub(r"<[^>]+>|\^\{\w+\}\)|\[p\. \w+\]", "", d["main"][0]["text"]).strip().rstrip(".")
        words = sum(WORK.words(x["text"]) for x in d["main"] + d["notes"])
        pages = [int(p) for x in d["main"] for p in [x["page"], *WORK.PAGE.findall(x["text"])] if str(p).isdigit()] or [0]
        m = None if n in BACK | FRONT else ROMAN.match(de)
        de = "Vorwort" if n in FRONT else re.sub(r"^(?:[IVX]+|\d+)\. ", "", de)
        slug, en = NAMES.get(n, (f"s{n:03}", de))
        if m or n in BACK | FRONT:
            chapters.append({"vol": vol, "n": m[1] if m else "", "de": de, "en": en, "parts": []})
        sections = [[slug, str(n), words]]
        if n in CUTS:
            ends, sections = [0, *CUTS[n], len(d["main"])], []
            for k, (lo, hi) in enumerate(zip(ends, ends[1:]), 1):
                part = WORK.raw(f"{n}@{lo + 1}-{hi}")
                sections.append([f"{slug}-{k}", f"{n}@{lo + 1}-{hi}", sum(WORK.words(x["text"]) for x in part["main"] + part["notes"])])
        at = 0
        for file, name, to in SPLIT.get(n, []):
            own = [WORK.raw(s[1])["main"] for s in sections[at:to]]
            span = [int(q) for d in own for x in d for q in [x["page"], *WORK.PAGE.findall(x["text"])] if str(q).isdigit()]
            parts.append((chapters[-1], {"sections": sections[at:to], "n": n, "slug": file, "de": de, "en": name, "from": min(span), "to": max(span), "words": sum(s[2] for s in sections[at:to]), "alone": True}))
            at = to
        if n in SPLIT:
            assert at == len(sections), n
            continue
        parts.append((chapters[-1], {"sections": sections, "n": n, "slug": slug, "de": de, "en": en, "from": min(pages), "to": max(pages), "words": words}))
    layout, last = [], None
    for c, p in parts:
        if last and last["c"] is c and not p.get("alone") and not last["alone"] and sum(s[2] for s in last["sections"]) + p["words"] <= PAGE:
            last["sections"] += p["sections"]
            last["to"] = max(last["to"], p["to"])
            last["names"].append((p["en"], p["de"]))
        else:
            last = {"c": c, "file": p["slug"], "key": p["slug"], "sub": 0, "vol": c["vol"], "from": p["from"], "to": p["to"], "sections": p["sections"], "names": [(p["en"], p["de"])], "alone": p.get("alone", False)}
            layout.append(last)
    for x in layout:
        c, names, _ = x.pop("c"), x.pop("names"), x.pop("alone")
        if len(names) > 1 and names[0][0] == c["en"]:                        # the heading of a chapter with several sages is no sage
            names = names[1:]
        en, de = ((names[0][k] if len(names) == 1 else f"{names[0][k]} – {names[-1][k]}") for k in (0, 1))
        c["parts"].append({"key": x["key"], "letter": "", "de": de, "en": en, "from": x["from"], "to": x["to"], "words": sum(s[2] for s in x["sections"]),
                           **({"all": [e for e, _ in names]} if len(names) > 2 else {})})        # every sage of the page, for the contents
    last_page = {v: max(x["to"] for x in layout if x["vol"] == v) for v in OFFSET}
    images = {str(v): {str(p): p + o for p in range(1, last_page[v] + 1)} for v, o in OFFSET.items()}
    for name, text in (("plan", lines(chapters)), ("layout", lines(layout)), ("images", json.dumps(images) + "\n"), ("page-starts", "[]\n")):
        (ROOT / f"data/{name}.json").write_text(text, "utf-8", newline="\n")
    for x in layout:
        print(f"{x['vol']} {x['file']:22} pp. {x['from']}-{x['to']} {sum(s[2] for s in x['sections']):6} {[s[1] for s in x['sections']]}")
    print(f"{len(chapters)} chapters, {len(layout)} pages, {sum(s[2] for x in layout for s in x['sections']):,} words")


if __name__ == "__main__":
    main()

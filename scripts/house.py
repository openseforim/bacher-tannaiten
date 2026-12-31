"""Small things that must be alike in the whole work, in the English of the pieces: py -3.13 scripts/house.py PIECE ...  (before the merge)
A dash at the end of a row (Bacher's separator between short remarks) goes out; one form of the names and formulas in SAME."""
import json
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[1]
SAME = [(r"\bblessed be he\b", "blessed be He"), (r"\bMat(?:y|i)a ben (?:Ḥarash|Ḥeresh)\b", "Mattiah ben Ḥeresh"), (r"\bMattiah ben Ḥarash\b", "Mattiah ben Ḥeresh"),
        (r"\bAbba Shaul\b", "Abba Saul"), (r"\bNakdimon ben Gorion\b", "Nakdimon ben Gurion"), (r"\bAcre\b", "Akko"), (r"\bHagiographa\b", "Ketuvim"), (r"\bPappos\b", "Pappus"), (r"\b(evil|good) impulse\b", r"\1 inclination"), (r"<i>[Mm]inim</i>", "Minim"), (r"\bBeth?[ -][Hh]a-?m?[Mm]idrasch\b", "Bet ha-Midrasch"), (r"\bYoḥanan the Sandal-?maker\b", "Yoḥanan ha-Sandlar"),
        (r"\b(ff?)\.((?:</a>|\^\{\w+\}\))*)\.(?![.\s]*\.)", r"\1.\2"),      # "2:16 f.." at the end of a sentence
        (r"\b(?:[Tt]hirteen|13) rules\b", "Thirteen Rules"), (r"\bin human language\b", "in the language of human beings"),
        (r"(?<=[a-z,;\]>] )(?<!blessed be )Himself\b(?!-| who| by who| to who| and to you| belongs)", "himself"),
        (r"(?<=[a-z,;\]>] )(?<!blessed be )He\b(?!-| who| by who| to who| and to you| belongs)", "he"),
        (r"(?<=[a-z,;\]>] )(?<!blessed be )His\b(?!-| who| by who| to who| and to you| belongs)", "his"),
        (r"(?<=[a-z,;\]>] )(?<!blessed be )Him\b(?!-| who| by who| to who| and to you| belongs)", "him"),      # God: small, but "to Him who spoke"
        (r"\bModiite\b", "Modi'ite"),
        (r'"(\^\{\w+\}\))!', r'!"\1'),      # the closing quotation mark stands behind "!"
        (r"\bhis partner in controversy\b", "his opponent in their disputes"), (r"\bcontroversies\b", "disputes"), (r"\bcontroversy\b", "dispute"),      # owner, 30-Dec-2026
        (r"<b>(\d+\. .*?)\.</b>", r"<b>\1</b>"),
        (r'(?<=[a-zāēīōūḥṭ)\]’\'>])(?<!\bff)(?<!\betc)(?<!\bibid)(?<!\bvol)(?<!\b[a-z])([.,;])("?)((?:\^\{\w+\}\))+)(?![.,;:])', r"\2\3\1")]      # the note mark stands before the stop and the comma
SAME.append((r'(^|[.!?]"? )(\[p\. \d+\] )(he|his|him|himself)\b', lambda m: m[1] + m[2] + m[3].capitalize()))      # a sentence that begins behind a page mark
SAGE = r"(?:ben|bar|the|of|R\\.|Abba|Akiva|Berurya?i?ah|Dosa|Dostai|Eleazar|Eliezer|Elisha|Avuyah|Gamaliel|Galilean|Hadrian|Ḥanina|Ḥananiah|Ḥakhinai|Hillel|Ḥiyya|Huna|Hyrcanus|Ilai|Ishmael|Jonathan|Joshua|Josiah|Judah|Levi|Lakish|Meir|Modi'in|Nathan|Nehemiah|Nehorai|Pappus|Perata|Rav|Rava|Rabbi|Samuel|Shimon|Shammua|Tarfon|Yannai|Yitzḥak|Yoḥai|Yoḥanan|Yose|Yonah|Zakkai|Azariah|Bar Kappara|Ephraim|Maksha'a|Aḥer|ha-Kappar|Yair|Pinḥas|Mari|Kahana|Nuri|Korḥah?|Isaac|Ḥalafta|I|II)"
SAME.append((rf"<i>((?:{SAGE}[ -]?)+(?:'s?|’s?)?,?)</i>", r"\1"))      # names of sages are roman (Bacher's spaced type)
for name in sys.argv[1:]:
    f = ROOT / f"data/pieces/{name}.json"
    rows, n = json.loads(f.read_text("utf-8")), 0
    for r in rows:
        t = r["en"]
        if "para" in r:
            t = re.sub(r"\s*[—–]+$", "", t)
        for a, b in SAME:
            t = re.sub(a, b, t)
        n += t != r["en"]
        r["en"] = t
    f.write_text("[\n" + ",\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n]\n", "utf-8", newline="\n")
    print(name, n, "rows changed")

# Wilhelm Bacher, *Die Agada der Tannaiten*: German and English

A reading edition of Bacher's collection of the aggadah of the Tannaim, sage by sage (vol. I, 2nd ed., Strassburg 1903; vol. II, 1890), with an
English translation beside the German text. Live: <https://openseforim.org/bacher-tannaiten/>. The state is on the index page.

## Sources

- German text: Igor Mendel Itkin (ed.), *Wilhelm Bacher – digital transcriptions*, version 1.0.1 (2026), <https://github.com/mitkin89/bacher-works>, CC BY 4.0.
  It is compared with the scan piece by piece; the corrections are in `data/corrections.json`.
- Scans: Internet Archive, `dieagadadertanna01bach`, `dieagadadertanna02bach` (public domain). Image = printed page + 10 (vol. I), + 12 (vol. II).
  P. 1 of vol. I is missing there (its image shows the contents); it is taken from the unaltered reprint, `dieagadadertanna0000bach`, image 13.
- English: translated with AI models, each piece read a second time against the German and the scan.

## Files

| Path | Content |
|---|---|
| `BRIEF.md` | rules for a translator and a reviewer |
| `data/plan.json`, `data/layout.json` | the chapters; the 49 pages of the site with their sections (`scripts/plan.py`) |
| `data/pieces/` | work files of the translators (not in git) |
| `data/entries/<slug>/de.json`, `en.json` | the finished sections |
| `docs/scans/` | page images, 820 px wide (`py -3.13 scripts/images.py 1 12-22`: volume, pages) |

## Work on a new section

1. `py -3.13 scripts/images.py 1 12-22`; `py -3.13 scripts/pieces.py plan 4`, then `split 4:schools --auto` (number and slug: `data/layout.json`).
2. A translator, then a reviewer (`BRIEF.md`). `py -3.13 scripts/pieces.py merge schools`.
3. `py -3.13 scripts/build_site.py`; push (GitHub Actions publishes).

## State

Volume I (1903) is complete. Of volume II (1890) the preface and chapters I to XVIII, from Meir to the last disciples of Judah I, the Patriarch (pp. 1–546), are translated and reviewed. Next: chapter XIX, the Tannaim of various times, and the additions to volume I.

## Quality of the transcription

Twelve sample pages were compared with the scan on 30-Dec-2026 (vol. I, pp. 47, 130, 212, 340, 423, 480; vol. II, pp. 30, 155, 300, 440, 515, 560): about 4,460 words,
9 small differences: 1 wrong Hebrew letter, 4 in the vowel points of one note, 1 misprint and 1 abbreviation corrected silently, 2 punctuation marks. No line was missing. Note 1 of p. 275 of vol. I is
marked twice: to be looked at before the chapter on Akiva is cut.

Licence: texts and translation CC BY-SA 4.0, code MIT.

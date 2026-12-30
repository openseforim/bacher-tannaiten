"""The page images: in full size for the translators (bacher-img, beside the real folder of openseforim-scans; not in git), and for the site (docs/scans, 820 px).

  py -3.13 scripts/images.py 1 1-11 [--full]      volume, printed pages; --full: only the full size. A page that is there is kept."""
import io
import sys
import zipfile
from pathlib import Path

from PIL import Image
from oskit import scans

ROOT = Path(__file__).resolve().parents[1]
JUDAICA = (ROOT.parent / "openseforim-scans").resolve().parent
OFFSET = {1: 10, 2: 12}                      # number of the image file = printed page + OFFSET; p. 1 of vol. I is missing in the scan

vol = int(sys.argv[1])
pages = [p for p in scans.parse_pages(sys.argv[2]) if (vol, p) != (1, 1)]
name = f"dieagadadertanna0{vol}bach"
z = zipfile.ZipFile(JUDAICA / f"openseforim-scans/scans/bacher-agada-der-tannaiten/{name}_jp2.zip")
for p in pages:
    large, small = JUDAICA / f"bacher-img/v{vol}-p{p:03}.jpg", ROOT / f"docs/scans/v{vol}-p{p:03}.jpg"
    img = Image.open(io.BytesIO(z.read(f"{name}_jp2/{name}_{p + OFFSET[vol]:04}.jp2"))).convert("L")
    if not large.exists():
        img.save(large, "JPEG", quality=90)
    if "--full" not in sys.argv and not small.exists():
        scans.process(img, width=820)[0].save(small, "JPEG", quality=66, optimize=True, progressive=True)
print(f"vol. {vol}: {len(pages)} pages")

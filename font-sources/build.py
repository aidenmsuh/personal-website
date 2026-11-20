"""Builds the Korean fonts in site/fonts/ so they hold only the letters index.html uses.

Run it after changing any Korean text (or symbol) in index.html:
    python font-sources/build.py
It needs fonttools and brotli (visitors never do, so they can be removed again afterwards):
    python -m pip install --user fonttools brotli
It works offline and only reads and writes files in this project.

Each built file gets a short fingerprint of its contents in its name (kr-sans-400.1a2b3c4d.woff2),
and the script updates theme.css, index.html and boot.js to match. Browsers keep fonts for a year,
so a new name is what makes them fetch a rebuilt font.

Pretendard reserves its name, so the cut-down copies are renamed "KR Sans" (only the name changes).
Licenses: site/fonts/OFL.txt.
"""
import hashlib
import re
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

here = Path(__file__).resolve().parent
site = here.parent / "site"
fonts = site / "fonts"
html = (site / "index.html").read_text("utf-8")

# Latin letters are drawn by the Latin fonts, so only the other characters are kept.
chars = {c for c in html if ord(c) > 127}
hangul = {c for c in chars if 0x1100 <= ord(c) <= 0x11FF or 0x3130 <= ord(c) <= 0x318F or 0xAC00 <= ord(c) <= 0xD7AF}

builds = [  # source, output name, characters, new family name
    ("Pretendard-Regular.woff2", "kr-sans-400", chars, "KR Sans"),
    ("Pretendard-ExtraBold.woff2", "kr-sans-800", chars, "KR Sans"),
    ("galmuri11-bold.woff2", "galmuri11-bold", hangul, None),
]
renamed = {1, 3, 4, 6, 16, 17, 21, 22}  # family, style and ID names; copyright and license stay as they are

names = {}
for source, stem, keep, family in builds:
    font = TTFont(here / source, recalcTimestamp=False)
    options = subset.Options()
    options.flavor = "woff2"
    options.layout_features = ["*"]
    options.name_IDs = ["*"]
    options.name_languages = ["*"]
    sub = subset.Subsetter(options)
    sub.populate(unicodes=[ord(c) for c in keep])
    sub.subset(font)
    if family:
        for record in font["name"].names:
            if record.nameID in renamed:
                text = record.toUnicode()
                record.string = text.replace("Pretendard", family.replace(" ", "") if record.nameID == 6 else family)
    out = fonts / f"{stem}.tmp.woff2"
    font.flavor = "woff2"
    font.save(out)
    digest = hashlib.sha256(out.read_bytes()).hexdigest()[:8]
    name = f"{stem}.{digest}.woff2"
    for old in fonts.glob(f"{stem}.*.woff2"):
        if old.name not in (name, out.name):
            old.unlink()
    out.replace(fonts / name)
    names[stem] = name
    print(f"{name}: {len(keep)} characters, {(fonts / name).stat().st_size / 1024:.1f} KB")

for file in ("theme.css", "index.html", "boot.js"):
    path = site / file
    text = path.read_bytes().decode("utf-8")  # bytes, so line endings stay exactly as they are
    for stem, name in names.items():
        text = re.sub(rf"{re.escape(stem)}\.[0-9a-f]{{8}}\.woff2", name, text)
    path.write_bytes(text.encode("utf-8"))
print("Updated theme.css, index.html and boot.js.")

#!/bin/bash
# Renderuje poradnik.html do PDF (A5, Chromium przez Playwright) i podglądy JPG 1080x1350.
# Użycie: bash generuj.sh   (wymaga: globalny playwright w node, google-chrome, pdftoppm, python3-PIL)
set -euo pipefail
cd "$(dirname "$0")"
NODE_PATH=$(npm root -g) node render.js
pdftoppm -r 220 -png Poradnik-jak-kupic-mieszkanie-bez-stresu.pdf /tmp/poradnik-kup-$$
python3 - "$$" <<'PY'
import sys, glob
from PIL import Image
pliki = sorted(glob.glob(f"/tmp/poradnik-kup-{sys.argv[1]}-*.png"))
for i, f in enumerate(pliki, 1):
    s = Image.open(f).convert("RGB")
    s = s.crop((0, 0, s.width - 2, s.height - 2))  # ucina subpikselowy biały brzeg rastra (A5 = 594,96 pt)
    s = s.resize((round(s.width * 1350 / s.height), 1350), Image.LANCZOS)
    t = Image.new("RGB", (1080, 1350), "#140C0C")  # tło marki dookoła strony A5
    t.paste(s, ((1080 - s.width) // 2, 0))
    t.save(f"strona-{i:02d}.jpg", quality=88)
print(len(pliki), "stron")
PY
rm -f /tmp/poradnik-kup-$$-*.png

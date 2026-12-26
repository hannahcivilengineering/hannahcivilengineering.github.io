"""Blurred copies of the drawings of every project in projects.json that is not marked "clear" (its "open" sheets stay clear).

uv run --python 3.11 --with rapidocr-onnxruntime --with pillow --with numpy python -I tools/lock_images.py <folder with the clear drawings> [project id ...]
The clear drawing is shrunk, then blurred more and more until text recognition finds nothing in it,
so the notes and levels are not in the published file.
"""
import json, pathlib, re, sys
import numpy as np
from PIL import Image, ImageFilter
from rapidocr_onnxruntime import RapidOCR
ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC, ONLY, OUT = pathlib.Path(sys.argv[1]), sys.argv[2:], ROOT / "assets" / "work"
ocr = RapidOCR(text_score=0.3)

def words(im):
    out = []
    for zoom in (1, 2):
        big = im.resize((im.width * zoom, im.height * zoom), Image.LANCZOS)
        for rot in (0, 90):
            found, _ = ocr(np.array(big.rotate(rot, expand=True))[:, :, ::-1])
            out += [t for _, t, s in found or [] if float(s) >= 0.6 and sum(c.isalnum() for c in t) >= 3]
    return out

def soften(src, base, width, steps, dst):
    im = Image.open(src).convert("RGB"); w, h = im.size
    s = im.resize((base, round(base * h / w)), Image.LANCZOS)
    for r in steps:
        b = (s.filter(ImageFilter.GaussianBlur(r)) if r else s).resize((width, round(width * h / w)), Image.BICUBIC)
        left = words(b)
        if not left: break
    b.save(dst, quality=80, optimize=True)
    print(dst.stem, r, "left:", left, flush=True)

for p in json.load(open(ROOT / "tools" / "projects.json", encoding="utf-8")):
    if p.get("clear") or (ONLY and p["id"] not in ONLY): continue
    heavy = p.get("big_text")  # few, large labels: people still read them where text recognition gives up
    # "hide_notes": sheets whose notes were still readable by eye at the normal strength
    for f, lab in p.get("sheets") or [[p["id"], ""]]:
        if f not in p.get("open", []):
            soften(SRC / f"{f}.jpg", 560, 1200, [r for r in (2.1, 2.6, 3.2, 4, 5, 6.5, 8) if r >= (6.5 if f in p.get("hide_notes", []) else 4 if heavy or (lab and not re.search(r"\bplan\b", lab, re.I)) else 2.1)], OUT / f"{f}_lock.jpg")
    soften(SRC / f"{p['id']}_th.jpg", 432, 432, (3, 3.6) if heavy else (0, 0.8, 1.2, 1.6, 2, 2.6), OUT / f"{p['id']}_th.jpg")

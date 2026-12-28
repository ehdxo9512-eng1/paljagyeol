#!/usr/bin/env python3
"""Verify the 20-page English Saju sample PDF: pages, size, data, glyphs, policy."""
import re
import sys
from pathlib import Path
import fitz

ROOT = Path(__file__).resolve().parent.parent
PDF = ROOT / "sample_2027_bazi_en.pdf"
OUT = ROOT / "verify_report.txt"

EXPECT_PAGES = 20
EXPECT_SIZE = (612.0, 792.0)

MUST = [
    "The four pillars of your birth", "乙", "亥", "癸", "未", "丁",
    "You are The Lantern", "Ding", "The Lantern",
    "A year of standing on your own feet", "Companion",
    "March 2027", "October 2027",
    "A day when help reaches you", "A day when hard things come loose", "A day when what you make shines",
    "The ten Day Masters", "The Tall Tree", "The Vine and Flower", "The Midday Sun", "The Mountain",
    "The Garden Soil", "The Raw Iron", "The Polished Gem", "The River and Sea", "The Dew and Spring Rain",
    "Your ten-year luck cycles", "Rabbit joins Goat", "next chapter opens in 2028",
]
BANNED = [
    "guaranteed", "we guarantee", "will come true", "comes true", "guaranteed wealth", "sure to ",
    "100%", "destined to", "you will marry", "will be rich", "soulmate will",
]


def main():
    doc = fitz.open(str(PDF))
    lines = []
    ok = True
    n = doc.page_count
    lines.append(f"pages: {n} (expected {EXPECT_PAGES}) -> {'PASS' if n == EXPECT_PAGES else 'FAIL'}")
    ok &= n == EXPECT_PAGES

    sizes_ok = True
    for i, p in enumerate(doc):
        w, h = p.rect.width, p.rect.height
        if abs(w - EXPECT_SIZE[0]) > 0.5 or abs(h - EXPECT_SIZE[1]) > 0.5:
            sizes_ok = False
            lines.append(f"  page {i+1} size {w:.2f}x{h:.2f} -> FAIL")
    lines.append(f"page size 612x792 pt (US Letter) all 20 pages -> {'PASS' if sizes_ok else 'FAIL'}")
    ok &= sizes_ok

    full = "\n".join(p.get_text() for p in doc)
    flat = re.sub(r"\s+", " ", full).lower()

    # Korean characters must be 0 (English-only deliverable)
    hangul = re.findall(r"[\uac00-\ud7a3]+", full)
    lines.append(f"Korean (Hangul) characters: {len(hangul)} -> {'PASS' if not hangul else 'FAIL ' + str(hangul[:10])}")
    ok &= not hangul

    # Hanja/CJK glyphs may only be drawn with the CJK font (otherwise tofu)
    bad_spans = []
    for i, p in enumerate(doc):
        for b in p.get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                for sp in l["spans"]:
                    if re.search(r"[\u4e00-\u9fff\uac00-\ud7a3]", sp["text"]) and "CJK" not in sp["font"]:
                        bad_spans.append((i + 1, sp["font"], sp["text"][:40]))
    lines.append(f"CJK glyphs drawn with non-CJK fonts (tofu risk): {len(bad_spans)} -> {'PASS' if not bad_spans else 'FAIL ' + str(bad_spans[:5])}")
    ok &= not bad_spans

    missing = [m for m in MUST if m.lower() not in flat]
    lines.append(f"required facts/strings present: {len(MUST) - len(missing)}/{len(MUST)} -> {'PASS' if not missing else 'FAIL missing ' + str(missing)}")
    ok &= not missing

    low = flat
    hit = [b for b in BANNED if b.lower() in low]
    has_neg = "does not guarantee outcomes" in low or "does not promise outcomes" in low
    lines.append(f"promise/guarantee phrases: {len(hit)} -> {'PASS' if not hit else 'FAIL ' + str(hit)} ; 'does not guarantee/promise' present: {has_neg}")
    ok &= not hit and has_neg

    # bottom fill (fresh check using content boxes; cover/back excluded by design)
    gaps = []
    for i in range(1, 19):
        pg = doc[i]
        ys = [d["rect"].y1 for d in pg.get_drawings()
              if 30 < d["rect"].width < 600 and 8 < d["rect"].height < 400 and d["rect"].y1 < 745]
        gaps.append((i + 1, round(792 - max(ys), 1) if ys else 0))
    worst = max(gaps, key=lambda x: x[1])
    fill_ok = worst[1] / 792 <= 0.15
    lines.append(f"bottom empty gap (interior pages): worst p{worst[0]} {worst[1]}pt = {worst[1]/792*100:.1f}% (limit 15%) -> {'PASS' if fill_ok else 'FAIL'}")
    ok &= fill_ok

    # empty pages check
    short = [(i + 1, len(doc[i].get_text().strip())) for i in range(n) if len(doc[i].get_text().strip()) < 120]
    lines.append(f"pages with <120 chars: {short if short else 'none'} -> {'PASS' if not short else 'FAIL'}")
    ok &= not short

    # font list
    fonts = set()
    for p in doc:
        for f in p.get_fonts():
            fonts.add(f[3])
    lines.append(f"fonts embedded: {len(fonts)} -> {sorted(fonts)[:6]} ...")

    # image DPI
    imgs = []
    for i, p in enumerate(doc):
        for im in p.get_images(full=True):
            xref = im[0]
            rects = p.get_image_rects(xref)
            for r in rects:
                wpt = r.width
                dpi = im[2] / (wpt / 72.0)
                imgs.append((i + 1, round(dpi, 1)))
    if imgs:
        lines.append(f"images placed: {len(imgs)}, lowest effective DPI: {min(x[1] for x in imgs)} -> {'PASS' if min(x[1] for x in imgs) > 200 else 'FAIL'}")
        ok &= min(x[1] for x in imgs) > 200

    lines.append("")
    lines.append("OVERALL: " + ("ALL PASS" if ok else "FAIL"))
    text = "\n".join(lines)
    OUT.write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

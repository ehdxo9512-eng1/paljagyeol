#!/usr/bin/env python3
"""Build the 4 Etsy listing images (2400 x 1800 PNG) from REAL rendered PDF pages."""
from pathlib import Path
import math

import fitz
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "assets" / "fonts"
PDF = ROOT / "sample_2027_bazi_en.pdf"
W, H = 2400, 1800

NAVY = (16, 29, 44)
NAVY_SOFT = (27, 44, 69)
GOLD = (198, 161, 78)
GOLD_LIGHT = (227, 201, 131)
GOLD_LINE = (214, 197, 155)
GOLD_DARK = (154, 122, 50)
CREAM = (251, 247, 237)
CREAM_DEEP = (243, 235, 216)
CREAM_WARM = (240, 228, 201)
RUST = (176, 67, 43)
INK = (30, 42, 58)
MUTED = (95, 104, 119)


def F(name, size):
    return ImageFont.truetype(str(FONTS / name), size)


def tracked_width(draw, text, font, tracking=0):
    return sum(draw.textlength(ch, font=font) for ch in text) + tracking * max(0, len(text) - 1)


def draw_tracked(draw, x, y, text, font, fill, tracking=0, align="left"):
    w = tracked_width(draw, text, font, tracking)
    if align == "center":
        x -= w / 2
    elif align == "right":
        x -= w
    for ch in text:
        draw.text((x, y), ch, font=font, fill=fill, anchor="ls")
        x += draw.textlength(ch, font=font) + tracking
    return w


def wrapped(draw, text, font, maxw):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if not cur or draw.textlength(trial, font=font) <= maxw:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(draw, x, y, text, font, fill, maxw, leading, align="left"):
    lines = wrapped(draw, text, font, maxw)
    for ln in lines:
        if align == "center":
            draw.text((x + maxw / 2, y), ln, font=font, fill=fill, anchor="ms")
        else:
            draw.text((x, y), ln, font=font, fill=fill, anchor="ls")
        y += leading
    return y


def cream_bg():
    base = Image.new("RGB", (W, H), CREAM)
    top = (253, 250, 243)
    bot = (240, 231, 212)
    px = base.load()
    for y in range(H):
        t = y / (H - 1)
        col = tuple(int(top[i] * (1 - t) + bot[i] * t) for i in range(3))
        for x in range(0, W, 4):
            px[x, y] = col
            if x + 1 < W: px[x + 1, y] = col
            if x + 2 < W: px[x + 2, y] = col
            if x + 3 < W: px[x + 3, y] = col
    base = base.filter(ImageFilter.GaussianBlur(2))
    rgba = base.convert("RGBA")
    d = ImageDraw.Draw(rgba)
    d.rectangle([36, 36, W - 36, H - 36], outline=(198, 161, 78, 160), width=2)
    d.rectangle([46, 46, W - 46, H - 46], outline=(214, 197, 155, 120), width=1)
    for cx, cy in [(46, 46), (W - 46, 46), (46, H - 46), (W - 46, H - 46)]:
        r = 7
        d.polygon([(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)], fill=(198, 161, 78, 220))
    return rgba


def navy_bg():
    base = Image.new("RGB", (W, H), NAVY)
    # soft radial glow
    glow = Image.new("L", (W, H), 0)
    gx, gy = W // 2, int(H * 0.42)
    dg = ImageDraw.Draw(glow)
    for i in range(30, 0, -1):
        r = int(i * 34)
        dg.ellipse([gx - r * 1.6, gy - r, gx + r * 1.6, gy + r], fill=int(2.4 * (30 - i)))
    glow = glow.filter(ImageFilter.GaussianBlur(140))
    glow_rgb = Image.new("RGB", (W, H), NAVY_SOFT)
    base = Image.composite(glow_rgb, base, glow)
    rgba = base.convert("RGBA")
    d = ImageDraw.Draw(rgba)
    d.rectangle([36, 36, W - 36, H - 36], outline=(198, 161, 78, 200), width=3)
    d.rectangle([50, 50, W - 50, H - 50], outline=(227, 201, 131, 110), width=1)
    for cx, cy in [(50, 50), (W - 50, 50), (50, H - 50), (W - 50, H - 50)]:
        r = 8
        d.polygon([(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)], fill=(198, 161, 78, 255))
    return rgba


def add_shadow(base, x, y, w, h, blur=36, dy=26, opacity=110, radius=14):
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle([x, y + dy, x + w, y + h + dy], radius=radius, fill=(12, 22, 38, opacity))
    layer = layer.filter(ImageFilter.GaussianBlur(blur))
    return Image.alpha_composite(base, layer)


def page_rgba(img, radius=10, border=True):
    w, h = img.size
    img = img.convert("RGBA")
    if border:
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([0, 0, w - 1, h - 1], radius=radius, outline=(20, 30, 45, 50), width=2)
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=radius, fill=255)
    img.putalpha(mask)
    return img


_cache = {}


def render(idx, dpi=200):
    key = (idx, dpi)
    if key not in _cache:
        doc = fitz.open(str(PDF))
        pix = doc[idx].get_pixmap(dpi=dpi)
        im = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        doc.close()
        _cache[key] = im
    return _cache[key]


def fit_page(img, height=None, width=None):
    w, h = img.size
    scale = height / h if height is not None else width / w
    return img.resize((int(w * scale), int(h * scale)), Image.LANCZOS)


def rotated(img, angle):
    return img.rotate(angle, resample=Image.BICUBIC, expand=True)


def paste_page(base, img_rgba, x, y, shadow=True, shadow_blur=36, shadow_dy=26, shadow_op=110):
    if shadow:
        base = add_shadow(base, x, y, img_rgba.width, img_rgba.height, blur=shadow_blur, dy=shadow_dy, opacity=shadow_op)
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    layer.paste(img_rgba, (x, y), img_rgba)
    return Image.alpha_composite(base, layer)


# ---------------------------------------------------------------- 1. COVER
def make_cover_mockup():
    base = navy_bg()
    d = ImageDraw.Draw(base)
    # brand + title block on the left
    draw_tracked(d, 110, 220, "PALJAGYEOL  ·  KOREAN SAJU STUDIO", F("Cinzel-SemiBold.ttf", 30), GOLD, 7)
    d.line([110, 250, 760, 250], fill=(198, 161, 78, 200), width=2)
    d.text((110, 400), "2027", font=F("Cinzel-Bold.ttf", 150), fill=GOLD_LIGHT, anchor="ls")
    draw_tracked(d, 110, 470, "YEAR OF THE FIRE GOAT", F("Cinzel-Regular.ttf", 40), GOLD, 10)
    d.text((110, 590), "Korean Saju", font=F("PlayfairDisplay-SemiBold.ttf", 118), fill=CREAM, anchor="ls")
    d.text((110, 720), "Reading", font=F("PlayfairDisplay-SemiBold.ttf", 118), fill=CREAM, anchor="ls")
    d.text((110, 810), "20-page personalised PDF  ·  US Letter", font=F("CormorantGaramond-MediumItalic.ttf", 46), fill=GOLD_LIGHT, anchor="ls")

    items = ["Four Pillars chart & five elements", "Your Day Master, in plain English", "2027 month-by-month forecast",
             "Ten-year luck cycles & good days"]
    yy = 920
    for it in items:
        d.ellipse([112, yy - 12, 130, yy + 6], fill=GOLD)
        d.text((150, yy), it, font=F("Jost-Regular.ttf", 38), fill=CREAM, anchor="ls")
        yy += 62

    # price / delivery pill
    pill_txt = "DELIVERED WITHIN 24 HOURS"
    pf = F("Cinzel-SemiBold.ttf", 28)
    tw = tracked_width(d, pill_txt, pf, 4)
    d.rounded_rectangle([110, 1200, 110 + tw + 70, 1268], radius=34, fill=GOLD)
    draw_tracked(d, 145, 1250, pill_txt, pf, NAVY, 4)

    draw_tracked(d, 110, 1690, "SAMPLE EDITION  ·  PREPARED FOR ALEX  ·  FOR REFLECTION & ENTERTAINMENT", F("Cinzel-Regular.ttf", 22), (227, 201, 131), 3)

    # pages: back pages peeking, cover in front (slightly tilted)
    p_back = fit_page(page_rgba(render(10, 150)), height=1150)   # p11 rhythm
    p_back2 = fit_page(page_rgba(render(2, 150)), height=1150)   # p3 four pillars
    cover = fit_page(page_rgba(render(0, 220)), height=1340)

    rb = rotated(p_back2, -7)
    base = paste_page(base, rb, 1480, 380, shadow=True, shadow_blur=40, shadow_op=120)
    rb2 = rotated(p_back, 7)
    base = paste_page(base, rb2, 1830, 350, shadow=True, shadow_blur=40, shadow_op=120)
    cv = rotated(cover, -3)
    base = paste_page(base, cv, 1250, 235, shadow=True, shadow_blur=48, shadow_dy=30, shadow_op=150)

    base.convert("RGB").save(ROOT / "cover_mockup.png", optimize=True)
    print("cover_mockup.png", base.size)


# ---------------------------------------------------------------- 2/3. SPREADS
def make_spread(out_name, left_idx, right_idx, kicker, title, left_cap, right_cap, note):
    base = cream_bg()
    d = ImageDraw.Draw(base)
    draw_tracked(d, 96, 108, kicker, F("Cinzel-SemiBold.ttf", 26), GOLD_DARK, 6)
    d.text((96, 186), title, font=F("PlayfairDisplay-SemiBold.ttf", 66), fill=NAVY, anchor="ls")
    d.line([96, 222, W - 96, 222], fill=(198, 161, 78, 160), width=2)

    ph = 1280
    lp = fit_page(page_rgba(render(left_idx, 220)), height=ph)
    rp = fit_page(page_rgba(render(right_idx, 220)), height=ph)
    gap = 26
    total = lp.width + gap + rp.width
    x0 = (W - total) // 2
    y0 = 300
    # shadow under both
    base = add_shadow(base, x0, y0, lp.width, ph, blur=40, dy=26, opacity=120)
    base = add_shadow(base, x0 + lp.width + gap, y0, rp.width, ph, blur=40, dy=26, opacity=120)
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    layer.paste(lp, (x0, y0), lp)
    layer.paste(rp, (x0 + lp.width + gap, y0), rp)
    base = Image.alpha_composite(base, layer)
    d = ImageDraw.Draw(base)

    d.text((x0, y0 + ph + 70), left_cap, font=F("CormorantGaramond-MediumItalic.ttf", 42), fill=GOLD_DARK, anchor="ls")
    d.text((x0 + lp.width + gap + rp.width, y0 + ph + 70), right_cap, font=F("CormorantGaramond-MediumItalic.ttf", 42), fill=GOLD_DARK, anchor="rs")

    # bottom note pill
    nf = F("Jost-Medium.ttf", 30)
    nw = d.textlength(note, font=nf)
    d.rounded_rectangle([(W - nw) / 2 - 40, 1690, (W + nw) / 2 + 40, 1754], radius=32, fill=NAVY)
    d.text((W / 2, 1732), note, font=nf, fill=GOLD_LIGHT, anchor="ms")

    base.convert("RGB").save(ROOT / out_name, optimize=True)
    print(out_name, base.size)


# ---------------------------------------------------------------- 4. HOW IT WORKS
def make_how_it_works():
    base = cream_bg()
    d = ImageDraw.Draw(base)
    draw_tracked(d, 96, 108, "HOW IT WORKS", F("Cinzel-SemiBold.ttf", 26), GOLD_DARK, 6)
    d.text((96, 190), "From birth date to your 20-page PDF — within 24 hours", font=F("PlayfairDisplay-SemiBold.ttf", 62), fill=NAVY, anchor="ls")
    d.line([96, 226, W - 96, 226], fill=(198, 161, 78, 160), width=2)

    steps = [
        ("01", "ORDER", "Choose your edition and enter birth date, time, city and gender in the personalisation box.", 0),
        ("02", "WE COMPUTE", "Your Four Pillars are cast from the Korea Astronomy and Space Science Institute's 24 solar-term times.", 2),
        ("03", "WE WRITE", "Your reading is drafted from your chart with AI assistance and reviewed and typeset by a person.", 11),
        ("04", "YOU RECEIVE", "A print-ready US Letter PDF lands in your Etsy messages and Downloads within 24 hours.", 18),
    ]
    colw = (W - 192 - 3 * 36) / 4
    ph = 760
    ytop = 310
    for i, (num, head, body, page) in enumerate(steps):
        x = int(96 + i * (colw + 36))
        pth = fit_page(page_rgba(render(page, 150)), height=ph)
        px = int(x + (colw - pth.width) / 2)
        base = add_shadow(base, px, ytop, pth.width, ph, blur=28, dy=18, opacity=110)
        layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
        layer.paste(pth, (px, ytop), pth)
        base = Image.alpha_composite(base, layer)
        d = ImageDraw.Draw(base)
        # number badge
        cx, cy = x + 44, ytop + ph + 70
        d.ellipse([cx - 34, cy - 34, cx + 34, cy + 34], fill=NAVY)
        d.text((cx, cy + 2), num, font=F("PlayfairDisplay-SemiBold.ttf", 30), fill=GOLD_LIGHT, anchor="mm")
        draw_tracked(d, x + 96, cy + 10, head, F("Cinzel-SemiBold.ttf", 34), GOLD_DARK, 5)
        draw_wrapped(d, x, cy + 70, body, F("Jost-Regular.ttf", 30), INK, colw - 6, 44)
        if i < 3:
            ax = x + colw + 12
            ay = ytop + ph // 2
            d.line([ax, ay, ax + 12, ay], fill=GOLD_DARK, width=3)
            d.polygon([(ax + 16, ay), (ax + 6, ay - 8), (ax + 6, ay + 8)], fill=GOLD_DARK)

    # three promise chips
    chips = ["20 pages  ·  US Letter, print-ready", "Plain English  ·  no jargon left unexplained", "24-hour delivery  ·  via Etsy messages"]
    cf = F("Jost-Medium.ttf", 30)
    cw_ = (W - 192 - 2 * 30) / 3
    for i, ctext in enumerate(chips):
        cx0 = 96 + i * (cw_ + 30)
        d.rounded_rectangle([cx0, 1380, cx0 + cw_, 1480], radius=14, outline=(198, 161, 78), width=3, fill=(244, 236, 218))
        d.text((cx0 + cw_ / 2, 1436), ctext, font=cf, fill=NAVY, anchor="mm")

    # footer bar
    d.rounded_rectangle([96, 1652, W - 96, 1738], radius=43, fill=NAVY)
    foot = "PERSONALISED TO YOUR CHART   ·   ENGLISH   ·   US LETTER PRINT-READY PDF   ·   24-HOUR DELIVERY"
    draw_tracked(d, W / 2, 1708, foot, F("Cinzel-SemiBold.ttf", 26), GOLD_LIGHT, 4, align="center")

    base.convert("RGB").save(ROOT / "how_it_works.png", optimize=True)
    print("how_it_works.png", base.size)


def main():
    make_cover_mockup()
    make_spread("inside_spread_1.png", 2, 3,
                "INSIDE THE READING  ·  01",
                "Your chart, in plain English — Four Pillars & Five Elements",
                "p. 3  ·  The four pillars of your birth", "p. 4  ·  What your chart is made of",
                "REAL PDF PAGES  ·  20-PAGE SAMPLE  ·  US LETTER")
    make_spread("inside_spread_2.png", 10, 11,
                "INSIDE THE READING  ·  02",
                "Your 2027 forecast — the year's rhythm and your brightest month",
                "p. 11  ·  The rhythm of twelve months", "p. 12  ·  March — your brightest month",
                "KASI 24 SOLAR TERMS  ·  12-MONTH STRENGTH  ·  GOOD DAYS")
    make_how_it_works()


if __name__ == "__main__":
    main()

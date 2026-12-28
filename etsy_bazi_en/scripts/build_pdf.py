#!/usr/bin/env python3
"""Build the 20-page premium English Saju sample PDF (US Letter, navy/gold/cream).

Sample person: Alex — born 15 July 1995, 2:30 PM, Seoul, South Korea.
All chart data comes from data/alex_2027_raw.json, which was computed with the
Paljagyeol KASI solar-term manse-ryeok engine (MJ_chart + the 2027 monthly model).

Output: ../sample_2027_bazi_en.pdf
"""
from pathlib import Path
import json
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "assets" / "fonts"
ART = ROOT / "assets" / "art"
OUT = ROOT / "sample_2027_bazi_en.pdf"
DATA = ROOT / "data"
CJK_PATH = "/usr/share/fonts/pickle-hwp/NotoSerifCJKkr-Regular.ttf"

NAVY = HexColor("#101D2C")
NAVY_SOFT = HexColor("#1B2C45")
NAVY_MID = HexColor("#243A57")
GOLD = HexColor("#C6A14E")
GOLD_LIGHT = HexColor("#E3C983")
GOLD_DARK = HexColor("#9A7A32")
GOLD_LINE = HexColor("#D6C59B")
CREAM = HexColor("#FBF7ED")
CREAM_DEEP = HexColor("#F4ECDA")
CREAM_WARM = HexColor("#F0E4C9")
RUST = HexColor("#B0432B")
INK = HexColor("#1E2A3A")
MUTED = HexColor("#5F6877")
WHITE = HexColor("#FFFFFF")

FONT_FILES = {
    "Cinzel": "Cinzel-Regular.ttf",
    "CinzelSB": "Cinzel-SemiBold.ttf",
    "CinzelB": "Cinzel-Bold.ttf",
    "PlayfairM": "PlayfairDisplay-Medium.ttf",
    "PlayfairSB": "PlayfairDisplay-SemiBold.ttf",
    "PlayfairB": "PlayfairDisplay-Bold.ttf",
    "PlayfairEB": "PlayfairDisplay-ExtraBold.ttf",
    "PlayfairMI": "PlayfairDisplay-MediumItalic.ttf",
    "CormM": "CormorantGaramond-Medium.ttf",
    "CormSB": "CormorantGaramond-SemiBold.ttf",
    "CormB": "CormorantGaramond-Bold.ttf",
    "CormMI": "CormorantGaramond-MediumItalic.ttf",
    "JostL": "Jost-Light.ttf",
    "Jost": "Jost-Regular.ttf",
    "JostM": "Jost-Medium.ttf",
    "JostSB": "Jost-SemiBold.ttf",
    "JostI": "Jost-Italic.ttf",
}
for name, fn in FONT_FILES.items():
    pdfmetrics.registerFont(TTFont(name, str(FONTS / fn)))
pdfmetrics.registerFont(TTFont("CJK", CJK_PATH))

W, H = 612.0, 792.0
TOTAL = 20
MX = 54.0
X0 = MX
X1 = W - MX
CW = X1 - X0
TOP = 716.0
BOT = 60.0
FOOT_Y = 32.0

# ------------------------------------------------------------------ data
RAW = json.loads((DATA / "alex_2027_raw.json").read_text(encoding="utf-8"))
NY = json.loads((DATA / "ny_tables_en.json").read_text(encoding="utf-8"))
NY90 = json.loads((DATA / "ny1990_en.json").read_text(encoding="utf-8"))

SS_EN = {
    "비견": "Companion", "겁재": "Rival", "식신": "Output", "상관": "Expression",
    "편재": "Venture", "정재": "Savings", "편관": "Pressure", "정관": "Status",
    "편인": "Insight", "정인": "Support",
}
EL_EN = {"木": "Wood", "火": "Fire", "土": "Earth", "金": "Metal", "水": "Water"}

# ------------------------------------------------------------------ text helpers
def sw(text, font, size, tracking=0.0):
    return pdfmetrics.stringWidth(text, font, size) + tracking * max(0, len(text) - 1)


def tracked(c, x, y, text, font, size, color, tracking=0.0, align="left"):
    w = sw(text, font, size, tracking)
    if align == "center":
        x -= w / 2
    elif align == "right":
        x -= w
    t = c.beginText(x, y)
    t.setFont(font, size)
    t.setFillColor(color)
    t.setCharSpace(tracking)
    t.textOut(text)
    c.drawText(t)
    # Tc is part of the persistent PDF text state — reset it for later drawString calls
    r = c.beginText(0, -1000)
    r.setFont("Jost", 4)
    r.setCharSpace(0)
    c.drawText(r)
    return w


def wrap(text, font, size, maxw):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if not cur or pdfmetrics.stringWidth(trial, font, size) <= maxw:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def para(c, x, ytop, text, font, size, color, maxw, leading=None, align="left"):
    """Draw wrapped text from ytop downward. Returns y of the bottom line baseline."""
    if leading is None:
        leading = size * 1.42
    lines = wrap(text, font, size, maxw)
    c.setFont(font, size)
    c.setFillColor(color)
    y = ytop - size
    for ln in lines:
        if align == "center":
            c.drawCentredString(x + maxw / 2, y, ln)
        else:
            c.drawString(x, y, ln)
        y -= leading
    return y + leading  # baseline of last line


def para_h(text, font, size, maxw, leading=None):
    if leading is None:
        leading = size * 1.42
    return len(wrap(text, font, size, maxw)) * leading


def diamond(c, cx, cy, r, color, stroke=False, lw=0.5):
    p = c.beginPath()
    p.moveTo(cx, cy + r); p.lineTo(cx + r, cy); p.lineTo(cx, cy - r); p.lineTo(cx - r, cy); p.close()
    if stroke:
        c.setStrokeColor(color); c.setLineWidth(lw); c.drawPath(p, stroke=1, fill=0)
    else:
        c.setFillColor(color); c.drawPath(p, stroke=0, fill=1)


def star4(c, cx, cy, r, color):
    p = c.beginPath()
    k = r * 0.24
    p.moveTo(cx, cy + r); p.lineTo(cx + k, cy + k); p.lineTo(cx + r, cy); p.lineTo(cx + k, cy - k)
    p.lineTo(cx, cy - r); p.lineTo(cx - k, cy - k); p.lineTo(cx - r, cy); p.lineTo(cx - k, cy + k)
    p.close()
    c.setFillColor(color); c.drawPath(p, stroke=0, fill=1)


def hline(c, x1, x2, y, color=GOLD_LINE, lw=0.5):
    c.setStrokeColor(color); c.setLineWidth(lw); c.line(x1, y, x2, y)


def card(c, x, y, w, h, fill=None, stroke=GOLD_LINE, lw=0.7, r=6):
    if fill is not None:
        c.setFillColor(fill)
        c.roundRect(x, y, w, h, r, stroke=0, fill=1)
    if stroke is not None:
        c.setStrokeColor(stroke); c.setLineWidth(lw)
        c.roundRect(x, y, w, h, r, stroke=1, fill=0)


def pill(c, x, y, text, fill=NAVY, txt=GOLD_LIGHT, font="CinzelSB", size=6.0, tracking=1.4, padx=8, h=15):
    w = sw(text, font, size, tracking) + padx * 2
    c.setFillColor(fill)
    c.roundRect(x, y, w, h, h / 2, stroke=0, fill=1)
    tracked(c, x + padx, y + h * 0.36, text, font, size, txt, tracking)
    return w


def dot_meter(c, x, y, value, total=5, r=3.1, gap=8.4, on=GOLD, off=CREAM_WARM):
    for i in range(total):
        c.setFillColor(on if i < value else off)
        c.circle(x + i * gap, y, r, stroke=0, fill=1)


# ------------------------------------------------------------------ page chrome
class Book:
    def __init__(self, path):
        self.c = canvas.Canvas(str(path), pagesize=(W, H), initialFontName="Jost", initialFontSize=9)
        self.c.setTitle("Korean Saju Reading - 2027 Year of the Fire Goat (Sample, Alex)")
        self.c.setAuthor("Paljagyeol")
        self.c.setSubject("Personalised Korean Four Pillars (Saju) reading - 20-page sample")
        self.c.setCreator("Paljagyeol printable studio")
        self.c.setKeywords("saJu, four pillars, bazi, 2027 fire goat, korean astrology, birth chart")
        self.n = 0

    # background
    def bg_cream(self):
        c = self.c
        c.setFillColor(CREAM); c.rect(0, 0, W, H, fill=1, stroke=0)
        # hairline double frame
        c.setStrokeColor(GOLD); c.setLineWidth(0.7)
        c.rect(20, 20, W - 40, H - 40, stroke=1, fill=0)
        c.setStrokeColor(GOLD_LINE); c.setLineWidth(0.35)
        c.rect(25, 25, W - 50, H - 50, stroke=1, fill=0)
        for cx, cy in [(25, 25), (W - 25, 25), (25, H - 25), (W - 25, H - 25)]:
            diamond(c, cx, cy, 2.2, GOLD)

    def bg_navy(self):
        c = self.c
        c.setFillColor(NAVY); c.rect(0, 0, W, H, fill=1, stroke=0)
        c.setStrokeColor(GOLD); c.setLineWidth(0.9)
        c.rect(20, 20, W - 40, H - 40, stroke=1, fill=0)
        c.setStrokeColor(GOLD_LIGHT); c.setLineWidth(0.35)
        c.rect(26, 26, W - 52, H - 52, stroke=1, fill=0)
        for cx, cy in [(26, 26), (W - 26, 26), (26, H - 26), (W - 26, H - 26)]:
            diamond(c, cx, cy, 2.6, GOLD)

    def begin(self, section):
        self.n += 1
        self.bg_cream()
        c = self.c
        tracked(c, X0, 748, "2027  ·  YEAR OF THE FIRE GOAT", "CinzelSB", 6.4, GOLD_DARK, 1.9)
        tracked(c, X1, 748, section, "CinzelSB", 6.4, MUTED, 1.7, align="right")
        hline(c, X0, X1, 741, GOLD_LINE, 0.5)
        tracked(c, X0, FOOT_Y, "ALEX  ·  KOREAN SAJU READING  ·  FOUR PILLARS OF DESTINY", "Cinzel", 5.2, MUTED, 1.1)
        tracked(c, X1, FOOT_Y, f"{self.n:02d}  /  {TOTAL:02d}", "CinzelSB", 5.8, MUTED, 1.3, align="right")

    def end(self):
        self.c.showPage()


def title_block(c, eyebrow, title, lead=None, ytop=716, lead_size=11.8, title_size=30, title_font="PlayfairSB"):
    tracked(c, X0, ytop, eyebrow, "CinzelSB", 7.2, GOLD_DARK, 1.9)
    y = ytop - 16
    c.setFillColor(NAVY); c.setFont(title_font, title_size)
    c.drawString(X0, y - title_size * 0.78, title)
    y = y - title_size * 0.78 - 16
    if lead:
        y = para(c, X0, y, lead, "CormMI", lead_size, MUTED, CW, lead_size * 1.36)
        y -= 6
    return y


# ================================================================== PAGES
def p01_cover(b: Book):
    c = b.c
    b.n += 1
    b.bg_navy()
    # eyebrow
    tracked(c, W / 2, H - 64, "YEAR OF THE FIRE GOAT", "Cinzel", 10.5, GOLD, 4.6, align="center")
    tracked(c, W / 2, H - 110, "2027", "CinzelB", 61, GOLD_LIGHT, 6.0, align="center")
    yl = H - 128
    c.setStrokeColor(GOLD); c.setLineWidth(0.5)
    c.line(W / 2 - 130, yl, W / 2 - 12, yl); c.line(W / 2 + 12, yl, W / 2 + 130, yl)
    diamond(c, W / 2, yl, 3.0, GOLD)

    # goat medallion - circular clip
    r = 76
    cx, cy = W / 2, H - 128 - 34 - r
    c.saveState()
    p = c.beginPath(); p.circle(cx, cy, r); c.clipPath(p, stroke=0, fill=0)
    c.drawImage(ImageReader(str(ART / "medallion_08_goat_hi.jpg")), cx - r, cy - r, 2 * r, 2 * r)
    c.restoreState()
    c.setStrokeColor(GOLD); c.setLineWidth(1.0); c.circle(cx, cy, r + 3, stroke=1, fill=0)
    c.setStrokeColor(GOLD_LIGHT); c.setLineWidth(0.35); c.circle(cx, cy, r + 7, stroke=1, fill=0)
    for sx, sy, sr in [(cx - 104, cy + 68, 3.0), (cx + 110, cy + 42, 2.4), (cx - 96, cy - 58, 2.2), (cx + 98, cy - 64, 2.8)]:
        star4(c, sx, sy, sr, GOLD_LIGHT)

    # titles
    ty = cy - r - 54
    c.setFillColor(GOLD_LIGHT); c.setFont("CormMI", 18)
    c.drawCentredString(W / 2, ty, "Alex’s")
    c.setFillColor(CREAM); c.setFont("PlayfairSB", 35)
    c.drawCentredString(W / 2, ty - 42, "Korean Saju Reading")
    c.setFillColor(GOLD); c.setFont("Cinzel", 8.6)
    tracked(c, W / 2, ty - 64, "FOUR PILLARS OF DESTINY  ·  THE LANTERN  ·  DING DAY MASTER", "Cinzel", 7.6, GOLD, 2.3, align="center")
    hline(c, W / 2 - 120, W / 2 + 120, ty - 76, GOLD, 0.5)
    c.setFillColor(CREAM); c.setFont("CormMI", 13.5)
    c.drawCentredString(W / 2, ty - 98, "Born July 15, 1995  ·  2:30 PM  ·  Seoul, South Korea")

    # seal — bottom-right corner inside the frame
    sx0, sy0, ss = W - 28 - 34, 66.0, 30.0
    c.setFillColor(RUST); c.roundRect(sx0, sy0, ss, ss, 3.5, stroke=0, fill=1)
    c.setStrokeColor(GOLD_LIGHT); c.setLineWidth(0.5); c.roundRect(sx0 + 2.4, sy0 + 2.4, ss - 4.8, ss - 4.8, 2.2, stroke=1, fill=0)
    c.setFillColor(CREAM); c.setFont("CJK", 11)
    c.drawCentredString(sx0 + ss / 2, sy0 + ss - 14.5, "丁")
    c.drawCentredString(sx0 + ss / 2, sy0 + 4.0, "未")

    # footer lines
    tracked(c, W / 2, 74, "20 PAGES  ·  2027 FORECAST  ·  DAY MASTER GUIDE  ·  10-YEAR LUCK CYCLES  ·  US LETTER", "Cinzel", 6.8, GOLD, 2.0, align="center")
    tracked(c, W / 2, 52, "SAMPLE EDITION  ·  PREPARED FOR ALEX  ·  FOR REFLECTION & ENTERTAINMENT", "CinzelSB", 6.0, GOLD_LIGHT, 1.8, align="center")
    b.c.showPage()


def p02_welcome(b: Book):
    c = b.c
    b.begin("WELCOME")
    y = title_block(c, "A NOTE FOR YOU", "Welcome, Alex.", None, 716, title_size=34)
    y -= 4
    y = para(c, X0, y, "This is your chart, written in plain English.", "CormMI", 15.5, GOLD_DARK, CW, 19)
    y -= 10
    p1 = ("Saju — also called the Four Pillars of Destiny, or BaZi in Chinese — is the Korean art of reading a life from the "
          "moment you were born. Your year, month, day and hour of birth each give two characters: eight in all. From those "
          "eight characters a reader sees the balance of the five elements, the voice of your Day Master, and the weather "
          "of the year ahead.")
    p2 = ("This edition is made to be kept: twenty pages you can print, leave beside your desk, and return to through 2027. "
          "Every character, date and number inside it comes from Paljagyeol’s Saju engine, whose calendar is built on the "
          "Korea Astronomy and Space Science Institute’s 24 solar-term times.")
    p3 = ("A note on tone: Saju describes tendencies and timing, not fixed fate. Read what resonates, let the rest wait, "
          "and keep the choices yours.")
    for p in (p1, p2, p3):
        y = para(c, X0, y, p, "Jost", 9.7, INK, CW, 15.2)
        y -= 10

    # contents panel (sized to its content) + three how-to-use cards below
    py_top = y - 4
    panel_bottom = py_top - 272
    card(c, X0, panel_bottom, CW, py_top - panel_bottom, fill=NAVY, stroke=GOLD, lw=0.8, r=8)
    tracked(c, X0 + 24, py_top - 26, "INSIDE THIS READING", "CinzelSB", 7.4, GOLD, 2.1)
    hline(c, X0 + 24, X1 - 24, py_top - 34, GOLD_DARK, 0.6)
    left = [
        ("01", "Cover"), ("02", "Welcome"), ("03", "Your four pillars"), ("04", "The five elements"),
        ("05", "You are The Lantern"), ("06", "The ten Day Masters"), ("07", "Your chart’s deeper pattern"),
        ("08", "2027 — the Fire Goat year"), ("09", "2027 at a glance"), ("10", "2027 in five areas"),
    ]
    right = [
        ("11", "The rhythm of twelve months"), ("12", "March — your brightest month"), ("13", "October — a month to be careful"),
        ("14", "February to May"), ("15", "June to September"), ("16", "October to January"), ("17", "The four seasons"),
        ("18", "Your ten-year luck cycles"), ("19", "How this reading was made"), ("20", "Closing"),
    ]
    colw = (CW - 48) / 2
    for ci, col in enumerate((left, right)):
        cx = X0 + 24 + ci * (colw + 8)
        for i, (num, name) in enumerate(col):
            ly = py_top - 54 - i * 21.5
            c.setFillColor(GOLD); c.setFont("CinzelSB", 7.0)
            c.drawString(cx, ly, num)
            c.setFillColor(CREAM); c.setFont("Jost", 8.9)
            c.drawString(cx + 24, ly, name)
            c.setFillColor(GOLD_LIGHT); c.setFont("Jost", 8.9)
            # dotted leader
            wname = pdfmetrics.stringWidth(name, "Jost", 8.9)
            xdot = cx + 24 + wname + 6
            c.setStrokeColor(GOLD_DARK); c.setLineWidth(0.4); c.setDash(0.6, 2.2)
            c.line(xdot, ly + 2.4, cx + colw - 2, ly + 2.4)
            c.setDash()

    # three how-to-use cards fill the foot of the page
    cy = panel_bottom - 14
    cy_bot = BOT + 4
    gap = 10.0
    cw3 = (CW - 2 * gap) / 3
    tips = [
        ("1", "Start with you", "Read your Day Master on page 5, then find the other nine Day Masters on page 6."),
        ("2", "Circle two dates", "Your brightest month is on page 12; the month to keep steady is on page 13."),
        ("3", "Keep it near", "Print it, leave it on your desk, and turn to page 11 at the start of each month."),
    ]
    for i, (n, h, t) in enumerate(tips):
        tx = X0 + i * (cw3 + gap)
        card(c, tx, cy_bot, cw3, cy - cy_bot, fill=CREAM_DEEP, stroke=GOLD_LINE, lw=0.6, r=6)
        c.setFillColor(NAVY); c.circle(tx + 18, cy - 18, 9, stroke=0, fill=1)
        c.setFillColor(GOLD_LIGHT); c.setFont("PlayfairSB", 10.5)
        c.drawCentredString(tx + 18, cy - 21.5, n)
        c.setFillColor(NAVY); c.setFont("PlayfairSB", 12.8)
        c.drawString(tx + 32, cy - 22, h)
        para(c, tx + 12, cy - 34, t, "Jost", 7.8, INK, cw3 - 24, 10.6)
    b.end()


def p03_four_pillars(b: Book):
    c = b.c
    b.begin("01  ·  YOUR FOUR PILLARS")
    y = title_block(c, "01  ·  YOUR FOUR PILLARS", "The four pillars of your birth",
                    "Saju means “four pillars”. Your year, month, day and hour of birth each give two characters. "
                    "The top character of your Day pillar is you.", 716)
    y -= 4
    # four pillar cards
    gap = 10.0
    wcard = (CW - 3 * gap) / 4
    ctop = y - 2
    ch = 258.0
    cbot = ctop - ch
    pillars = [
        ("YEAR", "乙", "Yi", "Yin Wood", "亥", "Hai", "Pig", "Water", "Insight", "Roots & family", False),
        ("MONTH", "癸", "Gui", "Yin Water", "未", "Wei", "Goat", "Earth", "Pressure", "Career & season", False),
        ("DAY", "丁", "Ding", "Yin Fire", "未", "Wei", "Goat", "Earth", "YOU", "You & partner", True),
        ("HOUR", "丁", "Ding", "Yin Fire", "未", "Wei", "Goat", "Earth", "Companion", "Later years", False),
    ]
    for i, (lab, hs, rs, he, hb, rb, re, be, god, role, hi) in enumerate(pillars):
        x = X0 + i * (wcard + gap)
        if hi:
            card(c, x, cbot, wcard, ch, fill=NAVY, stroke=GOLD, lw=1.0, r=7)
            ccol, goldc, subc = CREAM, GOLD_LIGHT, GOLD
        else:
            card(c, x, cbot, wcard, ch, fill=CREAM, stroke=GOLD_LINE, lw=0.7, r=7)
            ccol, goldc, subc = NAVY, GOLD_DARK, MUTED
        tracked(c, x + wcard / 2, ctop - 19, lab, "CinzelSB", 7.0, subc, 2.2, align="center")
        hline(c, x + 14, x + wcard - 14, ctop - 26, GOLD_LINE if not hi else GOLD_DARK, 0.5)
        # stem
        c.setFillColor(goldc); c.setFont("CJK", 38)
        c.drawCentredString(x + wcard / 2, ctop - 68, hs)
        c.setFillColor(ccol); c.setFont("Cinzel", 6.8)
        tracked(c, x + wcard / 2, ctop - 80, f"{rs}  ·  {he.upper()}", "Cinzel", 6.4, ccol, 1.0, align="center")
        # branch
        c.setFillColor(ccol); c.setFont("CJK", 38)
        c.drawCentredString(x + wcard / 2, ctop - 124, hb)
        c.setFillColor(ccol); c.setFont("Cinzel", 6.8)
        tracked(c, x + wcard / 2, ctop - 136, f"{rb}  ·  {re.upper()}", "Cinzel", 6.4, ccol, 1.0, align="center")
        hline(c, x + 14, x + wcard - 14, ctop - 146, GOLD_LINE if not hi else GOLD_DARK, 0.5)
        # ten god + role
        c.setFillColor(subc); c.setFont("CinzelSB", 6.0)
        tracked(c, x + wcard / 2, ctop - 160, "TEN GOD", "CinzelSB", 5.2, subc, 1.4, align="center")
        c.setFillColor(goldc if hi else NAVY); c.setFont("PlayfairSB", 12.5)
        c.drawCentredString(x + wcard / 2, ctop - 176, god if god != "YOU" else "You")
        c.setFillColor(subc); c.setFont("CinzelSB", 5.2)
        tracked(c, x + wcard / 2, ctop - 196, "ROLE IN THE CHART", "CinzelSB", 5.2, subc, 1.4, align="center")
        c.setFillColor(ccol); c.setFont("CormMI", 11.2)
        c.drawCentredString(x + wcard / 2, ctop - 211, role)
        if hi:
            c.setFillColor(GOLD_LIGHT); c.setFont("CinzelSB", 5.4)
            tracked(c, x + wcard / 2, cbot + 12, "YOUR DAY MASTER", "CinzelSB", 5.4, GOLD_LIGHT, 1.5, align="center")
        else:
            tracked(c, x + wcard / 2, cbot + 13, "HIDDEN: " + ("REN · JIA" if lab == "YEAR" else "DING · YI · JI"), "CinzelSB", 4.9, MUTED, 1.0, align="center")

    # birth data strip
    sy = cbot - 16
    card(c, X0, sy - 104, CW, 104, fill=CREAM_DEEP, stroke=GOLD_LINE, lw=0.6, r=6)
    tracked(c, X0 + 16, sy - 20, "YOUR BIRTH DATA, AS ENTERED", "CinzelSB", 6.3, GOLD_DARK, 1.8)
    items = [
        ("Date of birth", "July 15, 1995 (solar calendar)"),
        ("Time of birth", "2:30 PM KST (UTC+9)"),
        ("Place of birth", "Seoul, South Korea · 37.57°N, 126.98°E"),
        ("True solar time", "1:58 PM — Seoul’s longitude shifts clock time by −32 min"),
    ]
    iy = sy - 40
    for i, (k, v) in enumerate(items):
        col = i % 2
        row = i // 2
        xx = X0 + 16 + col * (CW / 2)
        yy = iy - row * 30
        c.setFillColor(MUTED); c.setFont("CinzelSB", 5.4)
        tracked(c, xx, yy, k.upper(), "CinzelSB", 5.4, MUTED, 1.3)
        c.setFillColor(INK); c.setFont("Jost", 8.8)
        c.drawString(xx, yy - 13, v)

    # how-to-read-the-table cards fill the foot of the page
    hy_top = sy - 104 - 14
    gap = 10.0
    cw3 = (CW - 2 * gap) / 3
    hh = hy_top - (BOT + 4)
    how = [
        ("Read the top line", "Each pillar is two characters: a heavenly stem (top) and an earthly branch (bottom). The stem is the visible energy; the branch is the ground it stands on."),
        ("The Day pillar is you", "Its top character, Ding (Yin Fire), is your Day Master. Its branch shows your partner and daily life."),
        ("One pillar per season", "Year = roots and family; Month = career and the season you were born in; Hour = later years and private life."),
    ]
    for i, (h, t) in enumerate(how):
        tx = X0 + i * (cw3 + gap)
        card(c, tx, BOT + 4, cw3, hh, fill=CREAM_DEEP, stroke=GOLD_LINE, lw=0.6, r=6)
        c.setFillColor(GOLD_DARK); c.setFont("CinzelSB", 5.6)
        tracked(c, tx + 12, hy_top - 20, f"HOW TO READ IT  ·  0{i+1}", "CinzelSB", 5.6, GOLD_DARK, 1.5)
        c.setFillColor(NAVY); c.setFont("PlayfairSB", 13.0)
        c.drawString(tx + 12, hy_top - 38, h)
        para(c, tx + 12, hy_top - 44, t, "Jost", 8.2, INK, cw3 - 24, 11.4)
    b.end()


def p04_elements(b: Book):
    c = b.c
    b.begin("02  ·  THE FIVE ELEMENTS")
    y = title_block(c, "02  ·  THE FIVE ELEMENTS", "What your chart is made of",
                    "Every character belongs to one of five elements — Wood, Fire, Earth, Metal and Water. "
                    "Count them, and you see where your chart is rich and where it is quiet.", 716)
    y -= 8
    # chart panel
    panel_top = y
    panel_h = 236
    panel_bot = panel_top - panel_h
    card(c, X0, panel_bot, CW, panel_h, fill=CREAM, stroke=GOLD_LINE, lw=0.7, r=7)
    tracked(c, X0 + 18, panel_top - 20, "FIVE ELEMENTS  ·  ALL 16 PIECES (VISIBLE + HIDDEN STEMS)", "CinzelSB", 6.2, GOLD_DARK, 1.6)
    els = [("Wood", 5, 1, "木"), ("Fire", 5, 2, "火"), ("Earth", 4, 3, "土"), ("Metal", 0, 0, "金"), ("Water", 2, 2, "水")]
    bar_x = X0 + 118
    bar_max = 312.0
    rows_top = panel_top - 40
    rowh = 36.5
    for i, (nm, total, vis, han) in enumerate(els):
        yy = rows_top - i * rowh
        c.setFillColor(INK); c.setFont("CinzelSB", 8.2)
        tracked(c, X0 + 18, yy - 3, nm.upper(), "CinzelSB", 7.4, NAVY, 1.6)
        c.setFillColor(GOLD_DARK); c.setFont("CJK", 11)
        c.drawRightString(X0 + 98, yy - 3, han)
        # track
        c.setFillColor(CREAM_DEEP); c.roundRect(bar_x, yy - 10, bar_max, 12, 3, stroke=0, fill=1)
        if total > 0:
            wv = bar_max * total / 5.0
            col = {"Wood": HexColor("#3F6B4A"), "Fire": RUST, "Earth": GOLD_DARK, "Metal": HexColor("#8C9199"), "Water": HexColor("#3B5F86")}[nm]
            c.setFillColor(col); c.roundRect(bar_x, yy - 10, wv, 12, 3, stroke=0, fill=1)
        c.setFillColor(NAVY); c.setFont("PlayfairSB", 13.5)
        c.drawString(bar_x + bar_max + 10, yy - 7, str(total))
        c.setFillColor(MUTED); c.setFont("Jost", 6.5)
        c.drawString(bar_x + bar_max + 26, yy - 6, f"/16   ({vis} visible)")
    hline(c, X0 + 18, X1 - 18, panel_bot + 22, GOLD_LINE, 0.5)
    tracked(c, X0 + 18, panel_bot + 9, "BARS SHOW TOTAL COUNT WITH HIDDEN STEMS  ·  SO A QUIET ELEMENT MAY STILL BE PRESENT UNDERNEATH", "CinzelSB", 5.2, MUTED, 1.2)

    # interpretation cards
    y2 = panel_bot - 14
    colw = (CW - 12) / 2
    card(c, X0, y2 - 104, colw, 104, fill=NAVY, stroke=GOLD, lw=0.8, r=7)
    tracked(c, X0 + 14, y2 - 18, "WHAT SUPPORTS YOU", "CinzelSB", 6.2, GOLD, 1.8)
    c.setFillColor(CREAM); c.setFont("PlayfairSB", 17)
    c.drawString(X0 + 14, y2 - 42, "Water — and Metal beside it")
    c.setFillColor(GOLD_LIGHT); c.setFont("Jost", 8.4)
    c.drawString(X0 + 14, y2 - 56, "Water is the element your chart is glad to see (2 of 16 today).")
    c.setFillColor(CREAM); c.setFont("Jost", 8.2)
    para(c, X0 + 14, y2 - 66, "Metal helps Water: boundaries, order, polish and knowing what to let go.", "Jost", 8.2, CREAM, colw - 28, 11.3)

    xx = X0 + colw + 12
    card(c, xx, y2 - 104, colw, 104, fill=CREAM_DEEP, stroke=GOLD_LINE, lw=0.7, r=7)
    tracked(c, xx + 14, y2 - 18, "WHAT TO WATCH", "CinzelSB", 6.2, GOLD_DARK, 1.8)
    c.setFillColor(NAVY); c.setFont("PlayfairSB", 17)
    c.drawString(xx + 14, y2 - 42, "Earth — already full")
    c.setFillColor(MUTED); c.setFont("Jost", 8.4)
    c.drawString(xx + 14, y2 - 56, "Three Goats give you 4 of 16 — steady, but easy to overdo.")
    para(c, xx + 14, y2 - 66, "When Earth piles up, the lantern smothers. Keep the room airy: Water and Metal keep it burning.", "Jost", 8.2, INK, colw - 28, 11.3)

    # balance meter
    by = y2 - 120
    hline(c, X0, X1, by + 6, GOLD_LINE, 0.5)
    tracked(c, X0, by - 10, "BALANCE", "CinzelSB", 6.2, GOLD_DARK, 1.8)
    c.setFillColor(INK); c.setFont("Jost", 8.8)
    c.drawString(X0 + 70, by - 10, "51% supporting energy  ·  49% expressing energy  —  a chart that holds the middle.")
    # meter bar
    mw = CW
    c.setFillColor(CREAM_DEEP); c.roundRect(X0, by - 30, mw, 8, 3, stroke=0, fill=1)
    c.setFillColor(GOLD); c.roundRect(X0, by - 30, mw * 0.511, 8, 3, stroke=0, fill=1)
    c.setFillColor(NAVY); c.roundRect(X0 + mw * 0.511, by - 30, mw * 0.489, 8, 3, stroke=0, fill=1)

    # note
    ny = by - 46
    note = ("Surface and depth. Count only the eight visible characters and you see Wood 1, Fire 2, Earth 3, Metal 0, Water 2. "
            "Open the hidden stems inside the branches and the picture fills out: Wood 5, Fire 5, Earth 4, Metal 0, Water 2. "
            "Metal is the one element that never appears — not a flaw, simply a quality you learn from people and practice: "
            "boundaries, polish, and letting go.")
    para(c, X0, ny, note, "Jost", 8.9, INK, CW, 13.4)
    ny -= 64
    card(c, X0, ny - 54, CW, 54, fill=CREAM_DEEP, stroke=GOLD_LINE, lw=0.6, r=5)
    c.setFillColor(GOLD_DARK); c.setFont("CinzelSB", 5.6)
    tracked(c, X0 + 12, ny - 14, "THE SEASON YOU WERE BORN", "CinzelSB", 5.6, GOLD_DARK, 1.5)
    para(c, X0 + 12, ny - 17, "Born in the Goat month (mid-July, high summer), Fire is at its peak. That is why Water — and moist Earth — is the element your chart is glad to see.", "Jost", 8.3, INK, CW - 24, 11.4)
    b.end()


def p05_daymaster(b: Book):
    c = b.c
    b.begin("03  ·  YOUR DAY MASTER")
    y = title_block(c, "03  ·  YOUR DAY MASTER", "You are The Lantern", None, 716)
    # left glyph block
    gy_top = y - 10
    card(c, X0, gy_top - 250, 176, 250, fill=NAVY, stroke=GOLD, lw=0.9, r=8)
    c.setFillColor(GOLD_LIGHT); c.setFont("CJK", 116)
    c.drawCentredString(X0 + 88, gy_top - 148, "丁")
    c.setFillColor(GOLD); c.setFont("CinzelSB", 7.0)
    tracked(c, X0 + 88, gy_top - 178, "DING  ·  YIN FIRE", "CinzelSB", 7.0, GOLD, 2.2, align="center")
    c.setFillColor(CREAM); c.setFont("PlayfairSB", 16)
    c.drawCentredString(X0 + 88, gy_top - 202, "The Lantern")
    c.setFillColor(GOLD_LIGHT); c.setFont("CormMI", 10.5)
    c.drawCentredString(X0 + 88, gy_top - 220, "quiet outside, warm inside")

    # right prose
    tx = X0 + 196
    tw = CW - 196
    yy = gy_top
    lead = "Your Day Master is Ding, Yin Fire — the small, steady flame that lights one patch of dark at a time."
    yy = para(c, tx, yy, lead, "CormMI", 14.6, GOLD_DARK, tw, 18) - 6
    paras = [
        "You are a lantern: quiet on the outside, warm inside. You do not need to fill a room to change it — your presence works on the people close enough to stand in your light.",
        "Your focus runs deep. You notice what others miss: the tone of a sentence, the detail left out of a plan. You bring care to the one person, one task and one craft in front of you, and research, writing, design, craft and care work are where that depth turns into results.",
        "The same sensitivity that lets you notice everything also tires you. You feel a room’s weather quickly and you burn steady rather than bright. Guard your quiet hours, and don’t wait to be understood: say what you need in one short sentence, and the people close to you will meet you there.",
    ]
    for p in paras:
        yy = para(c, tx, yy, p, "Jost", 9.5, INK, tw, 14.6) - 9

    # four cards
    cy_top = min(gy_top - 250, yy) - 16
    gap = 10.0
    cw4 = (CW - 3 * gap) / 4
    ch4 = 186.0
    cards = [
        ("STRENGTH", "Deep focus", "An eye for what others miss, and the patience to stay with one thing until it glows."),
        ("IN LOVE", "One person, deeply", "You grow close to one person rather than many. You show love with attention and small, steady care."),
        ("AT WORK", "Depth that builds", "Research, writing, design, craft, counselling — work where depth compounds over time."),
        ("PRACTICE", "Say it in one line", "Book your cool-down hours. Say your wish in one short sentence instead of waiting to be noticed."),
    ]
    for i, (lab, head, body) in enumerate(cards):
        x = X0 + i * (cw4 + gap)
        fill = NAVY if i == 0 else CREAM_DEEP
        stroke = GOLD if i == 0 else GOLD_LINE
        card(c, x, cy_top - ch4, cw4, ch4, fill=fill, stroke=stroke, lw=0.7, r=6)
        tc = GOLD if i == 0 else GOLD_DARK
        hc = CREAM if i == 0 else NAVY
        bc = CREAM if i == 0 else INK
        tracked(c, x + 12, cy_top - 18, lab, "CinzelSB", 5.6, tc, 1.6)
        yh = para(c, x + 12, cy_top - 24, head, "PlayfairSB", 13.0, hc, cw4 - 24, 15.2)
        para(c, x + 12, yh - 4, body, "Jost", 7.8, bc, cw4 - 24, 10.7)

    # classical details strip
    sy = cy_top - ch4 - 14
    card(c, X0, sy - 92, CW, 92, fill=CREAM, stroke=GOLD_LINE, lw=0.6, r=5)
    tracked(c, X0 + 12, sy - 17, "YOUR DAY MASTER IN CLASSICAL TERMS", "CinzelSB", 5.8, GOLD_DARK, 1.5)
    facts = [
        ("Stem", "Ding · Yin Fire"),
        ("Sits on", "Wei · Goat (Earth)"),
        ("Hidden in your Goat", "Ding Companion · Yi Insight · Ji Output"),
        ("Elsewhere in your chart", "Yi Insight (year) · Gui Pressure (month) · Ding Companion (hour)"),
    ]
    for i, (k, v) in enumerate(facts):
        yy2 = sy - 34 - i * 15
        c.setFillColor(MUTED); c.setFont("CinzelSB", 5.2)
        tracked(c, X0 + 12, yy2, k.upper(), "CinzelSB", 5.2, MUTED, 1.2)
        c.setFillColor(INK); c.setFont("Jost", 8.4)
        c.drawString(X0 + 130, yy2, v)
    b.end()


DAY_MASTERS = [
    ("甲", "Jia", "Yang Wood", "The Tall Tree",
     "You are a tall tree: you grow straight toward the light and follow the direction you set yourself. You start well and finish what you take on; the hard part is bending when you are wrong."),
    ("乙", "Yi", "Yin Wood", "The Vine and Flower",
     "You are a climbing vine: you bend with the wind without breaking and find your way to the light. You read people quickly — say no early so your own wish does not fade."),
    ("丙", "Bing", "Yang Fire", "The Midday Sun",
     "You are the midday sun: what you feel shows, and you brighten the room you stand in. You start with heat; tend the last step of what you begin, and keep saying thank you after things feel familiar."),
    ("丁", "Ding", "Yin Fire", "The Lantern",
     "You are a lantern: quiet outside, warm inside, lighting one patch of dark with deep focus. You notice what others miss — guard your quiet hours, and say what you want in one short sentence."),
    ("戊", "Wu", "Yang Earth", "The Mountain",
     "You are a mountain: slow to move, but people trust you and you hold the centre when things shake. Say “I am still thinking” out loud and late decisions stop reading as stubbornness."),
    ("己", "Ji", "Yin Earth", "The Garden Soil",
     "You are good garden soil: wide to receive and gifted at helping people and ideas grow. You carry other people’s loads too easily — answer requests a day later, and let yourself receive too."),
    ("庚", "Geng", "Yang Metal", "The Raw Iron",
     "You are raw iron before the grindstone: clear about right and wrong and quick to decide. Give the reason before the conclusion and the same words land differently; let empathy come before the fix."),
    ("辛", "Xin", "Yin Metal", "The Polished Gem",
     "You are a cut gem: high taste, high standards and an eye for small differences. You grade yourself harshly — ship at eighty points and refine later, and say it once when a remark stings."),
    ("壬", "Ren", "Yang Water", "The River and Sea",
     "You are a great river: wide in thought and unafraid of new places; blocked, you simply flow around. Hold no more than three things at once, and share your plans in advance so people close to you can relax."),
    ("癸", "Gui", "Yin Water", "The Dew and Spring Rain",
     "You are dew and spring rain: you seep in without a sound and read the feelings nobody says out loud. Worries grow when thoughts chase each other — write them down, and do not carry the mood of others."),
]


def p06_ten_daymasters(b: Book):
    c = b.c
    b.begin("03  ·  THE TEN DAY MASTERS")
    y = title_block(c, "03  ·  THE TEN DAY MASTERS", "The ten Day Masters — field guide",
                    "Your Day Master is the heavenly stem of your birth day: the “you” at the centre of the chart. There are only ten. "
                    "Yours is Ding, The Lantern — highlighted below. Find your friends and family, too.", 716)
    y -= 10
    gap = 10.0
    cw2 = (CW - gap) / 2
    rows = 5
    ch = (y - (BOT + 4) - gap * (rows - 1)) / rows
    for i, (han, rom, el, name, desc) in enumerate(DAY_MASTERS):
        col = i % 2
        row = i // 2
        x = X0 + col * (cw2 + gap)
        ytop = y - row * (ch + gap)
        hi = (han == "丁")
        fill = NAVY if hi else CREAM
        stroke = GOLD if hi else GOLD_LINE
        card(c, x, ytop - ch, cw2, ch, fill=fill, stroke=stroke, lw=0.9 if hi else 0.6, r=6)
        # hanja medallion
        c.setFillColor(GOLD_LIGHT if hi else GOLD_DARK); c.setFont("CJK", 26)
        c.drawCentredString(x + 28, ytop - 40, han)
        if hi:
            pill(c, x + 12, ytop - ch + 12, "YOURS", fill=GOLD, txt=NAVY, size=5.0, tracking=1.4, padx=6, h=12)
        tx = x + 54
        tw = cw2 - 66
        c.setFillColor(GOLD if hi else GOLD_DARK); c.setFont("CinzelSB", 6.0)
        tracked(c, tx, ytop - 18, f"{rom.upper()}  ·  {el.upper()}", "CinzelSB", 5.6, GOLD if hi else GOLD_DARK, 1.4)
        c.setFillColor(CREAM if hi else NAVY); c.setFont("PlayfairSB", 13.4)
        c.drawString(tx, ytop - 34, name)
        para(c, tx, ytop - 42, desc, "Jost", 7.8, CREAM if hi else INK, tw, 10.5)
    b.end()


def p07_structure(b: Book):
    c = b.c
    b.begin("03  ·  YOUR CHART’S DEEPER PATTERN")
    y = title_block(c, "03  ·  YOUR CHART’S DEEPER PATTERN", "The deeper pattern of your chart",
                    "The characters in your chart do not stand alone; they speak to each other. Here is the structure a traditional reader would look at first.", 716)
    y -= 6
    # structure box
    card(c, X0, y - 84, CW, 84, fill=NAVY, stroke=GOLD, lw=0.9, r=7)
    tracked(c, X0 + 16, y - 18, "YOUR STRUCTURE  ·  OUTPUT (EATING GOD)", "CinzelSB", 6.4, GOLD, 1.9)
    c.setFillColor(CREAM); c.setFont("PlayfairSB", 16)
    c.drawString(X0 + 16, y - 40, "A chart that is fed by making, caring and craft")
    para(c, X0 + 16, y - 46, "The month branch Wei’s main hidden stem is Ji (己, Yin Earth), which surfaces as Output energy. By a common reading your chart leans toward the Eating God / Output structure — a life built by what you make and give.", "Jost", 8.6, CREAM, CW - 32, 12.0)

    # hidden stems table
    ty = y - 100
    card(c, X0, ty - 138, CW, 138, fill=CREAM, stroke=GOLD_LINE, lw=0.7, r=6)
    tracked(c, X0 + 16, ty - 18, "WHAT SITS UNDER EACH BRANCH  ·  HIDDEN STEMS & THEIR ENERGIES (TEN GODS)", "CinzelSB", 6.0, GOLD_DARK, 1.5)
    cols = [
        ("YEAR", "亥", "Hai · Pig", "壬 Ren — Status", "甲 Jia — Support"),
        ("MONTH", "未", "Wei · Goat", "丁 Ding — Companion", "乙 Yi — Insight", "己 Ji — Output"),
        ("DAY", "未", "Wei · Goat", "丁 Ding — Companion", "乙 Yi — Insight", "己 Ji — Output"),
        ("HOUR", "未", "Wei · Goat", "丁 Ding — Companion", "乙 Yi — Insight", "己 Ji — Output"),
    ]
    for i, col in enumerate(cols):
        xx = X0 + 16 + i * ((CW - 32) / 4)
        if i:
            c.setStrokeColor(GOLD_LINE); c.setLineWidth(0.5)
            c.line(xx - 8, ty - 104, xx - 8, ty - 26)
        c.setFillColor(MUTED); c.setFont("CinzelSB", 5.4)
        tracked(c, xx, ty - 36, col[0], "CinzelSB", 5.4, GOLD_DARK, 1.4)
        c.setFillColor(NAVY); c.setFont("CJK", 20)
        c.drawString(xx, ty - 62, col[1])
        c.setFillColor(MUTED); c.setFont("Jost", 7.0)
        c.drawString(xx + 26, ty - 57, col[2])
        for j, line in enumerate(col[3:]):
            c.setFillColor(INK); c.setFont("Jost", 8.0)
            c.drawString(xx, ty - 82 - j * 15, line)

    # signatures
    sy = ty - 150
    hline(c, X0, X1, sy + 4, GOLD_LINE, 0.5)
    tracked(c, X0, sy - 10, "FOUR SIGNATURES A READER WOULD NOTICE", "CinzelSB", 6.2, GOLD_DARK, 1.7)
    sigs = [
        ("The Ding–Gui clash", "Your own Ding fire and the Gui water above your month pillar face each other. It shows as a tug between your inner pace and the demands of your season — not a flaw, a tension to manage."),
        ("Hai–Wei half-wood frame", "The Pig in your year and the Goats in your day and hour lean together into Wood. Wood feeds Fire: a quiet source of support runs through your chart."),
        ("Nobleman in the Pig", "Tianyi Nobleman sits in your Year branch — help from family, elders and the roots you came from."),
        ("Canopy and Red Beauty", "Huagai (Canopy) and Hongyan (Red Beauty) sit in all three Goats: a reflective, artistic streak and a quiet pull in love."),
    ]
    colw = (CW - 12) / 2
    for i, (h, t) in enumerate(sigs):
        cx = X0 + (i % 2) * (colw + 12)
        cyy = sy - 34 - (i // 2) * 72
        c.setFillColor(GOLD_DARK); c.setFont("CinzelSB", 6.0)
        c.circle(cx + 3, cyy - 1, 2.2, stroke=0, fill=1)
        c.setFillColor(NAVY); c.setFont("PlayfairSB", 12.2)
        c.drawString(cx + 12, cyy - 5, h)
        para(c, cx + 12, cyy - 10, t, "Jost", 7.9, INK, colw - 12, 10.8)

    # 12 stages line
    ey = sy - 34 - 2 * 72 - 6
    card(c, X0, ey - 42, CW, 42, fill=CREAM_DEEP, stroke=GOLD_LINE, lw=0.6, r=5)
    tracked(c, X0 + 12, ey - 14, "THE TWELVE STAGES", "CinzelSB", 5.6, GOLD_DARK, 1.4)
    c.setFillColor(INK); c.setFont("Jost", 8.2)
    c.drawString(X0 + 12, ey - 30, "Year: Conception  ·  Month: Official  ·  Day: Official  ·  Hour: Official")
    c.setFillColor(MUTED); c.setFont("Jost", 7.6)
    c.drawString(X0 + 300, ey - 30, "— the stage where responsibility begins and a role is taken up.")

    # glossary of the ten energies — fills the foot of the page
    gy = ey - 42 - 16
    tracked(c, X0, gy, "THE TEN ENERGIES, IN ONE LINE", "CinzelSB", 6.0, GOLD_DARK, 1.7)
    gl = [("Companion", "own will · peers"), ("Rival", "competition · sharing"), ("Output", "making · ease"),
          ("Expression", "voice · flair"), ("Venture", "movement · chances"), ("Savings", "money · order"),
          ("Pressure", "duty · stakes"), ("Status", "role · promises"), ("Insight", "study · intuition"),
          ("Support", "help · learning")]
    gw = (CW - 4 * 8) / 5
    gh = (gy - 10 - (BOT + 4) - 6) / 2
    for i, (nm, ds) in enumerate(gl):
        gx = X0 + (i % 5) * (gw + 8)
        gtop = gy - 10 - (i // 5) * (gh + 6)
        card(c, gx, gtop - gh, gw, gh, fill=CREAM, stroke=GOLD_LINE, lw=0.5, r=4)
        c.setFillColor(NAVY); c.setFont("PlayfairSB", 10.6)
        c.drawString(gx + 8, gtop - 15, nm)
        c.setFillColor(MUTED); c.setFont("Jost", 6.6)
        c.drawString(gx + 8, gtop - 27, ds)
    b.end()


def p08_year(b: Book):
    c = b.c
    b.begin("04  ·  THE YEAR AHEAD")
    y = title_block(c, "04  ·  THE YEAR AHEAD", "2027 — the Fire Goat year", None, 716)
    # big year display
    yy = y - 4
    card(c, X0, yy - 112, CW, 112, fill=NAVY, stroke=GOLD, lw=0.9, r=8)
    c.setFillColor(GOLD_LIGHT); c.setFont("CinzelB", 46)
    c.drawString(X0 + 24, yy - 76, "2027")
    c.setFillColor(CREAM); c.setFont("CJK", 38)
    c.drawRightString(X1 - 26, yy - 66, "丁未")
    c.setFillColor(GOLD); c.setFont("CinzelSB", 7.2)
    tracked(c, X1 - 26, yy - 88, "DING-WEI  ·  YIN FIRE OVER GOAT (EARTH)", "CinzelSB", 6.6, GOLD, 1.6, align="right")
    tracked(c, X0 + 24, yy - 96, "YEAR OF THE FIRE GOAT", "CinzelSB", 6.4, GOLD, 2.0)

    # main statement
    yy -= 130
    c.setFillColor(GOLD_DARK); c.setFont("CinzelSB", 6.4)
    tracked(c, X0, yy, "YOUR DAY MASTER DING MEETS DING IN 2027", "CinzelSB", 6.4, GOLD_DARK, 1.8)
    yy -= 22
    c.setFillColor(NAVY); c.setFont("PlayfairSB", 25)
    c.drawString(X0, yy, "A year of standing on your own feet")
    yy -= 22
    c.setFillColor(GOLD_DARK); c.setFont("CormMI", 12.6)
    c.drawString(X0, yy, "Companion energy — energy like your own — stays beside you all year.")
    yy -= 20
    body = ("Energy just like your own stays beside you all year, so your power to decide and push ahead grows. It is a good "
            "time to prepare for the independence or fresh start you have put off, and to meet people who think like you. "
            "You may dig in your heels, so ask for one more opinion before big decisions.")
    yy = para(c, X0, yy, body, "Jost", 9.8, INK, CW, 15.2)

    # what to watch + promise
    yy -= 10
    colw = (CW - 12) / 2
    card(c, X0, yy - 86, colw, 86, fill=CREAM_DEEP, stroke=GOLD_LINE, lw=0.7, r=6)
    tracked(c, X0 + 14, yy - 18, "WHAT TO WATCH IN 2027", "CinzelSB", 5.8, RUST, 1.5)
    c.setFillColor(NAVY); c.setFont("PlayfairSB", 14.5)
    c.drawString(X0 + 14, yy - 40, "Don’t carry everything alone")
    para(c, X0 + 14, yy - 46, "Your own current is strong this year. Hand one thing over before it drains you.", "Jost", 8.0, INK, colw - 28, 11.0)

    xx = X0 + colw + 12
    card(c, xx, yy - 86, colw, 86, fill=NAVY, stroke=GOLD, lw=0.8, r=6)
    tracked(c, xx + 14, yy - 18, "YOUR PROMISE TO YOURSELF FOR 2027", "CinzelSB", 5.8, GOLD, 1.5)
    c.setFillColor(CREAM); c.setFont("PlayfairSB", 14.5)
    c.drawString(xx + 14, yy - 40, "A year of going all the way")
    c.setFillColor(GOLD_LIGHT); c.setFont("CormMI", 11.5)
    c.drawString(xx + 14, yy - 56, "…at my own pace.")

    # notes about the year
    yy -= 104
    hline(c, X0, X1, yy, GOLD_LINE, 0.5)
    notes = [
        ("Where 2027 sits in your chart", "The year pillar Ding-Wei repeats your Day Master Ding and your Goat. The year’s stem is Companion energy and its branch returns to your day and hour pillars."),
        ("The Saju year begins at the Start of Spring", "Around February 4, not January 1. The twelve months of the Fire Goat year run from 4 February 2027 to 3 February 2028."),
        ("Your age through this year", "You turn 32 in July 2027 — the last year of your 23–32 Geng-Chen luck cycle (2018–2027)."),
    ]
    for h, t in notes:
        c.setFillColor(GOLD_DARK); c.setFont("CinzelSB", 5.8)
        tracked(c, X0, yy - 14, h.upper(), "CinzelSB", 5.8, GOLD_DARK, 1.5)
        yy2 = para(c, X0, yy - 18, t, "Jost", 8.4, INK, CW, 11.6)
        yy = yy2 - 20

    # three ways to use 2027 — fills the foot of the page
    cy = yy - 6
    gap = 10.0
    cw3 = (CW - 2 * gap) / 3
    hh = cy - (BOT + 4)
    uses = [
        ("Decide in your own name", "What you choose goes better this year than what others hand you. Put one goal above your desk."),
        ("Ask one more opinion", "Your will is strong. Before a big decision, ask one person you trust — then decide."),
        ("Hand one thing over", "You have so much energy that you miss your chance to rest. Pick one thing to hand over this week."),
    ]
    for i, (h, t) in enumerate(uses):
        ux = X0 + i * (cw3 + gap)
        card(c, ux, BOT + 4, cw3, hh, fill=CREAM_DEEP, stroke=GOLD_LINE, lw=0.6, r=6)
        tracked(c, ux + 12, cy - 20, f"HOW TO USE 2027  ·  0{i+1}", "CinzelSB", 5.4, GOLD_DARK, 1.4)
        c.setFillColor(NAVY); c.setFont("PlayfairSB", 12.6)
        c.drawString(ux + 12, cy - 38, h)
        para(c, ux + 12, cy - 44, t, "Jost", 7.9, INK, cw3 - 24, 10.8)
    b.end()


def p09_glance(b: Book):
    c = b.c
    b.begin("04  ·  THE YEAR AHEAD")
    y = title_block(c, "04  ·  THE YEAR AHEAD", "2027 at a glance",
                    "Two dates to circle, one stretch to lean into, and the month to keep steady.", 716)
    y -= 8
    colw = (CW - 12) / 2
    card_h = 280.0
    # best month card
    card(c, X0, y - card_h, colw, card_h, fill=NAVY, stroke=GOLD, lw=0.9, r=8)
    pill(c, X0 + 16, y - 30, "YOUR BRIGHTEST MONTH", fill=GOLD, txt=NAVY, size=5.8, tracking=1.5, padx=8, h=15)
    c.setFillColor(CREAM); c.setFont("PlayfairSB", 26)
    c.drawString(X0 + 16, y - 64, "March 2027")
    c.setFillColor(GOLD); c.setFont("CinzelSB", 7.0)
    tracked(c, X0 + 16, y - 80, "GUI-MAO  ·  6 MAR – 4 APR", "CinzelSB", 6.6, GOLD, 1.5)
    c.setFillColor(GOLD_LIGHT); c.setFont("CinzelSB", 6.0)
    tracked(c, X0 + 16, y - 98, "PEAK", "CinzelSB", 6.0, GOLD_LIGHT, 1.6)
    dot_meter(c, X0 + 58, y - 96, 5, on=GOLD, off=NAVY_MID)
    para(c, X0 + 16, y - 110,
         "Water — the element your chart is glad to see — arrives on the month stem (Gui, Pressure energy). The Rabbit branch "
         "completes a Wood frame with your Pig and Goats (the Hai-Mao-Wei three-harmony), and Wood feeds your Fire.",
         "Jost", 8.7, CREAM, colw - 32, 12.4)
    tracked(c, X0 + 16, y - 210, "PUSH AHEAD WITH THIS", "CinzelSB", 5.8, GOLD, 1.5)
    c.setFillColor(CREAM); c.setFont("PlayfairSB", 13.5)
    c.drawString(X0 + 16, y - 228, "A difficult task you have put off")
    para(c, X0 + 16, y - 234, "Start the hard thing now and it comes loose faster than you think.", "Jost", 8.3, GOLD_LIGHT, colw - 32, 11.2)

    # care month card
    xx = X0 + colw + 12
    card(c, xx, y - card_h, colw, card_h, fill=CREAM_DEEP, stroke=RUST, lw=0.9, r=8)
    pill(c, xx + 16, y - 30, "A MONTH TO BE CAREFUL", fill=RUST, txt=CREAM, size=5.8, tracking=1.5, padx=8, h=15)
    c.setFillColor(NAVY); c.setFont("PlayfairSB", 26)
    c.drawString(xx + 16, y - 64, "October 2027")
    c.setFillColor(GOLD_DARK); c.setFont("CinzelSB", 7.0)
    tracked(c, xx + 16, y - 80, "GENG-XU  ·  8 OCT – 7 NOV", "CinzelSB", 6.6, GOLD_DARK, 1.5)
    tracked(c, xx + 16, y - 98, "REST", "CinzelSB", 6.0, RUST, 1.6)
    dot_meter(c, xx + 58, y - 96, 1, on=RUST, off=CREAM_WARM)
    para(c, xx + 16, y - 110,
         "Savings energy asks you to keep the books, but the Dog branch rubs against your Goat (a Wei–Xu rub) and Earth is "
         "already full in your chart. The month runs at 1 of 5 — low lift, not disaster.", "Jost", 8.7, INK, colw - 32, 12.4)
    tracked(c, xx + 16, y - 210, "WATCH FOR", "CinzelSB", 5.8, RUST, 1.5)
    c.setFillColor(NAVY); c.setFont("PlayfairSB", 13.5)
    c.drawString(xx + 16, y - 228, "Too much thrift and worry")
    para(c, xx + 16, y - 234, "Make two lists — will spend, won’t spend — and don’t put off what you truly need.", "Jost", 8.3, INK, colw - 32, 11.2)

    # three good days
    gy = y - card_h - 16
    tracked(c, X0, gy, "THREE GOOD DAYS IN MARCH", "CinzelSB", 6.0, GOLD_DARK, 1.6)
    days = [("TUE 16 MAR", "甲午", "A day when help reaches you", "Ask a favour or send your application."),
            ("THU 25 MAR", "癸卯", "A day when hard things come loose", "Finish the heavy task you have postponed."),
            ("WED 31 MAR", "己酉", "A day when what you make shines", "Bring out what you have been working on.")]
    dw = CW / 3
    ay_bottom = gy - 24
    for i, (d, gz, h, act) in enumerate(days):
        dx = X0 + i * dw
        c.setFillColor(GOLD_DARK); c.setFont("CinzelSB", 6.0)
        tracked(c, dx, gy - 18, d, "CinzelSB", 6.0, GOLD_DARK, 1.4)
        c.setFillColor(NAVY); c.setFont("CJK", 15)
        c.drawString(dx + 64, gy - 22, gz)
        yh = para(c, dx, gy - 24, h, "PlayfairSB", 11.0, NAVY, dw - 12, 13.0)
        c.setFillColor(INK); c.setFont("Jost", 7.8)
        c.drawString(dx, yh - 11.5, act)
        ay_bottom = min(ay_bottom, yh - 11.5)

    # days to step around
    ay = ay_bottom - 20
    tracked(c, X0, ay, "DAYS TO STEP AROUND IN OCTOBER", "CinzelSB", 6.0, RUST, 1.6)
    bad = [("WED 13 OCT", "乙丑", "Just research — don’t decide"), ("MON 25 OCT", "丁丑", "Only what you can do alone"),
           ("SAT 6 NOV", "己丑", "Eat well and rest")]
    for i, (d, gz, act) in enumerate(bad):
        dx = X0 + i * dw
        c.setFillColor(RUST); c.setFont("CinzelSB", 5.8)
        tracked(c, dx, ay - 15, d, "CinzelSB", 5.8, RUST, 1.3)
        c.setFillColor(NAVY); c.setFont("CJK", 14)
        c.drawString(dx + 60, ay - 19, gz)
        c.setFillColor(INK); c.setFont("Jost", 8.0)
        c.drawString(dx, ay - 31, act)

    # other strong stretch card
    cy = ay - 44
    card(c, X0, BOT + 4, CW, cy - (BOT + 4), fill=NAVY, stroke=GOLD, lw=0.8, r=6)
    tracked(c, X0 + 14, cy - 18, "THE OTHER STRONG STRETCH  ·  8 NOV 2027 – 5 JAN 2028", "CinzelSB", 5.8, GOLD, 1.5)
    c.setFillColor(CREAM); c.setFont("PlayfairSB", 15)
    c.drawString(X0 + 14, cy - 42, "Xin-Hai, then Ren-Zi — two 5/5 months back to back")
    para(c, X0 + 14, cy - 50, "Venture energy brings people and chances; Status energy brings recognition and promises. If you held something back in October, bring it out here, before the year closes.", "Jost", 8.2, GOLD_LIGHT, CW - 28, 11.2)
    tricks = ["Reach out first to three people you have put off", "Ask for the role or terms you want, in writing", "Say yes to one invitation you would normally skip"]
    tw = (CW - 28) / 3
    for i, t in enumerate(tricks):
        tx = X0 + 14 + i * tw
        c.setFillColor(GOLD); c.setFont("CinzelSB", 6.0)
        c.drawString(tx, cy - 84, f"0{i+1}")
        para(c, tx + 14, cy - 82, t, "Jost", 8.0, CREAM, tw - 20, 10.8)
    b.end()


def p10_five_areas(b: Book):
    c = b.c
    b.begin("04  ·  THE YEAR AHEAD")
    y = title_block(c, "04  ·  THE YEAR AHEAD", "2027 in five areas",
                    "One line for each part of life, with something to try. Read them together: they all come from the same Companion year.", 716)
    y -= 10
    areas = [
        ("財", "MONEY", "The clearer your share, the more you keep", "Shared spending tends to grow this year.", "Keep shared money in a separate envelope."),
        ("業", "WORK & STUDY", "Work in your own name gains strength", "What you choose goes better than what others hand you.", "Post one goal for this year above your desk."),
        ("友", "PEOPLE", "Friends in the same boat are a big strength", "You’ll often meet people walking the same road.", "Choose a friend to see once a month."),
        ("情", "LOVE & FAMILY", "Respect each other’s time and it gets easier", "It’s a year you both know what you want.", "Make one day a week a day off for each of you."),
        ("休", "MIND & BODY", "You may tire from doing it all alone", "You have so much energy that you miss your chance to rest.", "Pick one thing to hand over this week."),
    ]
    gap = 9.0
    ah = (y - (BOT + 2) - gap * 4) / 5
    bx = X1 - 156 - 10
    bw = 156
    for i, (han, lab, head, line, try_) in enumerate(areas):
        ytop = y - i * (ah + gap)
        card(c, X0, ytop - ah, CW, ah, fill=CREAM if i % 2 == 0 else CREAM_DEEP, stroke=GOLD_LINE, lw=0.7, r=7)
        c.setFillColor(NAVY); c.circle(X0 + 38, ytop - ah / 2, 22, stroke=0, fill=1)
        c.setFillColor(GOLD_LIGHT); c.setFont("CJK", 21)
        c.drawCentredString(X0 + 38, ytop - ah / 2 - 7.5, han)
        tx = X0 + 76
        tw = bx - tx - 12
        c.setFillColor(GOLD_DARK); c.setFont("CinzelSB", 6.2)
        tracked(c, tx, ytop - 20, lab, "CinzelSB", 6.2, GOLD_DARK, 1.7)
        yh = para(c, tx, ytop - 25, head, "PlayfairSB", 14.4, NAVY, tw, 16.6)
        para(c, tx, yh - 2, line, "Jost", 8.5, INK, tw, 11.6)
        # try box (right)
        c.setFillColor(CREAM_DEEP if i % 2 == 0 else CREAM)
        c.roundRect(bx, ytop - ah + 10, bw, ah - 20, 5, stroke=0, fill=1)
        c.setStrokeColor(GOLD_LINE); c.setLineWidth(0.5)
        c.roundRect(bx, ytop - ah + 10, bw, ah - 20, 5, stroke=1, fill=0)
        tracked(c, bx + 10, ytop - 26, "TRY THIS", "CinzelSB", 5.4, GOLD_DARK, 1.4)
        para(c, bx + 10, ytop - 30, try_, "Jost", 7.9, INK, bw - 20, 10.6)
    b.end()


def p11_rhythm(b: Book):
    c = b.c
    b.begin("04  ·  THE YEAR AHEAD")
    y = title_block(c, "04  ·  THE YEAR AHEAD", "The rhythm of twelve months",
                    "In the Four Pillars calendar the year begins at the Start of Spring, around February 4 — so the chart runs from February 2027 to January 2028.", 716)
    y -= 14

    MON = [("FEB", "壬寅", "Status"), ("MAR", "癸卯", "Pressure"), ("APR", "甲辰", "Support"), ("MAY", "乙巳", "Insight"),
           ("JUN", "丙午", "Rival"), ("JUL", "丁未", "Companion"), ("AUG", "戊申", "Expression"), ("SEP", "己酉", "Output"),
           ("OCT", "庚戌", "Savings"), ("NOV", "辛亥", "Venture"), ("DEC", "壬子", "Status"), ("JAN", "癸丑", "Pressure")]
    vals = [m["v"] for m in RAW["months"]]
    base_y = y - 300
    maxh = 236.0
    slot = CW / 12.0
    barw = 26.0
    for i in range(12):
        cx = X0 + slot * (i + 0.5)
        v = vals[i]
        h = maxh * v / 5.0
        col = [None, RUST, GOLD_LINE, GOLD_LIGHT, GOLD, GOLD_LIGHT][v]
        # bar
        c.setFillColor(col); c.roundRect(cx - barw / 2, base_y, barw, h, 3.5, stroke=0, fill=1)
        # number
        c.setFillColor(CREAM if v == 1 else NAVY); c.setFont("PlayfairSB", 11.5)
        c.drawCentredString(cx, base_y + h - 16, str(v))
        # month + gz
        c.setFillColor(NAVY); c.setFont("CinzelSB", 6.8)
        tracked(c, cx, base_y - 16, MON[i][0], "CinzelSB", 6.6, NAVY, 1.2, align="center")
        c.setFillColor(GOLD_DARK); c.setFont("CJK", 10.5)
        c.drawCentredString(cx, base_y - 31, MON[i][1])
        c.setFillColor(MUTED); c.setFont("Jost", 5.9)
        c.drawCentredString(cx, base_y - 43, MON[i][2])
    # baseline
    hline(c, X0, X1, base_y, GOLD_DARK, 0.8)

    # legend
    ly = base_y - 68
    items = [("5", "Peak month", GOLD), ("4", "Strong month", GOLD_LIGHT), ("3", "Steady month", GOLD_LINE), ("2", "Hold month", CREAM_WARM), ("1", "Rest / careful", RUST)]
    lx = X0
    for v, lab, col in items:
        c.setFillColor(col); c.roundRect(lx, ly - 2, 11, 11, 2, stroke=0, fill=1)
        c.setFillColor(INK); c.setFont("Jost", 7.8)
        c.drawString(lx + 15, ly, f"{v}  {lab}")
        lx += 15 + pdfmetrics.stringWidth(f"{v}  {lab}", "Jost", 7.8) + 16

    # reading notes
    ny = ly - 24
    note = ("How to read it: the bar is the month’s lift for your chart. A month rises when its stem or branch is the element you "
            "are glad to see (Water), when it joins your chart in a harmony (pair, trine) and when it brings a helpful ten-god; "
            "it falls when Earth piles on or the branch clashes or rubs with your Goat.")
    ny = para(c, X0, ny, note, "Jost", 8.6, INK, CW, 12.6) - 24
    card(c, X0, ny - 78, CW, 78, fill=CREAM_DEEP, stroke=GOLD_LINE, lw=0.6, r=5)
    tracked(c, X0 + 12, ny - 16, "THE SHAPE OF YOUR YEAR", "CinzelSB", 5.6, GOLD_DARK, 1.4)
    para(c, X0 + 12, ny - 20, "Three peaks — March, November and December, each 5 of 5 — a long quiet middle from July to October, and a soft landing in January 2028. Your brightest single month is March; your steadiest work happens in the winter stretch.", "Jost", 8.4, INK, CW - 24, 11.4)
    b.end()


def p12_march(b: Book):
    c = b.c
    b.begin("05  ·  YOUR BRIGHTEST MONTH")
    y = title_block(c, "05  ·  YOUR BRIGHTEST MONTH", "March 2027", None, 716)
    yy = y - 2
    card(c, X0, yy - 62, CW, 62, fill=NAVY, stroke=GOLD, lw=0.9, r=7)
    c.setFillColor(CREAM); c.setFont("CJK", 30)
    c.drawString(X0 + 18, yy - 42, "癸卯")
    c.setFillColor(GOLD); c.setFont("CinzelSB", 6.8)
    tracked(c, X0 + 112, yy - 22, "GUI-MAO  ·  PRESSURE ENERGY  ·  6 MARCH – 4 APRIL 2027", "CinzelSB", 6.6, GOLD, 1.6)
    c.setFillColor(CREAM); c.setFont("PlayfairSB", 17.5)
    c.drawString(X0 + 112, yy - 45, "Your peak month — strength 5 of 5")
    dot_meter(c, X1 - 78, yy - 36, 5, r=3.4, gap=9.4, on=GOLD, off=NAVY_MID)

    ry = yy - 78
    tracked(c, X0, ry, "WHY THIS MONTH IS YOURS", "CinzelSB", 6.4, GOLD_DARK, 1.8)
    reasons = [
        ("1", "Water arrives on the month stem", "The month stem Gui is Yin Water — the element your chart is glad to see — serving as Pressure energy. It cools a mid-summer chart and puts weight behind your words."),
        ("2", "A Wood frame closes around you", "The Rabbit in this month’s branch joins the Pig in your year and the Goats in your day and hour. The Hai-Mao-Wei three-harmony: scattered strength gathers in one place, and Wood feeds your Fire."),
        ("3", "Pressure asks you to start", "Pressure energy is not comfort — it is responsibility and stakes. That is why March rewards the hard thing you have been postponing instead of rest."),
    ]
    ry -= 14
    for num, h, t in reasons:
        c.setFillColor(GOLD); c.circle(X0 + 12, ry - 9, 11, stroke=0, fill=1)
        c.setFillColor(NAVY); c.setFont("PlayfairSB", 12.5)
        c.drawCentredString(X0 + 12, ry - 13.2, num)
        c.setFillColor(NAVY); c.setFont("PlayfairSB", 14.4)
        c.drawString(X0 + 32, ry - 6, h)
        ry2 = para(c, X0 + 32, ry - 12, t, "Jost", 8.6, INK, CW - 32, 12.2)
        ry = ry2 - 22

    # push ahead card
    py = ry - 2
    card(c, X0, py - 108, CW, 108, fill=CREAM_DEEP, stroke=GOLD, lw=0.8, r=7)
    tracked(c, X0 + 16, py - 20, "PUSH AHEAD WITH THIS  ·  YOUR MARCH THEME", "CinzelSB", 6.0, GOLD_DARK, 1.7)
    c.setFillColor(NAVY); c.setFont("PlayfairSB", 17)
    c.drawString(X0 + 16, py - 42, "A difficult task you have put off")
    steps = ["Write down the deadline of the task you dread most",
             "Split it into three and finish one part at a time",
             "Tell your supervisor or the other person directly"]
    for i, s in enumerate(steps):
        sx = X0 + 16 + i * ((CW - 32) / 3)
        c.setFillColor(GOLD_DARK); c.setFont("CinzelSB", 6.4)
        c.drawString(sx, py - 64, f"0{i+1}")
        para(c, sx, py - 68, s, "Jost", 8.2, INK, (CW - 32) / 3 - 12, 11.0)

    # good days
    gy = py - 108 - 22
    tracked(c, X0, gy, "THREE GOOD DAYS THIS MONTH", "CinzelSB", 6.4, GOLD_DARK, 1.8)
    days = [
        ("TUE 16 MAR", "甲午", "A day when help reaches you", "Ask a favour or send your application today.",
         "Jia (Yang Wood) is Support energy for you. Wu (Horse) pairs with Wei (Goat) in your chart (six-harmony)."),
        ("THU 25 MAR", "癸卯", "A day when hard things come loose", "Finish the heavy task you have been putting off.",
         "Gui is Pressure energy for you — and the Water your chart is glad to see. Mao joins with Wei in your chart."),
        ("WED 31 MAR", "己酉", "A day when what you make shines", "Bring out what you have been working on.",
         "Ji (Yin Earth) is Output energy for you. Nothing in the day clashes with your chart."),
    ]
    gap = 10
    dw = (CW - 2 * gap) / 3
    dy_top = gy - 14
    dh = max(124.0, dy_top - (BOT + 4))
    for i, (d, gz, h, act, why) in enumerate(days):
        dx = X0 + i * (dw + gap)
        card(c, dx, dy_top - dh, dw, dh, fill=CREAM, stroke=GOLD_LINE, lw=0.7, r=6)
        tracked(c, dx + 10, dy_top - 18, d, "CinzelSB", 6.0, GOLD_DARK, 1.4)
        c.setFillColor(NAVY); c.setFont("CJK", 16)
        c.drawRightString(dx + dw - 10, dy_top - 22, gz)
        yh = para(c, dx + 10, dy_top - 28, h, "PlayfairSB", 11.0, NAVY, dw - 20, 13.0)
        yy3 = para(c, dx + 10, yh - 4, act, "Jost", 8.0, INK, dw - 20, 10.8)
        para(c, dx + 10, yy3 - 6, why, "Jost", 7.4, MUTED, dw - 20, 10.0)
    b.end()


def p13_october(b: Book):
    c = b.c
    b.begin("05  ·  A MONTH TO BE CAREFUL")
    y = title_block(c, "05  ·  A MONTH TO BE CAREFUL", "October 2027", None, 716)
    yy = y - 2
    card(c, X0, yy - 62, CW, 62, fill=CREAM_DEEP, stroke=RUST, lw=0.9, r=7)
    c.setFillColor(NAVY); c.setFont("CJK", 30)
    c.drawString(X0 + 18, yy - 42, "庚戌")
    c.setFillColor(RUST); c.setFont("CinzelSB", 6.8)
    tracked(c, X0 + 112, yy - 22, "GENG-XU  ·  SAVINGS ENERGY  ·  8 OCTOBER – 7 NOVEMBER 2027", "CinzelSB", 6.6, RUST, 1.6)
    c.setFillColor(NAVY); c.setFont("PlayfairSB", 17.0)
    c.drawString(X0 + 112, yy - 45, "Keep it steady — strength 1 of 5")
    dot_meter(c, X1 - 78, yy - 36, 1, r=3.4, gap=9.4, on=RUST, off=CREAM_WARM)

    ry = yy - 78
    tracked(c, X0, ry, "WHY THIS MONTH ASKS FOR CARE", "CinzelSB", 6.4, RUST, 1.8)
    reasons = [
        ("1", "Savings energy tightens the belt", "The month stem Geng is Yang Metal — Savings energy for you: money, order and keeping the books. Metal helps your Water, so the intention is sound."),
        ("2", "The Dog rubs the Goat", "Xu (Dog) in this month’s branch rubs against the Goat (Wei) in your day and hour pillars — a Wei–Xu “rub” (xing). Old irritations and small frictions rise easily."),
        ("3", "Earth is already full", "Earth is the element you have most of (4 of 16). Adding another Earth month smothers the lantern — the month’s lift drops to 1 of 5, the lowest of your year."),
    ]
    ry -= 14
    for num, h, t in reasons:
        c.setFillColor(RUST); c.circle(X0 + 12, ry - 9, 11, stroke=0, fill=1)
        c.setFillColor(CREAM); c.setFont("PlayfairSB", 12.5)
        c.drawCentredString(X0 + 12, ry - 13.2, num)
        c.setFillColor(NAVY); c.setFont("PlayfairSB", 14.4)
        c.drawString(X0 + 32, ry - 6, h)
        ry2 = para(c, X0 + 32, ry - 12, t, "Jost", 8.6, INK, CW - 32, 12.2)
        ry = ry2 - 22

    # what to watch
    py = ry - 2
    card(c, X0, py - 106, CW, 106, fill=NAVY, stroke=GOLD, lw=0.8, r=7)
    tracked(c, X0 + 16, py - 20, "WHAT TO WATCH  ·  THE HABIT THIS MONTH INVITES", "CinzelSB", 6.0, GOLD, 1.7)
    c.setFillColor(CREAM); c.setFont("PlayfairSB", 18)
    c.drawString(X0 + 16, py - 44, "Too much thrift and worry")
    c.setFillColor(GOLD_LIGHT); c.setFont("Jost", 8.6)
    c.drawString(X0 + 16, py - 60, "Putting off even what you truly need.")
    c.setFillColor(CREAM); c.setFont("Jost", 8.6)
    c.drawString(X0 + 16, py - 80, "Try this:  Make two lists — will spend, won’t spend.   ·   Turn your worries into numbers on paper.")
    c.setFillColor(GOLD); c.setFont("Jost", 8.0)
    c.drawString(X0 + 16, py - 94, "This is not a month to fear. Keep it steady, and hold big decisions until 8 November, when Xin-Hai arrives.")

    # days to avoid
    gy = py - 106 - 22
    tracked(c, X0, gy, "DAYS TO STEP AROUND THIS MONTH", "CinzelSB", 6.4, RUST, 1.8)
    days = [
        ("WED 13 OCT", "乙丑", "Just research — don’t decide", "Chou (Ox) clashes with Wei (Goat) in your chart. Yi is Insight energy for you."),
        ("MON 25 OCT", "丁丑", "Only what you can do alone", "Chou clashes with Wei. Ding is Companion energy for you."),
        ("SAT 6 NOV", "己丑", "Eat well and rest", "Chou clashes with Wei. Ji is Output energy for you."),
    ]
    gap = 10
    dw = (CW - 2 * gap) / 3
    dy_top = gy - 14
    dh = max(124.0, dy_top - (BOT + 4))
    for i, (d, gz, h, why) in enumerate(days):
        dx = X0 + i * (dw + gap)
        card(c, dx, dy_top - dh, dw, dh, fill=CREAM, stroke=GOLD_LINE, lw=0.7, r=6)
        tracked(c, dx + 10, dy_top - 18, d, "CinzelSB", 6.0, RUST, 1.4)
        c.setFillColor(NAVY); c.setFont("CJK", 16)
        c.drawRightString(dx + dw - 10, dy_top - 22, gz)
        yh = para(c, dx + 10, dy_top - 28, h, "PlayfairSB", 11.0, NAVY, dw - 20, 13.0)
        para(c, dx + 10, yh - 4, why, "Jost", 7.6, MUTED, dw - 20, 10.4)
    b.end()


def p_month_guide(b: Book, page_title, idx_list, eyebrow="06  ·  MONTH BY MONTH"):
    c = b.c
    b.begin(eyebrow)
    y = title_block(c, eyebrow, page_title, None, 716)
    y -= 8
    gap = 9.0
    ch = (y - (BOT + 2) - gap * 3) / 4
    months = RAW["months"]
    MONTH_LONG = ["February 2027", "March 2027", "April 2027", "May 2027", "June 2027", "July 2027",
                  "August 2027", "September 2027", "October 2027", "November 2027", "December 2027", "January 2028"]
    MON_SHORT = ["4 Feb – 5 Mar 2027", "6 Mar – 4 Apr 2027", "5 Apr – 5 May 2027", "6 May – 5 Jun 2027",
                 "6 Jun – 6 Jul 2027", "7 Jul – 7 Aug 2027", "8 Aug – 7 Sep 2027", "8 Sep – 7 Oct 2027",
                 "8 Oct – 7 Nov 2027", "8 Nov – 6 Dec 2027", "7 Dec 2027 – 5 Jan 2028", "6 Jan – 3 Feb 2028"]
    TAGS = {5: "PEAK MONTH", 4: "STRONG MONTH", 3: "STEADY MONTH", 2: "HOLD MONTH", 1: "REST · BE CAREFUL"}
    TAGCOL = {5: GOLD, 4: GOLD_DARK, 3: GOLD_DARK, 2: MUTED, 1: RUST}
    seen = {}
    for i, m in enumerate(months):
        ss = m["ss"]
        rest = m["v"] <= 2
        k = seen.get(ss, 0); seen[ss] = k + 1
        idx_line = 2 if rest else min(k, 1)
        if i not in idx_list:
            continue
        pos = idx_list.index(i)
        ytop = y - pos * (ch + gap)
        fill = NAVY if i == 1 else CREAM
        stroke = GOLD if i == 1 else GOLD_LINE
        card(c, X0, ytop - ch, CW, ch, fill=fill, stroke=stroke, lw=0.8, r=7)
        tc_cream = CREAM if i == 1 else NAVY
        tc_gold = GOLD if i == 1 else GOLD_DARK
        tc_muted = GOLD_LIGHT if i == 1 else MUTED
        # left column
        lw_ = 178
        tracked(c, X0 + 14, ytop - 17, TAGS[m["v"]], "CinzelSB", 5.8, TAGCOL[m["v"]], 1.6)
        c.setFillColor(tc_cream); c.setFont("PlayfairSB", 19.5)
        c.drawString(X0 + 14, ytop - 40, MONTH_LONG[i])
        c.setFillColor(tc_muted); c.setFont("Jost", 7.8)
        c.drawString(X0 + 14, ytop - 54, MON_SHORT[i])
        c.setFillColor(tc_gold); c.setFont("CJK", 22)
        c.drawString(X0 + 14, ytop - 84, m["gz"])
        en_ss = SS_EN[ss]
        c.setFillColor(tc_cream); c.setFont("CinzelSB", 6.4)
        tracked(c, X0 + 62, ytop - 70, f"{en_ss.upper()}", "CinzelSB", 6.4, tc_cream, 1.3)
        c.setFillColor(tc_muted); c.setFont("Jost", 6.8)
        reltxt = {"pair": "six-harmony with your Goat", "trine": "wood frame with your Goat", "clash": "clash with your Goat", "rub": "rub with your Goat"}.get(m["r"], "no clash with your Goat")
        c.drawString(X0 + 62, ytop - 81, reltxt)
        # dots
        dot_meter(c, X0 + 14, ytop - ch + 18, m["v"], r=2.7, gap=7.6, on=GOLD if i == 1 else GOLD_DARK, off=NAVY_MID if i == 1 else CREAM_WARM)
        c.setFillColor(tc_muted); c.setFont("Jost", 6.5)
        c.drawString(X0 + 14 + 5 * 7.6 + 2, ytop - ch + 16, f"{m['v']} / 5")

        # right column
        tx = X0 + lw_ + 8
        tw = CW - lw_ - 22
        c.setFillColor(tc_gold); c.setFont("CinzelSB", 5.8)
        tracked(c, tx, ytop - 17, "FLOW", "CinzelSB", 5.8, tc_gold, 1.5)
        yy = para(c, tx, ytop - 22, NY["NYF"][ss][idx_line], "Jost", 8.5, CREAM if i == 1 else INK, tw, 11.8)
        # try line
        yy -= 6
        c.setStrokeColor(GOLD_LINE if i != 1 else GOLD_DARK); c.setLineWidth(0.4)
        c.line(tx, yy + 3, X1 - 14, yy + 3)
        c.setFillColor(tc_gold); c.setFont("CinzelSB", 5.6)
        tracked(c, tx, yy - 8, "TRY THIS", "CinzelSB", 5.6, tc_gold, 1.4)
        c.setFillColor(CREAM if i == 1 else INK); c.setFont("Jost", 8.2)
        c.drawString(tx + 46, yy - 8, NY["NYD"][ss][0])
    b.end()


def p17_seasons(b: Book):
    c = b.c
    b.begin("07  ·  THE FOUR SEASONS")
    y = title_block(c, "07  ·  THE FOUR SEASONS", "How to spend each season of 2027",
                    "Each season has its own element and its own share of your year’s strength. Here is how yours run.", 716)
    y -= 10
    seasons = [
        ("SPRING", "FEB – APR", "A spring that throws the door open", "Bring out what you’ve put off in February.",
         "Season of Wood. For you it brings Support — learning and help.", "Finish a qualification or course you have been studying for.", 2, 5),
        ("SUMMER", "MAY – JUL", "A summer that grows with your sweat", "Look back once a month at what you started.",
         "Season of Fire. For you it brings Companion energy — your own will and your own people.", "Begin something under your own name now.", 1, 3),
        ("FALL", "AUG – OCT", "A fall to protect what you have", "Finish what you’re doing before anything new.",
         "Season of Metal. For you it brings Wealth energy — money, results and order.", "Leave big purchases for the next season.", 0, 2),
        ("WINTER", "NOV – JAN", "A winter that opens next year early", "Start one thing you plan to do in 2028.",
         "Season of Water. For you it brings Status energy — position, promises and recognition.", "Submit applications and sign contracts this season.", 2, 4),
    ]
    gap = 12
    cw2 = (CW - gap) / 2
    chh = 240.0
    for i, (name, rng, head, line, el, try_, lv, avg) in enumerate(seasons):
        col = i % 2; row = i // 2
        x = X0 + col * (cw2 + gap)
        ytop = y - row * (chh + gap)
        dark = i in (3,)
        fill = NAVY if dark else (CREAM if i % 3 else CREAM_DEEP)
        stroke = GOLD if dark else GOLD_LINE
        card(c, x, ytop - chh, cw2, chh, fill=fill, stroke=stroke, lw=0.8, r=7)
        tc_g = GOLD if dark else GOLD_DARK
        tc_n = CREAM if dark else NAVY
        tc_i = CREAM if dark else INK
        tc_m = GOLD_LIGHT if dark else MUTED
        tracked(c, x + 14, ytop - 20, f"{name}  ·  {rng}", "CinzelSB", 6.4, tc_g, 1.8)
        # average dots
        dot_meter(c, x + cw2 - 60, ytop - 18, avg, r=2.9, gap=8.2, on=GOLD if dark else GOLD_DARK, off=NAVY_MID if dark else CREAM_WARM)
        c.setFillColor(tc_m); c.setFont("Jost", 6.5)
        c.drawRightString(x + cw2 - 14, ytop - 30, f"average lift {avg} of 5")
        c.setFillColor(tc_n); c.setFont("PlayfairSB", 17.5)
        para(c, x + 14, ytop - 36, head, "PlayfairSB", 17.5, tc_n, cw2 - 28, 20.5)
        c.setFillColor(tc_m); c.setFont("CormMI", 11.5)
        c.drawString(x + 14, ytop - 90, line)
        c.setFillColor(tc_i); c.setFont("Jost", 8.4)
        para(c, x + 14, ytop - 100, el, "Jost", 8.4, tc_i, cw2 - 28, 11.8)
        hline(c, x + 14, x + cw2 - 14, ytop - 134, GOLD_LINE if not dark else GOLD_DARK, 0.5)
        tracked(c, x + 14, ytop - 150, "TRY THIS", "CinzelSB", 5.6, tc_g, 1.4)
        c.setFillColor(tc_i); c.setFont("Jost", 8.4)
        para(c, x + 14, ytop - 154, try_, "Jost", 8.4, tc_i, cw2 - 28, 11.8)
        c.setFillColor(tc_m); c.setFont("Jost", 6.8)
        c.drawString(x + 14, ytop - chh + 14, ["Months: February, March, April", "Months: May, June, July", "Months: August, September, October", "Months: November, December, January 2028"][i])

    ny = y - 2 * chh - gap - 12
    card(c, X0, ny - 62, CW, 62, fill=CREAM_DEEP, stroke=GOLD_LINE, lw=0.6, r=5)
    tracked(c, X0 + 12, ny - 16, "THE SEASONAL TURN OF YOUR YEAR", "CinzelSB", 5.6, GOLD_DARK, 1.4)
    para(c, X0 + 12, ny - 20, "Spring opens (3.7) · Summer steadies (3.0) · Fall is the quiet stretch (1.7) · Winter returns strong (4.0, the best of the four) — use November and December for the moves you held back.", "Jost", 8.4, INK, CW - 24, 11.4)
    b.end()


def p18_luck(b: Book):
    c = b.c
    b.begin("08  ·  TEN-YEAR LUCK CYCLES")
    y = title_block(c, "08  ·  TEN-YEAR LUCK CYCLES", "Your ten-year luck cycles",
                    "Each pillar lasts about ten years and colours a long chapter of life. A male born in a yin year runs the cycle backward from the month pillar Gui-Wei.", 716)
    y -= 10
    luck = [
        ("3 – 12", "1998 – 2007", "壬午", "Ren-Wu", "Status", "Horse pairs with Goat", "Childhood under a steady hand: structure, expectations and recognition."),
        ("13 – 22", "2008 – 2017", "辛巳", "Xin-Si", "Venture", "—", "Curiosity, movement and an early sense of what money and freedom feel like."),
        ("23 – 32", "2018 – 2027", "庚辰", "Geng-Chen", "Savings", "—", "Your current chapter: discipline, money habits and building a base."),
        ("33 – 42", "2028 – 2037", "己卯", "Ji-Mao", "Output", "Rabbit joins Goat → wood frame", "A decade to make and show your own work — the next chapter opens in 2028."),
        ("43 – 52", "2038 – 2047", "戊寅", "Wu-Yin", "Expression", "—", "Saying things your own way; teaching, writing, presenting."),
        ("53 – 62", "2048 – 2057", "丁丑", "Ding-Chou", "Companion", "Ox clashes with Goat", "A steadier chapter at your own pace, with one strong clash to manage."),
        ("63 – 72", "2058 – 2067", "丙子", "Bing-Zi", "Rival", "—", "Competition and nerve; water rises, so rest matters."),
        ("73 – 82", "2068 – 2077", "乙亥", "Yi-Hai", "Insight", "Pig joins Goat → wood frame", "Reflection and quiet depth; a gentle close to the cycle."),
    ]
    rowh = 56.0
    for i, (age, yrs, gz, rom, god, rel, note) in enumerate(luck):
        ytop = y - i * (rowh + 4)
        cur = i == 2
        nxt = i == 3
        fill = NAVY if cur else (CREAM_DEEP if nxt else CREAM)
        stroke = GOLD if cur else (GOLD_DARK if nxt else GOLD_LINE)
        card(c, X0, ytop - rowh, CW, rowh, fill=fill, stroke=stroke, lw=0.9 if (cur or nxt) else 0.6, r=5)
        tc_n = CREAM if cur else NAVY
        tc_g = GOLD if cur else GOLD_DARK
        tc_i = CREAM if cur else INK
        tc_m = GOLD_LIGHT if cur else MUTED
        # age + years
        c.setFillColor(tc_n); c.setFont("PlayfairSB", 14.5)
        c.drawString(X0 + 12, ytop - 22, f"age {age}")
        c.setFillColor(tc_m); c.setFont("Jost", 7.0)
        c.drawString(X0 + 12, ytop - 35, yrs)
        # pillar hanja
        c.setFillColor(tc_g); c.setFont("CJK", 21)
        c.drawString(X0 + 108, ytop - 32, gz)
        c.setFillColor(tc_m); c.setFont("Cinzel", 6.2)
        tracked(c, X0 + 152, ytop - 24, rom.upper(), "Cinzel", 6.0, tc_m, 1.2)
        c.setFillColor(tc_i); c.setFont("CinzelSB", 6.2)
        tracked(c, X0 + 152, ytop - 37, god.upper(), "CinzelSB", 6.0, tc_i, 1.2)
        # relation + note
        c.setFillColor(tc_m); c.setFont("Jost", 6.8)
        c.drawString(X0 + 236, ytop - 18, rel)
        c.setFillColor(tc_i); c.setFont("Jost", 8.1)
        para(c, X0 + 236, ytop - 23, note, "Jost", 8.1, tc_i, CW - 250, 10.6)
        if cur:
            pill(c, X1 - 52, ytop - 20, "NOW", fill=GOLD, txt=NAVY, size=5.0, tracking=1.3, padx=6, h=12)
        if nxt:
            pill(c, X1 - 54, ytop - 20, "NEXT", fill=GOLD_DARK, txt=CREAM, size=5.0, tracking=1.3, padx=6, h=12)

    ny = y - 8 * (rowh + 4) - 6
    card(c, X0, ny - 46, CW, 46, fill=CREAM_DEEP, stroke=GOLD_LINE, lw=0.6, r=5)
    tracked(c, X0 + 12, ny - 15, "A NOTE ON READING LUCK CYCLES", "CinzelSB", 5.6, GOLD_DARK, 1.4)
    para(c, X0 + 12, ny - 19, "A luck pillar is a lens, not a script: it shows what the decade makes easier, and the choices still remain yours. The exact start ages come from the distance to the next solar term (3 years at birth for this chart).", "Jost", 8.0, INK, CW - 24, 11.0)
    b.end()


def p19_method(b: Book):
    c = b.c
    b.begin("09  ·  HOW THIS READING WAS MADE")
    y = title_block(c, "09  ·  HOW THIS READING WAS MADE", "How this reading was made",
                    "The engine, the data and the choices behind your report — so you can check every line.", 716)
    y -= 8
    colw = (CW - 14) / 2
    # left: method
    card(c, X0, y - 232, colw, 232, fill=CREAM, stroke=GOLD_LINE, lw=0.7, r=6)
    tracked(c, X0 + 14, y - 18, "THE METHOD", "CinzelSB", 6.2, GOLD_DARK, 1.8)
    bullets = [
        ("Solar-term calendar", "Months are cut at the 24 solar terms, not at the 1st of each month. The times come from the Korea Astronomy and Space Science Institute’s table (1920–2100)."),
        ("The year starts at Start of Spring", "Around 4 February — not 1 January."),
        ("True solar time", "Your clock time is shifted to your birth city’s longitude (Seoul: −32 minutes). New York, Tokyo and 70+ cities are supported."),
        ("Deterministic engine", "The same birth data always gives the same pillars — no random draws."),
    ]
    yy = y - 32
    for h, t in bullets:
        c.setFillColor(GOLD_DARK); c.circle(X0 + 18, yy - 3, 2.0, stroke=0, fill=1)
        c.setFillColor(NAVY); c.setFont("CinzelSB", 6.4)
        tracked(c, X0 + 26, yy - 5, h.upper(), "CinzelSB", 6.2, NAVY, 1.2)
        yy = para(c, X0 + 14, yy - 10, t, "Jost", 7.8, INK, colw - 28, 10.4) - 12

    # right: birth data + result
    xx = X0 + colw + 14
    card(c, xx, y - 232, colw, 232, fill=NAVY, stroke=GOLD, lw=0.8, r=6)
    tracked(c, xx + 14, y - 18, "WHAT WAS COMPUTED FOR ALEX", "CinzelSB", 6.2, GOLD, 1.8)
    c.setFillColor(CREAM); c.setFont("Jost", 8.2)
    rows = [
        ("Birth data", "15 Jul 1995 · 2:30 PM KST · Seoul"),
        ("True solar time", "1:58 PM (Seoul −32 min)"),
        ("Year pillar", "乙亥  Yi-Hai  (Yin Wood / Pig)"),
        ("Month pillar", "癸未  Gui-Wei  (Yin Water / Goat)"),
        ("Day pillar", "丁未  Ding-Wei  (Yin Fire / Goat)"),
        ("Hour pillar", "丁未  Ding-Wei  (Yin Fire / Goat)"),
        ("Day Master", "丁 Ding — Yin Fire (The Lantern)"),
        ("Balance", "51% supporting · 49% expressing"),
        ("Helpful element", "Water  ·  alongside Metal"),
        ("2027", "丁未 Fire Goat — Companion energy"),
        ("Best / care month", "March 2027  /  October 2027"),
    ]
    ry = y - 36
    for k, v in rows:
        c.setFillColor(GOLD_LIGHT); c.setFont("CinzelSB", 5.2)
        tracked(c, xx + 14, ry, k.upper(), "CinzelSB", 5.2, GOLD_LIGHT, 1.1)
        c.setFillColor(CREAM); c.setFont("Jost", 7.9)
        c.drawString(xx + 110, ry, v)
        ry -= 16.5

    # editions
    ey = y - 246
    tracked(c, X0, ey, "EDITIONS", "CinzelSB", 6.4, GOLD_DARK, 1.9)
    ed = [
        ("$9.99", "2027 Fire Goat Forecast", "The year ahead: your 2027 overview, 12 months, best month, good days."),
        ("$19.99", "Full Lifetime BaZi Reading", "Your whole chart: Day Master, structure, 10-year luck cycles, 2027."),
        ("$34.99", "Love + Wealth + 2027 Bundle", "Everything in the Lifetime reading plus the Love and Wealth deep-dives."),
    ]
    ew = (CW - 14) / 3
    for i, (price, name, what) in enumerate(ed):
        ex = X0 + i * (ew + 7)
        dark = i == 1
        card(c, ex, ey - 118, ew, 104, fill=NAVY if dark else CREAM_DEEP, stroke=GOLD if dark else GOLD_LINE, lw=0.8, r=6)
        c.setFillColor(GOLD if dark else GOLD_DARK); c.setFont("CinzelB", 15)
        c.drawString(ex + 10, ey - 26, price)
        c.setFillColor(CREAM if dark else NAVY); c.setFont("PlayfairSB", 11.0)
        para(c, ex + 10, ey - 32, name, "PlayfairSB", 11.0, CREAM if dark else NAVY, ew - 20, 13.0)
        para(c, ex + 10, ey - 64, what, "Jost", 7.4, GOLD_LIGHT if dark else INK, ew - 20, 9.9)

    # how it works
    hy = ey - 132
    tracked(c, X0, hy, "HOW IT WORKS", "CinzelSB", 6.4, GOLD_DARK, 1.9)
    steps = [("1", "Order", "Choose an edition and add your birth details (date, time, city, gender) in the personalisation box."),
             ("2", "We compute", "The chart is calculated from the solar-term calendar and your birth city."),
             ("3", "We write", "Your reading is drafted from the chart with AI assistance and reviewed by a person."),
             ("4", "You receive", "A print-ready PDF in your Etsy messages and Downloads — within 24 hours.")]
    sw_ = CW / 4
    for i, (n, h, t) in enumerate(steps):
        sx = X0 + i * sw_
        c.setFillColor(NAVY); c.circle(sx + 10, hy - 26, 9, stroke=0, fill=1)
        c.setFillColor(GOLD_LIGHT); c.setFont("PlayfairSB", 10.5)
        c.drawCentredString(sx + 10, hy - 29.5, n)
        c.setFillColor(NAVY); c.setFont("PlayfairSB", 11.5)
        c.drawString(sx + 24, hy - 28, h)
        para(c, sx, hy - 44, t, "Jost", 7.2, INK, sw_ - 10, 9.6)

    # AI note
    ay = hy - 100
    card(c, X0, ay - 56, CW, 56, fill=CREAM, stroke=GOLD_LINE, lw=0.6, r=5)
    tracked(c, X0 + 12, ay - 14, "AI DISCLOSURE & DISCLAIMER", "CinzelSB", 5.6, GOLD_DARK, 1.4)
    c.setFillColor(INK); c.setFont("Jost", 7.4)
    c.drawString(X0 + 12, ay - 27, "This reading is created with AI tools from your birth chart and reviewed and typeset by a person. It is for reflection and enjoyment,")
    c.drawString(X0 + 12, ay - 38, "not medical, legal or financial advice. Saju describes tendencies and timing — it does not guarantee outcomes.")
    b.end()


def p20_closing(b: Book):
    c = b.c
    b.n += 1
    b.bg_navy()
    # medallion faint
    r = 46
    cx, cy = W / 2, H - 168
    c.saveState()
    p = c.beginPath(); p.circle(cx, cy, r); c.clipPath(p, stroke=0, fill=0)
    c.drawImage(ImageReader(str(ART / "medallion_08_goat_hi.jpg")), cx - r, cy - r, 2 * r, 2 * r)
    c.restoreState()
    c.setStrokeColor(GOLD); c.setLineWidth(0.9); c.circle(cx, cy, r + 3, stroke=1, fill=0)

    c.setFillColor(GOLD_LIGHT); c.setFont("PlayfairSB", 34)
    c.drawCentredString(W / 2, H - 300, "May your year")
    c.drawCentredString(W / 2, H - 342, "be a bright one.")
    hline(c, W / 2 - 70, W / 2 + 70, H - 362, GOLD, 0.5)
    diamond(c, W / 2, H - 362, 2.8, GOLD)
    c.setFillColor(CREAM); c.setFont("CormMI", 14)
    c.drawCentredString(W / 2, H - 400, "Prepared for Alex  ·  Sample edition  ·  2027 Fire Goat")

    # disclaimer block
    box_w = 396
    bx = (W - box_w) / 2
    by = H - 560
    card(c, bx, by, box_w, 94, fill=NAVY_SOFT, stroke=GOLD_DARK, lw=0.6, r=6)
    c.setFillColor(GOLD); c.setFont("CinzelSB", 6.4)
    tracked(c, W / 2, by + 74, "A NOTE ON HOW TO READ THIS", "CinzelSB", 6.2, GOLD, 1.8, align="center")
    para(c, bx + 22, by + 62,
         "This reading is for reflection and enjoyment. It is not medical, legal or financial advice, and it does not promise outcomes. "
         "The chart was computed from your birth data with Paljagyeol’s solar-term engine; the text was drafted with AI assistance and reviewed and typeset by a person.",
         "Jost", 8.0, CREAM, box_w - 44, 11.2, align="center")

    tracked(c, W / 2, 54, "KOREAN SAJU READING  ·  2027 YEAR OF THE FIRE GOAT  ·  FOUR PILLARS OF DESTINY", "Cinzel", 5.6, GOLD, 1.6, align="center")
    b.c.showPage()


def main():
    b = Book(OUT)
    p01_cover(b)
    p02_welcome(b)
    p03_four_pillars(b)
    p04_elements(b)
    p05_daymaster(b)
    p06_ten_daymasters(b)
    p07_structure(b)
    p08_year(b)
    p09_glance(b)
    p10_five_areas(b)
    p11_rhythm(b)
    p12_march(b)
    p13_october(b)
    p_month_guide(b, "The twelve months · February to May", [0, 1, 2, 3])
    p_month_guide(b, "The twelve months · June to September", [4, 5, 6, 7])
    p_month_guide(b, "The twelve months · October to January 2028", [8, 9, 10, 11])
    p17_seasons(b)
    p18_luck(b)
    p19_method(b)
    p20_closing(b)
    b.c.save()
    print("pages:", b.n, "->", OUT)


if __name__ == "__main__":
    main()

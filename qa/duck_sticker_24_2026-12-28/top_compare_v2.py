# -*- coding: utf-8 -*-
"""top_compare_v2.png — OUR 01 vs 11 similar LINE/Kakao duck stickers (4x3 grid, 500x457 tiles).

New in v2 (Claude/Muse review 2026-12-28): add 38647642 (ジト目アヒル, #1 most similar),
Kakao 더럽오리 (Google Lens match), 17250710 귀여운 웃긴 오리 (Google Lens, "어쩌라고?").
"""
from PIL import Image, ImageDraw, ImageFont

ROOT = '/workspace/work/side-biz-duck-24'
SIM = f'{ROOT}/similarity'
F_LABEL = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'

TW, TH = 500, 457
IMG_H = 400
COLS, ROWS = 4, 3
BG = (235, 237, 242)
INK = (20, 20, 25)

# (kind, file, label)
TILES = [
    ('ours', f'{ROOT}/ogq/01.png', 'OUR 01 · 어쩔'),
    ('img', f'{SIM}/38647642.png', '38647642 · ジト目アヒル 24個セット (1순위)'),
    ('img', f'{SIM}/17250710.png', '17250710 · 귀여운 웃긴 오리 (Google Lens)'),
    ('kakao', f'{SIM}/kakao_derub_duck.png', '카카오 더럽오리 (Google Lens)'),
    ('img', f'{SIM}/38969565.png', '38969565 · 口の悪いアヒル (3순위)'),
    ('img', f'{SIM}/39023530.png', '39023530 · ゆるラフ白アヒルの日常 (2순위)'),
    ('img', f'{SIM}/38929389.png', '38929389 · シュールなアヒル'),
    ('img', f'{SIM}/26134084.png', '26134084 · 眉ぴよちゃん (公式)'),
    ('img', f'{SIM}/30114675.png', '30114675 · ひねくれたアヒル'),
    ('img', f'{SIM}/38961351.png', '38961351 · オリドク 毎日リアクション24'),
    ('img', f'{SIM}/39024510.png', '39024510 · 真顔の白いアヒル'),
    ('img', f'{SIM}/38915519.png', '38915519'),
]


def fit(im, bw, bh):
    r = min(bw / im.width, bh / im.height)
    return im.resize((max(1, int(round(im.width * r))), max(1, int(round(im.height * r)))), Image.LANCZOS)


def main():
    W, H = COLS * TW, ROWS * TH
    sheet = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(sheet)
    for idx, (kind, path, label) in enumerate(TILES):
        cx, cy = (idx % COLS) * TW, (idx // COLS) * TH
        box_w, box_h = TW - 40, IMG_H - 16
        if kind == 'ours':
            tile = Image.new('RGBA', (TW, IMG_H), (255, 255, 255, 255))
            im = Image.open(path).convert('RGBA')
            im = fit(im, box_w, box_h)
            tile.alpha_composite(im, ((TW - im.width) // 2, (IMG_H - im.height) // 2))
            sheet.paste(tile.convert('RGB'), (cx, cy))
        elif kind == 'kakao':
            im = Image.open(path).convert('RGB').crop((0, 0, 333, 263)).convert('RGBA')
            box = Image.new('RGBA', (TW, IMG_H), (255, 255, 255, 255))
            im = fit(im, box_w, box_h)
            box.alpha_composite(im, ((TW - im.width) // 2, (IMG_H - im.height) // 2))
            sheet.paste(box.convert('RGB'), (cx, cy))
        else:
            im = Image.open(path).convert('RGBA')
            im = fit(im, box_w, box_h)
            box = Image.new('RGBA', (TW, IMG_H), (255, 255, 255, 0))
            # keep the candidate's own (grey) backdrop so sticker edges are visible
            box.alpha_composite(im, ((TW - im.width) // 2, (IMG_H - im.height) // 2))
            sheet.paste(box.convert('RGB'), (cx, cy), box)
        size = 24
        while size > 12:
            f = ImageFont.truetype(F_LABEL, size)
            if d.textlength(label, font=f) <= TW - 20:
                break
            size -= 1
        f = ImageFont.truetype(F_LABEL, size)
        d.text((cx + 10, cy + IMG_H + (TH - IMG_H - size) // 2 - 2), label, font=f, fill=INK)
    out = f'{SIM}/top_compare_v2.png'
    sheet.save(out, optimize=True)
    print('saved', out, sheet.size)


if __name__ == '__main__':
    main()

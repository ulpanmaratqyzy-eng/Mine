"""BOLD / 'дерзкий' style for Aqua Alba: acid yellow + black + red, huge type, TikTok captions."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import gfx
from gfx import font, tw, fit, canvas, reg, check_safe, F_BLACK, F_XBI, F_XB, F_B, W, H
from PIL import Image, ImageDraw, ImageFilter

Y = (255, 228, 0)
BK = (14, 14, 14)
RD = (240, 30, 40)
WH = (255, 255, 255)
WA_PHONE = '+7 702 598 40 42'
CALL_PHONE = '+7 777 360 06 05'


def _rot_paste(img, layer, cx, cy, deg):
    r = layer.rotate(deg, resample=Image.BICUBIC, expand=True)
    img.alpha_composite(r, (int(cx - r.width / 2), int(cy - r.height / 2)))
    return (cx - r.width / 2, cy - r.height / 2, cx + r.width / 2, cy + r.height / 2)


def stroke_text(d, xy, s, f, fill, sw=10, sc=BK, anchor='mm'):
    d.text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=sw, stroke_fill=sc)


def caption(img, spec, y=860, size=96, max_w=900, rot=0, name='cap'):
    """TikTok style: UPPERCASE white with thick black stroke; *word* = black on yellow box."""
    words = []
    hl = False
    for tok in spec.split(' '):
        h = hl or tok.startswith('*')
        if tok.startswith('*'): hl = True
        words.append((tok.replace('*', '').upper(), h))
        if tok.endswith('*'): hl = False
    merged = []
    for w_, h in words:
        if h and merged and merged[-1][1]:
            merged[-1] = (merged[-1][0] + ' ' + w_, True)
        else:
            merged.append((w_, h))
    words = merged
    while True:
        f = font(F_BLACK, size)
        sp = tw(f, ' ') + 6
        lines, cur, cw = [], [], 0
        for w_, h in words:
            ww = tw(f, w_) + (36 if h else 0)
            if cur and cw + sp + ww > max_w:
                lines.append(cur); cur, cw = [], 0
            cur.append((w_, h, ww)); cw += (sp if cw else 0) + ww
        if cur: lines.append(cur)
        if max(sum(x[2] for x in l) + sp * (len(l) - 1) for l in lines) <= max_w and len(lines) <= 4:
            break
        size -= 4
    lh = int(size * 1.22)
    lay = Image.new('RGBA', (W, lh * len(lines) + 60), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for i, l in enumerate(lines):
        lw = sum(x[2] for x in l) + sp * (len(l) - 1)
        x = (W - lw) / 2
        cy = 30 + lh * i + lh / 2
        for w_, h, ww in l:
            if h:
                box = Image.new('RGBA', (int(ww) + 8, int(size * 1.15)), Y + (255,))
                bl = box.rotate(-2.5, resample=Image.BICUBIC, expand=True)
                lay.alpha_composite(bl, (int(x - 4), int(cy - bl.height / 2)))
                d.text((x + ww / 2, cy + 4), w_, font=f, fill=BK, anchor='mm')
            else:
                stroke_text(d, (x + ww / 2, cy + 4), w_, f, WH, sw=max(6, size // 10))
            x += ww + sp
    b = _rot_paste(img, lay, W / 2, y + lay.height / 2, rot)
    mw = max(sum(x[2] for x in l) + sp * (len(l) - 1) for l in lines)
    reg(name, (W / 2 - mw / 2, b[1] + 20, W / 2 + mw / 2, b[3] - 20))
    return y + lay.height


def sticker(img, s, cy, bg=Y, fg=BK, size=58, rot=-3, cx=W / 2, pad=40):
    f = fit(s, F_BLACK, 860, size)
    w = tw(f, s) + pad * 2
    h = int(size * 1.6)
    lay = Image.new('RGBA', (w + 40, h + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rectangle([20 + 8, 20 + 10, 20 + w + 8, 20 + h + 10], fill=BK)
    d.rectangle([20, 20, 20 + w, 20 + h], fill=bg)
    d.text((20 + w / 2, 20 + h / 2 + 3), s, font=f, fill=fg, anchor='mm')
    b = _rot_paste(img, lay, cx, cy, rot)
    reg('sticker:' + s[:10], (b[0] + 20, b[1] + 20, b[2] - 20, b[3] - 20))
    return b[3]


def stamp(img, s1, s2, cx, cy, rot=-14, col=RD, size=110):
    f1 = font(F_BLACK, size); f2 = font(F_BLACK, int(size * .34))
    w = max(tw(f1, s1), tw(f2, s2)) + 70
    h = int(size * 1.75)
    lay = Image.new('RGBA', (w + 20, h + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle([10, 10, 10 + w, 10 + h], 18, outline=col, width=12)
    d.text((10 + w / 2, 10 + h * .40), s1, font=f1, fill=col, anchor='mm')
    d.text((10 + w / 2, 10 + h * .80), s2, font=f2, fill=col, anchor='mm')
    b = _rot_paste(img, lay, cx, cy, rot)
    reg('stamp', b)


def bug(img, y=262):
    """Small brand bug: black bar, yellow text."""
    s = 'AQUA ALBA • МАНКЕНТ'
    f = font(F_BLACK, 32)
    w = tw(f, s) + 60
    x0 = (W - w) // 2
    d = ImageDraw.Draw(img)
    d.rectangle([x0, y, x0 + w, y + 62], fill=BK)
    d.rectangle([x0, y + 62, x0 + w, y + 68], fill=Y)
    d.text((W / 2, y + 33), s, font=f, fill=Y, anchor='mm')
    reg('bug', (x0, y, x0 + w, y + 68))


def shade(img, a=150):
    """Top/bottom dark gradient to hide source captions and lift white captions."""
    g = Image.new('RGBA', img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(g)
    for y in range(0, 620):
        d.line([(0, y), (W, y)], fill=(0, 0, 0, int(170 * (1 - y / 620) ** 1.3)))
    for y in range(1240, H):
        t = (y - 1240) / (H - 1240)
        d.line([(0, y), (W, y)], fill=(0, 0, 0, int(215 * min(1, t * 1.7) ** 1.1)))
    img.alpha_composite(g)


# ------------------------------------------------------------- full-screen cards

def _stripes(img, col, alpha=28, step=90):
    g = Image.new('RGBA', img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(g)
    for x in range(-H, W + H, step):
        d.line([(x, 0), (x + H, H)], fill=col + (alpha,), width=26)
    img.alpha_composite(g)


def card(lines, bg=Y, fg=BK, rot=-4, footer=True, stripes=True, cy=880):
    """lines: list of (text, size, color or None, hl) -> full-screen opaque card image.
    hl=True draws the line as inverted (bg text on fg bar)."""
    img = Image.new('RGBA', (W, H), bg + (255,))
    if stripes:
        _stripes(img, BK if bg != BK else Y, alpha=16 if bg != BK else 22)
    rows = []
    for t, size, col, hl in lines:
        f = fit(t, F_BLACK, 880 if not hl else 820, size, 30)
        rows.append((t, f, col or fg, hl))
    hs = [int(f.size * (1.35 if hl else 1.12)) for _, f, _, hl in rows]
    total = sum(hs)
    lay = Image.new('RGBA', (W, total + 80), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    y = 40
    for (t, f, col, hl), hh in zip(rows, hs):
        if hl:
            w = tw(f, t) + 70
            d.rectangle([(W - w) / 2, y + 6, (W + w) / 2, y + hh - 6], fill=fg)
            d.text((W / 2, y + hh / 2 + 3), t, font=f, fill=bg if col == fg else col, anchor='mm')
        else:
            d.text((W / 2, y + hh / 2), t, font=f, fill=col, anchor='mm')
        y += hh
    b = _rot_paste(img, lay, W / 2, cy, rot)
    reg('card', (max(b[0], 90), b[1] + 30, min(b[2], 990), b[3] - 30))
    if footer:
        f = font(F_BLACK, 34)
        s = 'AQUA ALBA • МАНКЕНТ ШИПАЖАЙЫ'
        ImageDraw.Draw(img).text((W / 2, 1420), s, font=f, fill=fg, anchor='mm')
        reg('footer', (W / 2 - tw(f, s) / 2, 1400, W / 2 + tw(f, s) / 2, 1440))
    return img


def end_card(lang='kz'):
    img = Image.new('RGBA', (W, H), Y + (255,))
    _stripes(img, BK, alpha=14)
    d = ImageDraw.Draw(img)
    l1, l2 = ('ОЙЛАНБА —', 'ЖАЗ!') if lang == 'kz' else ('НЕ ДУМАЙ —', 'ПИШИ!')
    lay = Image.new('RGBA', (W, 400), (0, 0, 0, 0))
    dl = ImageDraw.Draw(lay)
    dl.text((W / 2, 95), l1, font=fit(l1, F_BLACK, 860, 120), fill=BK, anchor='mm')
    dl.text((W / 2, 270), l2, font=font(F_BLACK, 210), fill=RD, anchor='mm', stroke_width=8, stroke_fill=BK)
    _rot_paste(img, lay, W / 2, 470, -4)
    reg('end-title', (100, 280, 980, 660))
    # offer block
    x0, x1, y0 = 100, 980, 700
    d.rectangle([x0 + 10, y0 + 12, x1 + 10, y0 + 392], fill=RD)
    d.rectangle([x0, y0, x1, y0 + 380], fill=BK)
    top = '25% ЖЕҢІЛДІК • 1 АДАМҒА' if lang == 'kz' else 'СКИДКА 25% • НА 1 ЧЕЛОВЕКА'
    d.text((W / 2, y0 + 60), top, font=fit(top, F_BLACK, 800, 46), fill=Y, anchor='mm')
    r = [('5 КҮН' if lang == 'kz' else '5 ДНЕЙ', '90 000 ₸'), ('7 КҮН' if lang == 'kz' else '7 ДНЕЙ', '126 000 ₸')]
    for i, (a, b) in enumerate(r):
        yy = y0 + 160 + i * 110
        d.text((x0 + 50, yy), a, font=font(F_BLACK, 64), fill=WH, anchor='lm')
        d.text((x1 - 50, yy), b, font=font(F_BLACK, 76), fill=Y, anchor='rm')
    d.line([(x0 + 50, y0 + 215), (x1 - 50, y0 + 215)], fill=(80, 80, 80), width=3)
    incl = 'ЕМ • ТАМАҚ • ОРЫН • КИНО — БӘРІ ІШІНДЕ' if lang == 'kz' else 'ЛЕЧЕНИЕ • ПИТАНИЕ • КИНО — ВСЁ ВКЛЮЧЕНО'
    d.text((W / 2, y0 + 340), incl, font=fit(incl, F_BLACK, 820, 34), fill=WH, anchor='mm')
    reg('end-offer', (x0, y0, x1 + 10, y0 + 392))
    # phone bar
    yb = 1140
    d.rectangle([90, yb, 990, yb + 150], fill=(37, 211, 102))
    d.rectangle([90, yb + 150, 990, yb + 160], fill=BK)
    wa = 'WHATSAPP' if lang == 'kz' else 'WHATSAPP'
    d.text((W / 2, yb + 42), wa, font=font(F_BLACK, 38), fill=BK, anchor='mm')
    d.text((W / 2, yb + 102), WA_PHONE, font=font(F_BLACK, 70), fill=WH, anchor='mm', stroke_width=4, stroke_fill=BK)
    call = ('ҚОҢЫРАУ: ' if lang == 'kz' else 'ЗВОНОК: ') + CALL_PHONE
    d.text((W / 2, yb + 220), call, font=font(F_BLACK, 44), fill=BK, anchor='mm')
    sub = 'БОС ОРЫНДАРДЫ ҚАРАП БЕРЕМІЗ' if lang == 'kz' else 'ПОДБЕРЁМ СВОБОДНЫЕ ДАТЫ'
    d.text((W / 2, yb + 285), sub, font=fit(sub, F_XB, 820, 34), fill=BK, anchor='mm')
    reg('end-phone', (90, yb, 990, yb + 305))
    return img

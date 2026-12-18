"""Aqua Alba / Mankent theme on top of gfx components."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import gfx
from gfx import *

G1, G2 = (16, 110, 88), (6, 58, 46)      # deep green
B1 = (40, 150, 215)                       # aqua blue
WA_PHONE = '+7 702 598 40 42'
CALL_PHONE = '+7 777 360 06 05'


def header(img, y=262, lang='kz'):
    sub = 'МАНКЕНТ ШИПАЖАЙЫ' if lang == 'kz' else 'САНАТОРИЙ МАНКЕНТ'
    f1 = font(F_BLACK, 34); f2 = font(F_XB, 30)
    w1, w2 = tw(f1, 'AQUA ALBA'), tw(f2, sub)
    w = w1 + w2 + 150
    x0 = (W - w) // 2
    box = (x0, y, x0 + w, y + 78)
    panel(img, box, 39, (255, 255, 255), (238, 238, 238), alpha=245)
    d = ImageDraw.Draw(img)
    # water drop icon
    cx, cy = x0 + 46, y + 42
    d.ellipse([cx - 15, cy - 8, cx + 15, cy + 22], fill=B1)
    d.polygon([(cx, cy - 28), (cx - 14, cy + 2), (cx + 14, cy + 2)], fill=B1)
    text(img, (x0 + 74 + w1 / 2, y + 40), 'AQUA ALBA', f1, fill=(20, 90, 150), tshadow=False)
    d.rounded_rectangle([x0 + 90 + w1, y + 20, x0 + 96 + w1, y + 58], 3, fill=G1)
    text(img, (x0 + 112 + w1 + w2 / 2, y + 40), sub, f2, fill=G1, tshadow=False)
    reg('header', box)


def title_tag(img, s, y, size=46, red=False):
    c1, c2 = ((232, 30, 40), (150, 8, 16)) if red else (G1, G2)
    return gfx.title_tag(img, s, y, c1=c1, c2=c2, size=size)


def sale_sticker(img, cx, cy, r=110, lang='kz'):
    d = ImageDraw.Draw(img)
    shadow(img, (cx - r, cy - r, cx + r, cy + r), r, blur=14)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=GOLD)
    d.ellipse([cx - r + 9, cy - r + 9, cx + r - 9, cy + r - 9], fill=(225, 25, 35))
    text(img, (cx, cy - 12), '-25%', font(F_BLACK, int(r * .62)), fill=WHITE, tshadow=False)
    text(img, (cx, cy + r * .45), 'ЖЕҢІЛДІК' if lang == 'kz' else 'СКИДКА', font(F_BLACK, int(r * .2)), fill=GOLD, tshadow=False)
    reg('sticker', (cx - r, cy - r, cx + r, cy + r))


def price_badge(img, y=600, lang='kz', sticker=True):
    """25% ЖЕҢІЛДІК / 1 адамға / 5 күн — 90 000 ₸ / 7 күн — 126 000 ₸ / БӘРІ КІРЕДІ"""
    top = '25% ЖЕҢІЛДІК' if lang == 'kz' else 'СКИДКА 25%'
    per = '1 адамға' if lang == 'kz' else 'на 1 человека'
    incl = 'БӘРІ КІРЕДІ' if lang == 'kz' else 'ВСЁ ВКЛЮЧЕНО'
    rows = [('5 күн' if lang == 'kz' else '5 дней', '90 000 ₸'), ('7 күн' if lang == 'kz' else '7 дней', '126 000 ₸')]
    x0, x1 = 110, 970
    by = y + 40
    box = (x0, by, x1, by + 370)
    panel(img, box, 44, G1, G2, border=(GOLD, GOLD2), bw=7)
    ft = font(F_BLACK, 40)
    twd = tw(ft, top) + 80
    tb = ((W - twd) // 2, y, (W + twd) // 2, y + 80)
    panel(img, tb, 40, (232, 30, 40), (150, 8, 16), border=(GOLD, GOLD2), bw=4)
    text(img, (W / 2, y + 42), top, ft, fill=WHITE, tshadow=False)
    text(img, (W / 2, by + 78), per, font(F_XB, 38), fill=(210, 245, 230))
    for i, (d_, p) in enumerate(rows):
        ry = by + 120 + i * 100
        rb = (150, ry, 930, ry + 88)
        panel(img, rb, 44, (255, 255, 255), (235, 235, 235), sh=False)
        text(img, (200, ry + 46), d_, font(F_BLACK, 50), fill=G2, anchor='lm', tshadow=False)
        text(img, (885, ry + 46), p, font(F_BLACK, 62), fill=(215, 20, 30), anchor='rm', tshadow=False)
    fi = font(F_BLACK, 50)
    iw = tw(fi, incl) + 110
    ib = ((W - iw) // 2, by + 330, (W + iw) // 2, by + 425)
    panel(img, ib, 47, (255, 230, 120), GOLD2)
    text(img, (W / 2, (ib[1] + ib[3]) / 2 + 2), incl, fi, fill=G2, tshadow=False)
    reg('price', (x0, y, x1, ib[3]))
    return ib[3]


def day_price(img, y=600, lang='kz'):
    """Big 'тәулігіне 18 000 ₸' badge."""
    l1 = 'ТӘУЛІГІНЕ НЕБӘРІ' if lang == 'kz' else 'ВСЕГО ЗА СУТКИ'
    box = (130, y, 950, y + 300)
    panel(img, box, 44, (232, 30, 40), (150, 8, 16), border=(GOLD, GOLD2), bw=7)
    text(img, (W / 2, y + 70), l1, font(F_BLACK, 44), fill=GOLD)
    text(img, (W / 2, y + 190), '18 000 ₸', font(F_BLACK, 150), fill=WHITE)
    reg('dayprice', box)
    return box[3]


def cta(img, y=1250, lang='kz', sub=None):
    s = 'WhatsApp-қа жазыңыз' if lang == 'kz' else 'Пишите в WhatsApp'
    f = font(F_BLACK, 50)
    w = tw(f, s) + 190
    x0 = (W - w) // 2
    box = (x0, y, x0 + w, y + 112)
    panel(img, box, 56, (60, 225, 120), (20, 170, 80))
    wa_icon(img, x0 + 74, y + 54, 28)
    text(img, (x0 + 130, y + 58), s, f, fill=WHITE, anchor='lm')
    fp = font(F_BLACK, 56)
    text(img, (W / 2, y + 170), WA_PHONE, fp, fill=WHITE, stroke=4, scol=(0, 0, 0))
    f2 = font(F_XB, 38)
    t2 = ('Қоңырау: ' if lang == 'kz' else 'Звонок: ') + CALL_PHONE
    text(img, (W / 2, y + 228), t2, f2, fill=(230, 255, 240), stroke=3, scol=(0, 0, 0))
    reg('cta', (x0, y, x0 + w, y + 255))
    if sub:
        fs = fit(sub, F_XB, 860, 36)
        text(img, (W / 2, y + 286), sub, fs, fill=GOLD, stroke=3)
        reg('cta-sub', (W / 2 - tw(fs, sub) / 2, y + 266, W / 2 + tw(fs, sub) / 2, y + 308))
    return y + 255


def chips(img, items, y, cols=2, h=78, gap=14):
    """Grid of procedure chips with check icon."""
    cw = (900 - gap * (cols - 1)) // cols
    for i, s in enumerate(items):
        r, c = divmod(i, cols)
        x0 = 90 + c * (cw + gap)
        yy = y + r * (h + gap)
        box = (x0, yy, x0 + cw, yy + h)
        panel(img, box, 24, (255, 255, 255), (242, 242, 242), alpha=242, sh=False)
        d = ImageDraw.Draw(img)
        cx, cy, rr = x0 + 38, yy + h // 2, 20
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=G1)
        d.line([(cx - 9, cy), (cx - 2, cy + 8), (cx + 10, cy - 7)], fill=WHITE, width=5)
        f = fit(s, F_B, cw - 80, 32, 20)
        text(img, (x0 + 68, yy + h // 2), s, f, fill=DARK, anchor='lm', tshadow=False)
        reg('chip', box)
    rows = (len(items) + cols - 1) // cols
    return y + rows * (h + gap)


def list_item(img, s, y, h=96):
    box = (90, y, 990, y + h)
    panel(img, box, 30, (255, 255, 255), (244, 244, 244), alpha=242)
    d = ImageDraw.Draw(img)
    cx, cy, r = 148, y + h // 2, 28
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=G1)
    d.line([(cx - 12, cy), (cx - 3, cy + 10), (cx + 14, cy - 10)], fill=WHITE, width=7)
    f = fit(s, F_B, 760, 38, 24)
    text(img, (198, y + h // 2), s, f, fill=DARK, anchor='lm', tshadow=False)
    reg('item', box)


def vignette(img, top=(0, 600, 160), bottom=(1260, 1920, 205)):
    """Dark gradients at top and bottom: hide old burned-in captions, improve readability."""
    w, h = img.size
    g = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(g)
    y0, y1, a = top
    for y in range(y0, min(y1, h)):
        d.line([(0, y), (w, y)], fill=(0, 0, 0, int(a * (1 - (y - y0) / (y1 - y0)) ** 1.3)))
    y0, y1, a = bottom
    for y in range(max(0, y0), min(y1, h)):
        t = (y - y0) / (y1 - y0)
        d.line([(0, y), (w, y)], fill=(0, 0, 0, int(a * min(1, t * 1.6) ** 1.2)))
    img.alpha_composite(g)

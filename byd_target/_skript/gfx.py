"""Graphic overlay components for BYD Medical target ads (1080x1920 canvas)."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os, math

W, H = 1080, 1920
FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts')
F_BLACK = f'{FD}/Montserrat-Black.ttf'
F_XB = f'{FD}/Montserrat-ExtraBold.ttf'
F_B = f'{FD}/Montserrat-Bold.ttf'
F_SB = f'{FD}/Montserrat-SemiBold.ttf'
F_XBI = f'{FD}/Montserrat-BlackItalic.ttf'

RED = (215, 20, 30)
DRED = (140, 8, 14)
GOLD = (255, 212, 77)
GOLD2 = (242, 160, 0)
WHITE = (255, 255, 255)
DARK = (25, 25, 30)
WA = (37, 211, 102)

# Safe zone for Reels/Stories (all important text stays inside)
SAFE = (80, 240, 1000, 1500)
BOXES = []  # (name, bbox) for safe-zone checking


def font(path, size):
    return ImageFont.truetype(path, size)


def canvas(w=W, h=H):
    return Image.new('RGBA', (w, h), (0, 0, 0, 0))


def tw(f, s):
    b = f.getbbox(s)
    return b[2] - b[0]


def fit(text, path, max_w, size, min_size=20):
    while size > min_size:
        f = font(path, size)
        if tw(f, text) <= max_w:
            return f
        size -= 2
    return font(path, min_size)


def vgrad(w, h, c1, c2):
    g = Image.new('RGBA', (w, h))
    d = ImageDraw.Draw(g)
    for y in range(h):
        t = y / max(1, h - 1)
        c = tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3)) + (255,)
        d.line([(0, y), (w, y)], fill=c)
    return g


def rrect_mask(w, h, r):
    m = Image.new('L', (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], r, fill=255)
    return m


def shadow(img, box, r, blur=18, alpha=110, off=(0, 10)):
    x0, y0, x1, y1 = box
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([x0 + off[0], y0 + off[1], x1 + off[0], y1 + off[1]], r, fill=(0, 0, 0, alpha))
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    img.alpha_composite(sh)


def panel(img, box, r, c1, c2=None, border=None, bw=0, alpha=255, sh=True):
    x0, y0, x1, y1 = [int(v) for v in box]
    w, h = x1 - x0, y1 - y0
    if sh:
        shadow(img, box, r)
    if border:
        bg = vgrad(w, h, border[0], border[1])
        bg.putalpha(rrect_mask(w, h, r))
        img.alpha_composite(bg, (x0, y0))
        x0 += bw; y0 += bw; w -= 2 * bw; h -= 2 * bw; r = max(1, r - bw)
    g = vgrad(w, h, c1, c2 or c1)
    m = rrect_mask(w, h, r)
    if alpha < 255:
        m = m.point(lambda p: p * alpha // 255)
    g.putalpha(m)
    img.alpha_composite(g, (x0, y0))


def text(img, xy, s, f, fill=WHITE, anchor='mm', stroke=0, scol=(0, 0, 0), tshadow=True):
    d = ImageDraw.Draw(img)
    if tshadow:
        sh = Image.new('RGBA', img.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((xy[0] + 3, xy[1] + 5), s, font=f, fill=(0, 0, 0, 150), anchor=anchor,
                                stroke_width=stroke, stroke_fill=(0, 0, 0, 150))
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5)))
    d.text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=scol)


def reg(name, box):
    BOXES.append((name, tuple(int(v) for v in box)))


# ---------------------------------------------------------------- components

def header(img, y=262, lang='kz'):
    """Brand plate: BYD MEDICAL | ӨЗБЕКСТАН ШИПАЖАЙЫ"""
    sub = 'ӨЗБЕКСТАН ШИПАЖАЙЫ' if lang == 'kz' else 'САНАТОРИЙ В УЗБЕКИСТАНЕ'
    f1 = font(F_BLACK, 34); f2 = font(F_XB, 30)
    w1, w2 = tw(f1, 'BYD MEDICAL'), tw(f2, sub)
    w = w1 + w2 + 110
    x0 = (W - w) // 2
    box = (x0, y, x0 + w, y + 78)
    panel(img, box, 39, (255, 255, 255), (238, 238, 238), alpha=245)
    text(img, (x0 + 34 + w1 / 2, y + 40), 'BYD MEDICAL', f1, fill=DARK, tshadow=False)
    ImageDraw.Draw(img).rounded_rectangle([x0 + 50 + w1, y + 20, x0 + 56 + w1, y + 58], 3, fill=RED)
    text(img, (x0 + 72 + w1 + w2 / 2, y + 40), sub, f2, fill=RED, tshadow=False)
    reg('header', box)


def rich_lines(spec, path, size, max_w):
    """spec: text with *gold* words. Returns font, list of lines of (word, color)."""
    words = []
    gold = False
    for tok in spec.split(' '):
        g = gold or tok.startswith('*')
        clean = tok.replace('*', '')
        if tok.startswith('*'): gold = True
        words.append((clean, GOLD if g else WHITE))
        if tok.endswith('*'): gold = False
    while True:
        f = font(path, size)
        sp = tw(f, ' ')
        lines, cur, cw = [], [], 0
        for wd, c in words:
            ww = tw(f, wd)
            if cur and cw + sp + ww > max_w:
                lines.append(cur); cur, cw = [], 0
            cur.append((wd, c)); cw += (sp if cw else 0) + ww
        if cur: lines.append(cur)
        if all(sum(tw(f, w) for w, _ in l) + sp * (len(l) - 1) <= max_w for l in lines) and len(lines) <= 4:
            return f, lines
        size -= 2


def hook(img, spec, y=380, size=74, box=True, bg=((0, 0, 0), (0, 0, 0)), alpha=165, max_w=860, path=F_BLACK, name='hook'):
    """Big headline with *gold* highlights, centered, on dark translucent plate."""
    f, lines = rich_lines(spec, path, size, max_w)
    lh = int(f.size * 1.18)
    hgt = lh * len(lines) + 56
    wmax = max(sum(tw(f, w) for w, _ in l) + tw(f, ' ') * (len(l) - 1) for l in lines)
    bw = min(920, wmax + 80)
    x0 = (W - bw) // 2
    b = (x0, y, x0 + bw, y + hgt)
    if box:
        panel(img, b, 34, bg[0], bg[1], alpha=alpha, sh=False)
    sp = tw(f, ' ')
    for i, l in enumerate(lines):
        lw = sum(tw(f, w) for w, _ in l) + sp * (len(l) - 1)
        x = (W - lw) / 2
        cy = y + 28 + lh * i + lh / 2
        for wd, c in l:
            text(img, (x, cy), wd, f, fill=c, anchor='lm', stroke=3 if not box else 0)
            x += tw(f, wd) + sp
    reg(name, b)
    return b[3]


def check_icon(img, cx, cy, r=30):
    d = ImageDraw.Draw(img)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED)
    d.line([(cx - r * .45, cy + r * .02), (cx - r * .1, cy + r * .38), (cx + r * .5, cy - r * .35)], fill=WHITE, width=max(4, r // 4), joint='curve')


def list_item(img, s, y, h=100, x0=90, x1=990):
    box = (x0, y, x1, y + h)
    panel(img, box, 30, (255, 255, 255), (244, 244, 244), alpha=242)
    check_icon(img, x0 + 58, y + h // 2, 30)
    f = fit(s, F_B, x1 - x0 - 140, 38, 26)
    text(img, (x0 + 108, y + h // 2), s, f, fill=DARK, anchor='lm', tshadow=False)
    reg('item:' + s[:12], box)


def title_tag(img, s, y, c1=RED, c2=DRED, fg=WHITE, size=46):
    f = fit(s, F_BLACK, 820, size)
    w = tw(f, s) + 90
    x0 = (W - w) // 2
    box = (x0, y, x0 + w, y + int(size * 1.9))
    panel(img, box, (box[3] - box[1]) // 2, c1, c2, border=(GOLD, GOLD2), bw=5)
    text(img, (W / 2, (box[1] + box[3]) / 2 + 2), s, f, fill=fg)
    reg('tag:' + s[:12], box)
    return box[3]


def ribbon(img, s, y, size=48, sub=None):
    """Gold pill with dark red text (+ optional white small subtitle line under)."""
    f = fit(s, F_BLACK, 820, size)
    w = tw(f, s) + 100
    x0 = (W - w) // 2
    h = int(size * 2.0)
    box = (x0, y, x0 + w, y + h)
    panel(img, box, h // 2, (255, 226, 110), GOLD2)
    text(img, (W / 2, y + h / 2 + 2), s, f, fill=DRED, tshadow=False)
    reg('ribbon', box)
    if sub:
        f2 = fit(sub, F_XB, 860, 38)
        text(img, (W / 2, y + h + 44), sub, f2, fill=WHITE, stroke=3)
        reg('ribbon-sub', (W / 2 - tw(f2, sub) / 2, y + h + 20, W / 2 + tw(f2, sub) / 2, y + h + 68))
    return y + h


def price_badge(img, y=600, lang='kz', top=None, old=True):
    top = top or ('ЖЕЛТОҚСАННЫҢ СОҢЫНА ДЕЙІН' if lang == 'kz' else 'СКИДКА ДО КОНЦА ДЕКАБРЯ')
    per = '/ тәулік' if lang == 'kz' else '/ сутки'
    incl = 'БӘРІ КІРЕДІ' if lang == 'kz' else 'ВСЁ ВКЛЮЧЕНО'
    oldtxt = '23 500 ₸ орнына' if lang == 'kz' else 'вместо 23 500 ₸'
    x0, x1 = 110, 970
    by = y + 40
    box = (x0, by, x1, by + 330)
    panel(img, box, 44, (232, 30, 40), (150, 8, 16), border=(GOLD, GOLD2), bw=7)
    # top tag
    ft = fit(top, F_BLACK, 700, 36)
    twd = tw(ft, top) + 70
    tb = ((W - twd) // 2, y, (W + twd) // 2, y + 76)
    panel(img, tb, 38, (120, 6, 12), (90, 4, 8), border=(GOLD, GOLD2), bw=4)
    text(img, (W / 2, y + 40), top, ft, fill=GOLD, tshadow=False)
    # old price
    if old:
        fo = font(F_XB, 40)
        oy = by + 82
        text(img, (W / 2, oy), oldtxt, fo, fill=(255, 220, 220))
        ow = tw(fo, '23 500 ₸')
        if lang == 'kz':
            lx = W / 2 - tw(fo, oldtxt) / 2
        else:
            lx = W / 2 + tw(fo, oldtxt) / 2 - ow
        ImageDraw.Draw(img).line([(lx - 6, oy + 2), (lx + ow + 6, oy - 4)], fill=GOLD, width=6)
    # main price
    psz = 128
    while True:
        fp = font(F_BLACK, psz)
        fpe = font(F_XBI, int(psz * .45))
        pw, pew = tw(fp, '20 000 ₸'), tw(fpe, per)
        if pw + 22 + pew <= 780: break
        psz -= 4
    tot = pw + 22 + pew
    px = (W - tot) / 2
    py = by + (190 if old else 160)
    text(img, (px, py), '20 000 ₸', fp, fill=WHITE, anchor='lm')
    text(img, (px + pw + 22, py + 18), per, fpe, fill=WHITE, anchor='lm')
    # included pill
    fi = font(F_BLACK, 50)
    iw = tw(fi, incl) + 110
    ib = ((W - iw) // 2, by + 290, (W + iw) // 2, by + 385)
    panel(img, ib, 47, (255, 230, 120), GOLD2)
    text(img, (W / 2, (ib[1] + ib[3]) / 2 + 2), incl, fi, fill=DRED, tshadow=False)
    reg('price', (x0, y, x1, ib[3]))
    return ib[3]


def wa_icon(img, cx, cy, r):
    d = ImageDraw.Draw(img)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=WHITE, width=max(3, r // 6))
    d.polygon([(cx - r * .75, cy + r * .45), (cx - r * 1.05, cy + r * 1.05), (cx - r * .3, cy + r * .85)], fill=WHITE)
    # phone handset (simplified)
    d.rounded_rectangle([cx - r * .38, cy - r * .42, cx + r * .38, cy + r * .42], int(r * .2), outline=WHITE, width=max(3, r // 7))


def cta(img, y=1250, lang='kz', phone='+7 771 662 93 80', sub=None):
    s = 'WhatsApp-қа жазыңыз' if lang == 'kz' else 'Пишите в WhatsApp'
    f = font(F_BLACK, 50)
    w = tw(f, s) + 190
    x0 = (W - w) // 2
    box = (x0, y, x0 + w, y + 112)
    panel(img, box, 56, (60, 225, 120), (20, 170, 80))
    wa_icon(img, x0 + 74, y + 54, 28)
    text(img, (x0 + 130, y + 58), s, f, fill=WHITE, anchor='lm')
    fp = font(F_BLACK, 58)
    text(img, (W / 2, y + 176), phone, fp, fill=WHITE, stroke=4, scol=(0, 0, 0))
    reg('cta', (min(x0, W / 2 - tw(fp, phone) / 2), y, max(x0 + w, W / 2 + tw(fp, phone) / 2), y + 212))
    if sub:
        fs = fit(sub, F_XB, 860, 36)
        text(img, (W / 2, y + 248), sub, fs, fill=GOLD, stroke=3)
        reg('cta-sub', (W / 2 - tw(fs, sub) / 2, y + 228, W / 2 + tw(fs, sub) / 2, y + 270))
    return y + 212


def dim(img, a=120):
    img.alpha_composite(Image.new('RGBA', img.size, (0, 0, 0, a)))


def snowflake(d, cx, cy, r, col=WHITE, w=4):
    for k in range(6):
        a = math.pi / 3 * k
        ex, ey = cx + r * math.cos(a), cy + r * math.sin(a)
        d.line([(cx, cy), (ex, ey)], fill=col, width=w)
        for s in (0.55,):
            bx, by = cx + r * s * math.cos(a), cy + r * s * math.sin(a)
            for da in (-0.6, 0.6):
                d.line([(bx, by), (bx + r * .3 * math.cos(a + da), by + r * .3 * math.sin(a + da))], fill=col, width=w)


def gift_icon(img, cx, cy, s=70):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([cx - s, cy - s * .35, cx + s, cy + s], 10, fill=(230, 30, 40))
    d.rounded_rectangle([cx - s * 1.12, cy - s * .7, cx + s * 1.12, cy - s * .25], 10, fill=(250, 50, 60))
    d.rectangle([cx - s * .18, cy - s * .7, cx + s * .18, cy + s], fill=GOLD)
    d.ellipse([cx - s * .85, cy - s * 1.25, cx - s * .05, cy - s * .65], outline=GOLD, width=14)
    d.ellipse([cx + s * .05, cy - s * 1.25, cx + s * .85, cy - s * .65], outline=GOLD, width=14)


def ny_badge(img, y=330, lang='kz', l1=None, l2=None):
    l1 = l1 or ('ЖАҢА ЖЫЛҒА' if lang == 'kz' else 'К НОВОМУ ГОДУ')
    l2 = l2 or ('КҮШТІ СЫЙЛЫҚ!' if lang == 'kz' else 'ЛУЧШИЙ ПОДАРОК!')
    box = (110, y, 970, y + 330)
    panel(img, box, 46, (200, 16, 28), (120, 6, 14), border=(GOLD, GOLD2), bw=7)
    d = ImageDraw.Draw(img)
    for (cx, cy, r) in [(170, y + 60, 26), (910, y + 60, 26)]:
        snowflake(d, cx, cy, r, col=(255, 255, 255, 200), w=4)
    gift_icon(img, W // 2, y + 6, 46)
    f1 = fit(l1, F_BLACK, 700, 72)
    f2 = fit(l2, F_BLACK, 720, 92)
    text(img, (W / 2, y + 128), l1, f1, fill=WHITE)
    text(img, (W / 2, y + 236), l2, f2, fill=GOLD)
    reg('ny', (110, y - 80, 970, y + 330))
    return y + 330


def quote_card(img, s, y, size=62, who=None):
    """Big review headline on red plate with gold quote mark."""
    f, lines = rich_lines(s, F_BLACK, size, 800)
    lh = int(f.size * 1.18)
    h = lh * len(lines) + 80
    box = (110, y, 970, y + h)
    panel(img, box, 40, (215, 22, 32), (140, 8, 14), border=(GOLD, GOLD2), bw=6)
    d = ImageDraw.Draw(img)
    d.ellipse([W // 2 - 44, y - 44, W // 2 + 44, y + 44], fill=GOLD)
    text(img, (W // 2, y + 22), '“', font(F_BLACK, 110), fill=DRED, tshadow=False)
    y += 20
    sp = tw(f, ' ')
    for i, l in enumerate(lines):
        lw = sum(tw(f, w) for w, _ in l) + sp * (len(l) - 1)
        x = (W - lw) / 2
        cy = y + 40 + lh * i + lh / 2
        for wd, c in l:
            text(img, (x, cy), wd, f, fill=c, anchor='lm')
            x += tw(f, wd) + sp
    reg('quote', box)
    return box[3]


def check_safe(tag=''):
    bad = []
    for n, (x0, y0, x1, y1) in BOXES:
        if x0 < SAFE[0] or y0 < SAFE[1] or x1 > SAFE[2] or y1 > SAFE[3]:
            bad.append((n, (x0, y0, x1, y1)))
    BOXES.clear()
    if bad:
        print('  !! SAFE-ZONE', tag, bad)
    return bad

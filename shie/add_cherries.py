#!/usr/bin/env python3
"""Shie логотипінің астына логотип стиліндегі екі шие салады.
   python3 add_cherries.py <кіріс.png> <шығыс.png> [--style ring|fill]"""
import sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

BG, FG = (127, 1, 31), (245, 235, 208)
S = 125            # логотиптің сызық қалыңдығы
SS = 3             # суперсэмплинг

def bez(p0, p1, p2, n=400):
    t = np.linspace(0, 1, n)[:, None]
    return (1-t)**2*np.array(p0) + 2*(1-t)*t*np.array(p1) + t**2*np.array(p2)

def stroke(d, pts, w):
    r = w / 2
    for x, y in pts: d.ellipse([x-r, y-r, x+r, y+r], fill=255)

def arc_pts(cx, cy, r, a0, a1, n=300):
    a = np.radians(np.linspace(a0, a1, n))
    return np.stack([cx + r*np.cos(a), cy + r*np.sin(a)], 1)

def cherries_mask(style):
    """Шие тобы: (0,0) — сабақтар түйіскен нүкте. Қайтарады: маска (L, SS есе үлкен) және оның ығысуы."""
    R = 255
    CL, CR = (-285, 560), (275, 610)
    W, H = 1500, 1300; ox, oy = 720, 380                # кенеп ішіндегі (0,0) орны
    m = Image.new('L', (W*SS, H*SS), 0); d = ImageDraw.Draw(m)
    P = lambda p: (p[0]*SS + ox*SS, p[1]*SS + oy*SS)
    def st(pts, w): stroke(d, [P(p) for p in pts], w*SS)
    # сабақтар
    st(bez((0, 0), (-90, 200), (CL[0]+40, CL[1]-R+25)), S*.85)
    st(bez((0, 0), (150, 230), (CR[0]-35, CR[1]-R+25)), S*.85)
    # жапырақ (логотиптегі жапырақтай — ішкі бос бадам)
    tip = (520, -250)
    st(bez((0, 0), (110, -330), tip), S*.85)
    st(bez((0, 0), (400, -20), tip), S*.85)
    # шиелер
    for (cx, cy) in (CL, CR):
        X, Y = P((cx, cy)); r = R*SS
        if style == 'fill':
            d.ellipse([X-r, Y-r, X+r, Y+r], fill=255)
        else:
            d.ellipse([X-r, Y-r, X+r, Y+r], fill=255)
            ri = (R - S)*SS
            d.ellipse([X-ri, Y-ri, X+ri, Y+ri], fill=0)
    hl = Image.new('L', m.size, 0); dh = ImageDraw.Draw(hl)   # жарқыл (фон түсімен ойылады)
    for (cx, cy) in (CL, CR):
        rr = R*(.58 if style == 'fill' else .42)
        stroke(dh, [P(p) for p in arc_pts(cx, cy, rr, 200, 250)], S*.42*SS)
    if style == 'fill':
        m = Image.fromarray(np.where(np.array(hl) > 0, 0, np.array(m)).astype(np.uint8))
    else:
        m = Image.fromarray(np.maximum(np.array(m), np.array(hl)).astype(np.uint8))
    m = m.resize((W, H), Image.LANCZOS)
    return m, (ox, oy), (W, H)

def main(src, out, style='fill'):
    im = Image.open(src).convert('RGB'); N = im.size[0]
    a = np.array(im).astype(int)
    fg = (np.abs(a - np.array(BG)).sum(2) > 60)
    ys, xs = np.where(fg)
    logo = im.crop((0, ys.min() - 20, N, ys.max() + 20))      # логотип жолағы
    cm, (ox, oy), (W, H) = cherries_mask(style)
    gap = 40
    total = logo.size[1] + gap + (H - oy - 330)               # шие тобының төменгі шеті шамамен
    canvas = Image.new('RGB', (N, logo.size[1] + gap + H), BG)
    canvas.paste(logo, (0, 0))
    cx = int((xs.min() + xs.max()) / 2) - 40
    layer = Image.new('RGB', (W, H), FG)
    canvas.paste(layer, (cx - ox, logo.size[1] + gap), cm)
    # бос жиегін кесіп, шаршыға ортасына қою (жиек 16%)
    b = np.array(canvas).astype(int); f2 = np.abs(b - np.array(BG)).sum(2) > 60
    y2, x2 = np.where(f2)
    grp = canvas.crop((x2.min(), y2.min(), x2.max() + 1, y2.max() + 1))
    margin = int(N * .14)
    sc = min((N - 2*margin) / grp.size[0], (N - 2*margin) / grp.size[1], 1.0)
    grp = grp.resize((int(grp.size[0]*sc), int(grp.size[1]*sc)), Image.LANCZOS)
    final = Image.new('RGB', (N, N), BG)
    final.paste(grp, ((N - grp.size[0]) // 2, (N - grp.size[1]) // 2))
    final.save(out, optimize=True)
    print('saved', out, final.size, 'scale', round(sc, 3))

if __name__ == '__main__':
    style = sys.argv[sys.argv.index('--style') + 1] if '--style' in sys.argv else 'fill'
    main(sys.argv[1], sys.argv[2], style)

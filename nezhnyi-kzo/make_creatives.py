#!/usr/bin/env python3
"""«Нежный · Қызылорда» — Reels/Stories креативтерін жасау.

Әр видеоға 1080x1920 мөлдір PNG қабат салынады:
  * бренд «Нежный / ҚЫЗЫЛОРДА» (Cormorant Garamond)
  * оффер + қосымша жол + CTA (Montserrat)
Барлық мәтін Instagram «қауіпсіз аймағының» ішінде (жоғары 200px, төмен 480px,
оң жақтағы батырмалар 140px бос қалады) және ұзын мәтін автоматты кішірейеді
немесе 2 жолға бөлінеді — шрифт кадрдан шығып кетпейді.

Қолдану:  python3 make_creatives.py <видеолар_папкасы> <шығатын_папка>
Офферді өзгерту үшін төмендегі CREATIVES тізімін түзетіңіз.
"""
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_SERIF = os.path.join(HERE, "fonts", "CormorantGaramond.ttf")
FONT_SANS = os.path.join(HERE, "fonts", "Montserrat.ttf")

W, H = 1080, 1920
SAFE_L, SAFE_R = 90, W - 140          # оң жақта Reels батырмалары
MAX_W = SAFE_R - SAFE_L                # 850px
CX = (SAFE_L + SAFE_R) // 2            # мәтін ортасы

BURGUNDY = (122, 31, 61, 255)
BLUSH = (248, 221, 226, 240)
CREAM = (255, 248, 244, 225)
WHITE = (255, 255, 255, 255)
INK = (60, 22, 35, 255)

CTA = "ТАПСЫРЫС — ДИРЕКТКЕ ЖАЗЫҢЫЗ"

# file: видео атауының бөлігі; layout: "top" (бәрі жоғарыда), "split"
# (бренд жоғары, оффер төменде), "bottom" (бәрі төменде — видеода жоғарыда
# субтитр бар болса)
CREATIVES = [
    dict(file="IMG_8598", out="01_kauyrsyn_kofta", layout="split",
         offer="ҚАУЫРСЫН ЖЕҢДІ КОФТАЛАР", sub="3 түсі бар · Жаңа коллекция"),
    dict(file="IMG_8582", out="02_lux_sapa", layout="bottom",
         offer="ЛЮКС САПАЛЫ КОФТАЛАР", sub="Қауырсыны алынады — күнделікті киюге болады"),
    dict(file="IMG_8608", out="03_jana_jyl_obraz", layout="split",
         offer="ЖАҢА ЖЫЛҒА ӘДЕМІ ОБРАЗ", sub="Қызыл және жасыл түсте"),
    dict(file="IMG_8601", out="04_kofta_klesh", layout="split",
         offer="ДАЙЫН ОБРАЗ: КОФТА + КЛЕШ", sub="Той мен кешке лайық"),
    dict(file="IMG_8596", out="05_leopard_18500", layout="leopard",
         offer="ТРЕНДТЕГІ ЛЕОПАРД КОФТА", sub=None, price="18 500 ₸",
         late_t=2.6),
]


def font(path, size, weight):
    f = ImageFont.truetype(path, size)
    f.set_variation_by_axes([weight])
    return f


def text_w(f, s, spacing=0):
    return f.getlength(s) + spacing * max(len(s) - 1, 0)


def fit(path, weight, text, size, min_size, max_w, spacing=0):
    """Мәтін max_w-ға сыйғанша кішірейту; сыймаса 2 жолға бөлу."""
    s = size
    while s >= min_size:
        f = font(path, s, weight)
        if text_w(f, text, spacing) <= max_w:
            return f, [text]
        s -= 2
    words = text.split()
    best = None
    for i in range(1, len(words)):
        a, b = " ".join(words[:i]), " ".join(words[i:])
        cand = max(len(a), len(b))
        if best is None or cand < best[0]:
            best = (cand, [a, b])
    lines = best[1] if best else [text]
    s = size
    while s > 20:
        f = font(path, s, weight)
        if all(text_w(f, l, spacing) <= max_w for l in lines):
            return f, lines
        s -= 2
    return font(path, 20, weight), lines


def draw_spaced(d, x, y, s, f, fill, spacing):
    for ch in s:
        d.text((x, y), ch, font=f, fill=fill)
        x += f.getlength(ch) + spacing


def text_block(img, y, text, path, weight, size, min_size, fill,
               bg=None, pad=(34, 18), radius=None, spacing=0, shadow=False):
    """Ортаға туралған мәтін (керек болса пилюля фонымен). Төменгі y қайтарады."""
    inner_w = MAX_W - (2 * pad[0] if bg else 0)
    f, lines = fit(path, weight, text, size, min_size, inner_w, spacing)
    asc, desc = f.getmetrics()
    lh = asc + desc
    gap = int(lh * 0.12)
    block_h = len(lines) * lh + (len(lines) - 1) * gap
    bw = max(text_w(f, l, spacing) for l in lines)
    if bg:
        box = (CX - bw / 2 - pad[0], y, CX + bw / 2 + pad[0], y + block_h + 2 * pad[1])
        d = ImageDraw.Draw(img)
        d.rounded_rectangle(box, radius=radius or int((block_h + 2 * pad[1]) / 2), fill=bg)
        ty = y + pad[1]
        total_h = block_h + 2 * pad[1]
    else:
        ty = y
        total_h = block_h
    if shadow:
        sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
        sd = ImageDraw.Draw(sh)
        yy = ty
        for l in lines:
            draw_spaced(sd, CX - text_w(f, l, spacing) / 2 + 2, yy + 3, l, f, (40, 5, 20, 170), spacing)
            yy += lh + gap
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7)))
    d = ImageDraw.Draw(img)
    yy = ty
    for l in lines:
        draw_spaced(d, CX - text_w(f, l, spacing) / 2, yy, l, f, fill, spacing)
        yy += lh + gap
    return y + total_h


def brand(img, y):
    y = text_block(img, y, "Нежный", FONT_SERIF, 600, 150, 90, WHITE, shadow=True)
    y = text_block(img, y - 6, "ҚЫЗЫЛОРДА", FONT_SANS, 650, 40, 30, WHITE, spacing=14, shadow=True)
    return y


def offer(img, y, c):
    y = text_block(img, y, c["offer"], FONT_SANS, 800, 52, 40, BURGUNDY, bg=BLUSH, pad=(36, 20))
    if c.get("sub"):
        y = text_block(img, y + 16, c["sub"], FONT_SANS, 600, 38, 34, INK, bg=CREAM, pad=(28, 12))
    if c.get("price"):
        y = text_block(img, y + 16, c["price"], FONT_SANS, 800, 64, 50, BURGUNDY, bg=WHITE, pad=(40, 14))
    return y


def cta(img, y):
    return text_block(img, y, CTA, FONT_SANS, 700, 34, 24, WHITE, bg=BURGUNDY, pad=(32, 16))


def gradient(img, top=True, height=520, alpha=110):
    g = Image.new("RGBA", (W, height))
    gd = ImageDraw.Draw(g)
    for i in range(height):
        a = int(alpha * (1 - i / height) ** 1.6)
        gd.line([(0, i), (W, i)], fill=(70, 15, 35, a))
    if not top:
        g = g.transpose(Image.FLIP_TOP_BOTTOM)
    img.alpha_composite(g, (0, 0 if top else H - height))


def build(c, out_dir):
    base = Image.new("RGBA", (W, H), (0, 0, 0, 0))   # бренд + оффер
    late = Image.new("RGBA", (W, H), (0, 0, 0, 0))   # CTA (1.5 сек кейін)
    if c["layout"] == "split":
        gradient(base, top=True)
        gradient(base, top=False, height=700, alpha=90)
        brand(base, 205)
        y = offer(base, 1150, c)
        cta(late, y + 22)
    elif c["layout"] == "leopard":
        # бет ашық қалсын: жоғарыда тек бренд; оффер мен баға төменде,
        # видеодағы «Трендтегі кофта» жазуы кеткен соң (late_t) шығады,
        # 1530px-дегі субтитрлерден жоғары тұрады
        gradient(base, top=True)
        brand(base, 205)
        offer(late, 1290, c)
    else:  # bottom
        gradient(base, top=False, height=900, alpha=120)
        y = brand(base, 1010)
        y = offer(base, y + 16, c)
        cta(late, y + 20)
    p1 = os.path.join(out_dir, c["out"] + "_layer1.png")
    p2 = os.path.join(out_dir, c["out"] + "_layer2.png")
    base.save(p1)
    late.save(p2)
    return p1, p2


def main():
    src, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    tmp = os.path.join(out, "_layers")
    os.makedirs(tmp, exist_ok=True)
    files = os.listdir(src)
    for c in CREATIVES:
        vid = next(os.path.join(src, f) for f in files if c["file"] in f)
        p1, p2 = build(c, tmp)
        dst = os.path.join(out, c["out"] + ".mp4")
        fc = (
            f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1[v];"
            "[1:v]format=rgba,fade=in:st=0.2:d=0.5:alpha=1[a];"
            f"[2:v]format=rgba,fade=in:st={c.get('late_t', 1.5)}:d=0.4:alpha=1[b];"
            "[v][a]overlay=0:0:shortest=1[v1];[v1][b]overlay=0:0:shortest=1,format=yuv420p[o]"
        )
        subprocess.run([
            "ffmpeg", "-v", "error", "-y", "-i", vid,
            "-loop", "1", "-i", p1, "-loop", "1", "-i", p2,
            "-filter_complex", fc, "-map", "[o]", "-map", "0:a?",
            "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-r", "30",
            "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "-shortest", dst,
        ], check=True)
        print("ok", dst)


if __name__ == "__main__":
    main()

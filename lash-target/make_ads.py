#!/usr/bin/env python3
"""Шебердің видеоларынан жұмсақ, нәзік стильдегі таргет видеолары мен баннерлер.

Дизайн: видеоның үстінде мөлдір «әйнек» карточка (артындағы кадр бұлдырланады),
жіңішке Montserrat + талғампаз Cormorant шрифті, ақшыл-қызғылт түстер.
Карточка видеоға бұрыннан жазылған мәтінді (Длина/Изгиб/...) жауып тұрады.

Іске қосу:  python3 make_ads.py
Нәтиже:     out/final/*.mp4, out/final/*.jpg
"""
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = Path(__file__).parent
SRC = HERE / "source"
OUT = HERE / "out" / "final"
TMP = HERE / "out" / "tmp_ads"
W, H = 1080, 1920

SERIF = str(HERE / "fonts" / "CormorantGaramond[wght].ttf")
SANS = str(HERE / "fonts" / "Montserrat[wght].ttf")

INK = (74, 44, 50)        # жұмсақ мокко
ROSE = (176, 98, 120)     # шаң-қызғылт
TINT = (255, 247, 248)    # карточка реңі

# Карточкалардың мәтіні ------------------------------------------------------
CARDS = {
    "hook": ("ҚЫЗЫЛОРДАЛЫҚ СҰЛУЛАРҒА", "Сіз қалаған эффект", "барлық объем — 8 000 ₸"),
    "offer": ("АКЦИЯ · ҚЫЗЫЛОРДА", "Барлық объем 8 000 ₸", "тәжірибелі шебер · сіз қалаған эффект"),
    "cta": ("ОРЫН САНЫ ШЕКТЕУЛІ", "Жазылып үлгеріңіз", "директке жазыңыз · 8 000 ₸"),
}

# Карточка орны (бұрынғы мәтінді жабатындай)
TOP = (90, 150, 990, 495)      # v1, v3: жазу жоғарыда
BOTTOM = (90, 1465, 990, 1810)  # v2: жазу төменде


def f(path, size, weight):
    fo = ImageFont.truetype(path, size)
    fo.set_variation_by_name(weight)
    return fo


def tw(d, s, fo, spacing=0):
    l, t, r, b = d.textbbox((0, 0), s, font=fo)
    return r - l + spacing * (len(s) - 1)


def spaced(d, cx, y, s, fo, fill, spacing):
    x = cx - tw(d, s, fo, spacing) / 2
    for ch in s:
        d.text((x, y), ch, font=fo, fill=fill)
        x += tw(d, ch, fo) + spacing if ch != " " else d.textlength(" ", font=fo) + spacing


def fit(d, s, path, size, weight, max_w):
    fo = f(path, size, weight)
    while tw(d, s, fo) > max_w and size > 24:
        size -= 2
        fo = f(path, size, weight)
    return fo


def card_png(key, box, name):
    """Карточканың реңі + мәтіні (RGBA) және бұлдыр үшін маска."""
    x0, y0, x1, y1 = box
    r = 46
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    # жұмсақ көлеңке
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((x0, y0 + 14, x1, y1 + 14), r, fill=(60, 30, 40, 55))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(26)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(box, r, fill=TINT + (150,), outline=(255, 255, 255, 190), width=2)

    label, head, sub = CARDS[key]
    cx, cw = (x0 + x1) // 2, x1 - x0 - 110
    spaced(d, cx, y0 + 50, label, f(SANS, 26, "Medium"), ROSE + (255,), 6)
    d.line([(cx - 40, y0 + 102), (cx + 40, y0 + 102)], fill=ROSE + (200,), width=2)
    hf = fit(d, head, SERIF, 96, "SemiBold", cw)
    d.text((cx - tw(d, head, hf) / 2, y0 + 120), head, font=hf, fill=INK + (255,))
    sf = fit(d, sub, SANS, 32, "Regular", cw)
    d.text((cx - tw(d, sub, sf) / 2, y1 - 82), sub, font=sf, fill=INK + (230,))
    im.save(TMP / f"{name}.png")

    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).rounded_rectangle(box, r, fill=255)
    m.save(TMP / f"{name}_mask.png")


GRADE = ("scale=1080:1920:flags=lanczos,fps=30,"
         "eq=contrast=1.03:saturation=1.05:brightness=0.015:gamma_r=1.02,"
         "unsharp=5:5:0.35,setsar=1")


def segment(src, start, dur, cards, out):
    """cards: [(name, t_in, t_out)] — карточка уақыты (сегмент ішінде)."""
    cmd = ["ffmpeg", "-loglevel", "error", "-y", "-ss", str(start), "-t", str(dur), "-i", str(SRC / src)]
    for name, *_ in cards:
        cmd += ["-loop", "1", "-t", str(dur), "-i", str(TMP / f"{name}.png"),
                "-loop", "1", "-t", str(dur), "-i", str(TMP / f"{name}_mask.png")]
    fc = [f"[0:v]{GRADE},fade=in:st=0:d=0.4[v0]"]
    cur = "v0"
    for i, (name, a, b) in enumerate(cards):
        ci, mi = 1 + 2 * i, 2 + 2 * i
        fd = f"fade=in:st={a}:d=0.5:alpha=1,fade=out:st={b - 0.5}:d=0.5:alpha=1"
        fc += [
            f"[{cur}]split[s{i}][t{i}]",
            f"[t{i}]gblur=sigma=28,eq=brightness=0.04[bl{i}]",
            f"[{mi}:v]format=gray[mk{i}]",
            f"[bl{i}][mk{i}]alphamerge,{fd}[g{i}]",
            f"[s{i}][g{i}]overlay[o{i}]",
            f"[{ci}:v]format=rgba,{fd}[c{i}]",
            f"[o{i}][c{i}]overlay[v{i + 1}]",
        ]
        cur = f"v{i + 1}"
    fc.append(f"[{cur}]fade=out:st={dur - 0.3}:d=0.3,format=yuv420p[out]")
    cmd += ["-filter_complex", ";".join(fc), "-map", "[out]", "-an",
            "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-r", "30", str(out)]
    subprocess.run(cmd, check=True)


def concat(parts, out):
    lst = TMP / (out.stem + ".txt")
    lst.write_text("".join(f"file '{p.resolve()}'\n" for p in parts))
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
                    "-c", "copy", "-movflags", "+faststart", str(out)], check=True)


def ad(name, segs):
    parts = []
    for i, (src, st, dur, cards) in enumerate(segs):
        p = TMP / f"{name}_{i}.mp4"
        segment(src, st, dur, cards, p)
        parts.append(p)
    concat(parts, OUT / f"{name}.mp4")
    print("  ", (OUT / f"{name}.mp4").relative_to(HERE))


def banner(src, t, card, box, crop_y, h, name):
    fr = TMP / f"{name}_frame.png"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(t), "-i", str(SRC / src),
                    "-frames:v", "1", "-vf", GRADE, str(fr)], check=True)
    base = Image.open(fr).convert("RGBA")
    bl = base.filter(ImageFilter.GaussianBlur(28))
    bl = Image.eval(bl.convert("RGB"), lambda v: min(255, int(v * 1.04 + 6))).convert("RGBA")
    mask = Image.open(TMP / f"{card}_mask.png")
    base.paste(bl, (0, 0), mask)
    base = Image.alpha_composite(base, Image.open(TMP / f"{card}.png"))
    base.crop((0, crop_y, W, crop_y + h)).convert("RGB").save(OUT / f"{name}.jpg", quality=94)
    print("  ", (OUT / f"{name}.jpg").relative_to(HERE))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    TMP.mkdir(parents=True, exist_ok=True)
    for key in CARDS:
        card_png(key, TOP, f"{key}_top")
        card_png(key, BOTTOM, f"{key}_bot")

    print("Видеолар:")
    # 1) 15с монтаж: үш видео, үш хабарлама
    ad("ad1_montage_15s", [
        ("v2_result.mp4", 0.0, 5, [("hook_bot", 0.3, 5.0)]),
        ("v1_wet.mp4", 2.0, 5, [("offer_top", 0.0, 5.0)]),
        ("v3_mix.mp4", 0.5, 5, [("cta_top", 0.0, 5.0)]),
    ])
    # 2-4) Әр видео жеке: алдымен акция, сосын шақыру
    ad("ad2_wet_effect_14s", [("v1_wet.mp4", 0.0, 14, [("offer_top", 0.2, 8.0), ("cta_top", 7.6, 14.0)])])
    ad("ad3_result_13s", [("v2_result.mp4", 0.0, 13.6, [("offer_bot", 0.2, 7.5), ("cta_bot", 7.1, 13.6)])])
    ad("ad4_mix_15s", [("v3_mix.mp4", 0.0, 15.5, [("offer_top", 0.2, 8.5), ("cta_top", 8.1, 15.5)])])

    print("Баннерлер:")
    banner("v2_result.mp4", 3.0, "offer_bot", BOTTOM, 0, 1920, "banner_stories_1080x1920")
    banner("v1_wet.mp4", 3.0, "offer_top", TOP, 120, 1350, "banner_feed_1080x1350")
    banner("v3_mix.mp4", 3.0, "offer_top", TOP, 120, 1350, "banner_feed2_1080x1350")


if __name__ == "__main__":
    main()

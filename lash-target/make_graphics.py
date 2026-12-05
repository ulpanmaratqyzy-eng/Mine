#!/usr/bin/env python3
"""Таргетке арналған графика: видеоға қойылатын мөлдір мәтін қабаттары (overlays)
және фотосыз да қолдануға болатын дайын баннерлер.

Іске қосу:  python3 make_graphics.py
Нәтиже:     out/overlays/*.png  (1080x1920, мөлдір)
            out/banners/*.png   (stories 1080x1920, лента 1080x1350)
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = Path(__file__).parent
OUT = HERE / "out"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"

PINK = (232, 92, 140)
GOLD = (236, 198, 122)
WHITE = (255, 255, 255)
DARK = (30, 18, 26)

# ---- Мәтіндер (осы жерден өзгертуге болады) ---------------------------------
HOOK = ["ҚЫЗЫЛОРДАЛЫҚ", "СҰЛУЛАР!"]
HOOK_SUB = "Кірпік ұзарту акциясы"
OFFER_TOP = "БАРЛЫҚ ОБЪЕМ"
OFFER_PRICE = "8 000 ₸"
OFFER_TAG = "АКЦИЯ"
BENEFITS = ["Тәжірибелі шебер", "Сіз қалаған эффект", "Табиғи және әсерлі көз"]
CTA = ["ЖАЗЫЛЫП", "ҮЛГЕРІҢІЗ!"]
CTA_SUB = "Орын саны шектеулі · Директке жазыңыз"
# -----------------------------------------------------------------------------


def font(path, size):
    return ImageFont.truetype(path, size)


def text_w(d, s, f):
    l, t, r, b = d.textbbox((0, 0), s, font=f)
    return r - l


def centered(d, y, s, f, fill, W, shadow=True):
    x = (W - text_w(d, s, f)) // 2
    if shadow:
        d.text((x + 4, y + 5), s, font=f, fill=(0, 0, 0, 170))
    d.text((x, y), s, font=f, fill=fill)


def fit(d, s, path, size, max_w):
    f = font(path, size)
    while text_w(d, s, f) > max_w and size > 20:
        size -= 4
        f = font(path, size)
    return f


def pill(d, cx, y, s, f, bg, fg, pad=(44, 22)):
    w = text_w(d, s, f)
    l, t, r, b = d.textbbox((0, 0), s, font=f)
    h = b - t
    box = (cx - w // 2 - pad[0], y, cx + w // 2 + pad[0], y + h + pad[1] * 2)
    d.rounded_rectangle(box, radius=(box[3] - box[1]) // 2, fill=bg)
    d.text((cx - w // 2, y + pad[1] - t), s, font=f, fill=fg)
    return box[3]


def fade_band(W, H, y0, y1, alpha=200):
    """Мәтін оқылуы үшін жұмсақ қараңғы жолақ."""
    band = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(band)
    for y in range(y0, y1):
        mid = (y0 + y1) / 2
        a = int(alpha * (1 - abs(y - mid) / ((y1 - y0) / 2)) ** 0.6)
        bd.line([(0, y), (W, y)], fill=(20, 8, 16, a))
    return band


# ---- Видео қабаттары ---------------------------------------------------------
def overlay_hook(W=1080, H=1920):
    im = fade_band(W, H, 120, 760)
    d = ImageDraw.Draw(im)
    y = 260
    for line in HOOK:
        f = fit(d, line, SANS, 118, W - 120)
        centered(d, y, line, f, WHITE, W)
        y += 140
    pill(d, W // 2, y + 30, HOOK_SUB, font(SANS, 46), PINK + (255,), WHITE)
    return im


def overlay_offer(W=1080, H=1920):
    im = fade_band(W, H, 1040, 1820, 215)
    d = ImageDraw.Draw(im)
    y = pill(d, W // 2, 1110, OFFER_TAG, font(SANS, 48), GOLD + (255,), DARK)
    centered(d, y + 30, OFFER_TOP, fit(d, OFFER_TOP, SANS, 96, W - 120), WHITE, W)
    centered(d, y + 150, OFFER_PRICE, font(SANS, 200), PINK + (255,), W)
    yb = y + 400
    for b in BENEFITS:
        centered(d, yb, "✓ " + b, font(SANS, 50), WHITE, W)
        yb += 72
    return im


def overlay_cta(W=1080, H=1920):
    im = fade_band(W, H, 620, 1360, 225)
    d = ImageDraw.Draw(im)
    y = 720
    for line in CTA:
        centered(d, y, line, fit(d, line, SANS, 130, W - 100), WHITE, W)
        y += 150
    y = pill(d, W // 2, y + 30, "8 000 ₸ · барлық объем", font(SANS, 52), PINK + (255,), WHITE)
    centered(d, y + 40, CTA_SUB, fit(d, CTA_SUB, SANS, 40, W - 100), GOLD + (255,), W)
    return im


# ---- Фотосыз баннерлер -------------------------------------------------------
def gradient(W, H, top, bottom):
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(top[i] * (1 - t) + bottom[i] * t) for i in range(3)))
    return im


def lashes(d, cx, cy, w, color, width=6):
    """Қарапайым стильдендірілген кірпік белгісі."""
    import math
    d.arc((cx - w // 2, cy - w // 3, cx + w // 2, cy + w // 3), 200, 340, fill=color, width=width)
    for i in range(13):
        a = math.radians(205 + i * (130 / 12))
        x0 = cx + (w / 2) * math.cos(a)
        y0 = cy + (w / 3) * math.sin(a)
        ln = w * (0.10 + 0.08 * math.sin(math.pi * i / 12))
        x1 = x0 + ln * math.cos(a) * 0.9
        y1 = y0 + ln * math.sin(a) * 1.4
        d.line([(x0, y0), (x1, y1)], fill=color, width=width - 2)


def banner(W, H, name):
    im = gradient(W, H, (52, 20, 40), (18, 8, 16)).convert("RGBA")
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse((W * 0.1, H * 0.15, W * 0.9, H * 0.55), fill=PINK + (90,))
    im = Image.alpha_composite(im, glow.filter(ImageFilter.GaussianBlur(120)))
    d = ImageDraw.Draw(im)
    s = H / 1920 if H > 1400 else H / 1500
    lashes(d, W // 2, int(H * 0.17), int(W * 0.42), GOLD + (255,), 8)
    y = int(H * 0.25)
    for line in HOOK:
        centered(d, y, line, fit(d, line, SERIF, int(104 * s), W - 100), WHITE, W)
        y += int(124 * s)
    y = pill(d, W // 2, y + int(30 * s), OFFER_TAG + " · " + OFFER_TOP, font(SANS, int(46 * s)), PINK + (255,), WHITE)
    centered(d, y + int(30 * s), OFFER_PRICE, font(SANS, int(210 * s)), GOLD + (255,), W)
    y += int(300 * s)
    for b in BENEFITS:
        centered(d, y, "✓ " + b, font(SANS, int(50 * s)), WHITE, W)
        y += int(74 * s)
    y = pill(d, W // 2, y + int(40 * s), "ЖАЗЫЛЫП ҮЛГЕРІҢІЗ!", font(SANS, int(58 * s)), WHITE + (255,), PINK)
    centered(d, y + int(30 * s), "Орын саны шектеулі · Директке жазыңыз", fit(d, "Орын саны шектеулі · Директке жазыңыз", SANS, int(38 * s), W - 100), GOLD + (255,), W)
    im.convert("RGB").save(OUT / "banners" / name, quality=95)


def main():
    (OUT / "overlays").mkdir(parents=True, exist_ok=True)
    (OUT / "banners").mkdir(parents=True, exist_ok=True)
    overlay_hook().save(OUT / "overlays" / "1_hook.png")
    overlay_offer().save(OUT / "overlays" / "2_offer.png")
    overlay_cta().save(OUT / "overlays" / "3_cta.png")
    banner(1080, 1920, "stories_1080x1920.png")
    banner(1080, 1350, "feed_1080x1350.png")
    print("Дайын:", *sorted(p.relative_to(HERE) for p in OUT.rglob("*.png")), sep="\n  ")


if __name__ == "__main__":
    main()

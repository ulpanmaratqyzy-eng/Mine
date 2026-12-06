#!/usr/bin/env python3
"""Instagram таргетіне арналған «жарнамалық» стильдегі 4 reels.

  A  brows_gift_vo   қазақша дауыспен: «Қызылордалық сұлулар… қас сыйлыққа»   (v3)
  B  akciya_red      «АКЦИЯ» қызыл үлкен тақырып + «НЕБӘРІ 8 000 ₸»             (v1)
  C  top_master      ақ контурлы мәтін + жазба шрифті «Сіз қалаған эффект»     (v2)
  D  yellow_promo    тар шрифт + сары баға                                      (v1, 16с-тан)

Видеодағы бұрынғы жазулар (Длина/Изгиб/…) жұмсақ бұлдырмен жасырылады.
Дауыс: Piper TTS, ISSAI KazakhTTS (әйел дауысы). Модель жолы: PIPER_MODEL.

Іске қосу:  PIPER_MODEL=/path/kk_KZ-issai-high.onnx python3 make_reels.py
"""
import os
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = Path(__file__).parent
SRC = HERE / "source"
OUT = HERE / "out" / "reels"
TMP = HERE / "out" / "tmp_reels"
W, H = 1080, 1920
FD = HERE / "fonts"
MONT, OSW, SCRIPT = str(FD / "Montserrat[wght].ttf"), str(FD / "Oswald[wght].ttf"), str(FD / "BadScript-Regular.ttf")

WHITE = (255, 255, 255, 255)
GOLD = (233, 211, 140, 255)
RED = (226, 36, 52, 255)
YELLOW = (247, 206, 70, 255)

# Видеодағы бұрынғы мәтіннің орны (1080x1920 кадрда)
OLD_TEXT = {
    "v1_wet.mp4": (200, 170, 880, 480),
    "v3_mix.mp4": (200, 220, 880, 440),
    "v2_result.mp4": (150, 1540, 930, 1700),
}

# ---- Дауыс мәтіні (A) --------------------------------------------------------
VO = [
    ("hook", "Қызылордалық сұлулар, назар аударыңыздар!"),
    ("gift", "Кірпік ұзартуға жазылыңыз да, қасыңызды сыйлыққа алыңыз!"),
    ("price", "Барлық объем небәрі сегіз мың теңге. Тәжірибелі шебер, сіз қалаған эффект."),
    ("cta", "Орын саны шектеулі, директке жазып үлгеріңіз!"),
]


# ---- Мәтін құралдары ---------------------------------------------------------
def font(path, size, weight=None):
    f = ImageFont.truetype(path, size)
    if weight:
        f.set_variation_by_name(weight)
    return f


def text_size(s, f, stroke=0):
    l, t, r, b = ImageDraw.Draw(Image.new("L", (1, 1))).textbbox((0, 0), s, font=f, stroke_width=stroke)
    return r - l, b - t, l, t


def layer():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def put(im, y, parts, size, path, weight=None, stroke=0, stroke_fill=(0, 0, 0, 255),
        shadow=True, max_w=930, gap=0):
    """parts: [(мәтін, түс), ...] бір жолда, ортасында. Жолдың биіктігін қайтарады."""
    while True:
        f = font(path, size, weight)
        ws = [text_size(s, f, stroke)[0] for s, _ in parts]
        total = sum(ws) + gap * (len(parts) - 1)
        if total <= max_w or size < 24:
            break
        size -= 3
    _, h, _, top = text_size("ҚАЯЁ", f, stroke)
    x = (W - total) / 2
    if shadow:
        sh = layer()
        ds = ImageDraw.Draw(sh)
        xx = x
        for (s, _), w in zip(parts, ws):
            ds.text((xx + 3, y - top + 6), s, font=f, fill=(0, 0, 0, 160), stroke_width=stroke, stroke_fill=(0, 0, 0, 160))
            xx += w + gap
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7)))
    d = ImageDraw.Draw(im)
    for (s, c), w in zip(parts, ws):
        d.text((x, y - top), s, font=f, fill=c, stroke_width=stroke, stroke_fill=stroke_fill)
        x += w + gap
    return h


def save(im, name):
    p = TMP / f"{name}.png"
    im.save(p)
    return p


def gradient(name, y0, y1, a0, a1):
    """Мәтін оқылуы үшін жұмсақ күңгірт градиент."""
    im = layer()
    d = ImageDraw.Draw(im)
    for y in range(y0, y1):
        t = (y - y0) / max(1, y1 - y0)
        d.line([(0, y), (W, y)], fill=(10, 4, 8, int(a0 + (a1 - a0) * t)))
    return save(im, name)


def blur_mask(src, name):
    x0, y0, x1, y1 = OLD_TEXT[src]
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).rounded_rectangle((x0, y0, x1, y1), 60, fill=255)
    m = m.filter(ImageFilter.GaussianBlur(40))
    m = Image.eval(m, lambda v: min(255, v * 2))
    p = TMP / f"{name}.png"
    m.save(p)
    return p


# ---- ffmpeg жинағы -----------------------------------------------------------
GRADE = ("scale=1080:1920:flags=lanczos,fps=30,"
         "eq=contrast=1.05:saturation=1.08:brightness=0.01,unsharp=5:5:0.4,setsar=1")


def render(src, start, dur, mask, layers, out, audio=None, extra_inputs=()):
    """layers: [(png, t_in, t_out, slide_px)] — t_out=None болса соңына дейін."""
    cmd = ["ffmpeg", "-loglevel", "error", "-y", "-ss", str(start), "-t", str(dur), "-i", str(SRC / src),
           "-loop", "1", "-t", str(dur), "-i", str(mask)]
    for p, *_ in layers:
        cmd += ["-loop", "1", "-t", str(dur), "-i", str(p)]
    ai = None
    if audio:
        ai = 2 + len(layers)
        cmd += ["-i", str(audio)]
    fc = [f"[0:v]{GRADE}[base]", "[base]split[b1][b2]",
          "[b2]gblur=sigma=34[bl]", "[1:v]format=gray[mk]", "[bl][mk]alphamerge[blm]",
          "[b1][blm]overlay,fade=in:st=0:d=0.25[v0]"]
    cur = "v0"
    for i, (p, a, b, slide) in enumerate(layers):
        b = dur if b is None else b
        fades = f"fade=in:st={a}:d=0.3:alpha=1"
        if b < dur:
            fades += f",fade=out:st={b - 0.25}:d=0.25:alpha=1"
        y = f"'if(lt(t,{a}),0,{slide}*max(0,1-(t-{a})/0.35)*max(0,1-(t-{a})/0.35))'" if slide else "0"
        fc.append(f"[{2 + i}:v]format=rgba,{fades}[l{i}]")
        fc.append(f"[{cur}][l{i}]overlay=x=0:y={y}:eval=frame:enable='between(t,{a},{b})'[v{i + 1}]")
        cur = f"v{i + 1}"
    fc.append(f"[{cur}]fade=out:st={dur - 0.3}:d=0.3,format=yuv420p[vout]")
    maps = ["-map", "[vout]"]
    if ai is not None:
        fc.append(f"[{ai}:a]apad,atrim=0:{dur},afade=out:st={dur - 0.4}:d=0.4[aout]")
        maps += ["-map", "[aout]", "-c:a", "aac", "-b:a", "160k"]
    else:
        maps += ["-an"]
    cmd += ["-filter_complex", ";".join(fc), *maps, "-c:v", "libx264", "-preset", "slow", "-crf", "18",
            "-r", "30", "-movflags", "+faststart", str(out)]
    subprocess.run(cmd, check=True)
    print("  ", out.relative_to(HERE))


# ---- Дауыс -------------------------------------------------------------------
def make_vo():
    """Әр фразаны бөлек жазып, уақытын қайтарады: {key: (start, end)}, файл."""
    model = os.environ.get("PIPER_MODEL")
    times, t, parts = {}, 0.4, []
    lead = TMP / "sil_lead.wav"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=22050:cl=mono",
                    "-t", "0.4", lead], check=True)
    gap = TMP / "sil_gap.wav"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=22050:cl=mono",
                    "-t", "0.3", gap], check=True)
    parts.append(lead)
    for key, text in VO:
        wav = HERE / "voice" / f"vo_{key}.wav"
        if model and not wav.exists():
            wav.parent.mkdir(exist_ok=True)
            subprocess.run(["python3", "-m", "piper", "-m", model, "-s", "3", "--length-scale", "0.92",
                            "--sentence-silence", "0.15", "-f", str(wav)], input=text.encode(), check=True,
                           capture_output=True)
        d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                           "-of", "csv=p=0", str(wav)]))
        times[key] = (t, t + d)
        t += d + 0.3
        parts += [wav, gap]
    lst = TMP / "vo.txt"
    lst.write_text("".join(f"file '{p.resolve()}'\n" for p in parts))
    vo = TMP / "vo_raw.wav"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
                    "-c", "copy", str(vo)], check=True)
    final = HERE / "voice" / "voiceover_kk.wav"
    # дауысты сәл жылыту/тазарту + дыбыс деңгейін теңестіру
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(vo), "-af",
                    "highpass=f=80,equalizer=f=3500:t=q:w=1:g=2,acompressor=threshold=-18dB:ratio=3,"
                    "loudnorm=I=-15:TP=-1.5,aresample=44100", "-ac", "2", str(final)], check=True)
    return times, final


# ---- A: Қас сыйлыққа + дауыс ---------------------------------------------------
def ad_a():
    src = "v3_mix.mp4"
    times, vo = make_vo()
    dur = round(times["cta"][1] + 0.9, 2)
    mask = blur_mask(src, "a_mask")

    top = layer()
    put(top, 250, [("ҚЫЗЫЛОРДАЛЫҚ", WHITE)], 84, MONT, "ExtraBold")
    put(top, 350, [("СҰЛУЛАР!", GOLD)], 84, MONT, "ExtraBold")

    def bottom(lines):
        im = layer()
        y = 1150
        for txt, size, w, col, gap in lines:
            y += put(im, y, [(txt, col)], size, MONT, w) + gap
        return im

    gift = bottom([("ҚАС", 230, "Black", GOLD, 30), ("сыйлыққа", 130, "Regular", WHITE, 34),
                   ("кірпік ұзартуға", 74, "Regular", WHITE, 18), ("жазылғанда", 74, "Regular", WHITE, 0)])
    price = bottom([("БАРЛЫҚ ОБЪЕМ", 86, "ExtraBold", WHITE, 26), ("8 000 ₸", 210, "Black", GOLD, 34),
                    ("тәжірибелі шебер", 62, "Regular", WHITE, 14), ("сіз қалаған эффект", 62, "Regular", WHITE, 0)])
    cta = bottom([("ОРЫН САНЫ", 84, "ExtraBold", WHITE, 18), ("ШЕКТЕУЛІ", 84, "ExtraBold", WHITE, 40),
                  ("Жазылып үлгеріңіз!", 92, "SemiBold", GOLD, 30), ("қас сыйлыққа · 8 000 ₸", 58, "Regular", WHITE, 0)])

    t_gift, t_price, t_cta = times["gift"][0], times["price"][0], times["cta"][0]
    layers = [
        (gradient("a_gtop", 0, 620, 150, 0), 0, None, 0),
        (gradient("a_gbot", 1000, 1920, 0, 200), 0, None, 0),
        (save(top, "a_top"), 0.2, None, 50),
        (save(gift, "a_gift"), t_gift - 0.1, t_price - 0.05, 80),
        (save(price, "a_price"), t_price - 0.1, t_cta - 0.05, 80),
        (save(cta, "a_cta"), t_cta - 0.1, None, 80),
    ]
    render(src, 0.0, min(dur, 15.6), mask, layers, OUT / "A_brows_gift_voiceover_kk.mp4", audio=vo)


# ---- B: АКЦИЯ қызыл ------------------------------------------------------------
def ad_b():
    src = "v1_wet.mp4"
    top = layer()
    put(top, 150, [("АКЦИЯ", RED)], 200, MONT, "Black", stroke=3, stroke_fill=(255, 255, 255, 255))
    put(top, 380, [("КІРПІК ҰЗАРТУ", WHITE)], 76, MONT, "ExtraBold")
    put(top, 475, [("барлық объем · кез келген эффект", WHITE)], 46, MONT, "SemiBold")
    bot = layer()
    put(bot, 1290, [("НЕБӘРІ 8 000 ₸", RED)], 128, MONT, "Black", stroke=3, stroke_fill=(255, 255, 255, 255))
    ImageDraw.Draw(bot).line([(300, 1475), (780, 1475)], fill=(255, 255, 255, 230), width=3)
    put(bot, 1505, [("Орын саны шектеулі", WHITE)], 68, MONT, "Bold")
    put(bot, 1595, [("жазылып үлгеріңіз!", WHITE)], 68, MONT, "Bold")
    layers = [
        (gradient("b_gtop", 0, 700, 170, 0), 0, None, 0),
        (gradient("b_gbot", 1150, 1920, 0, 190), 0, None, 0),
        (save(top, "b_top"), 0.15, None, 60),
        (save(bot, "b_bot"), 1.6, None, 90),
    ]
    render(src, 0.0, 14.0, blur_mask(src, "b_mask"), layers, OUT / "B_akciya_red.mp4")


# ---- C: Тәжірибелі шебер, ақ контур + жазба шрифт -------------------------------
def ad_c():
    src = "v2_result.mp4"
    k = (0, 0, 0, 255)
    l1 = layer()
    put(l1, 1170, [("ТӘЖІРИБЕЛІ ШЕБЕРДЕН", WHITE)], 82, MONT, "Bold", stroke=4, stroke_fill=k)
    put(l1, 1270, [("КІРПІК ҰЗАРТУ", WHITE)], 82, MONT, "Bold", stroke=4, stroke_fill=k)
    l2 = layer()
    put(l2, 1385, [("НЕБӘРІ 8 000 ₸", WHITE)], 104, MONT, "Bold", stroke=4, stroke_fill=k)
    l3 = layer()
    put(l3, 1555, [("Сіз қалаған эффект", WHITE)], 88, SCRIPT, None)
    l4 = layer()
    put(l4, 110, [("Қызылорда", WHITE)], 90, SCRIPT, None)
    put(l4, 225, [("ЖАЗЫЛЫП ҮЛГЕРІҢІЗ!", WHITE)], 62, MONT, "Bold", stroke=3, stroke_fill=k)
    layers = [
        (gradient("c_gbot", 1050, 1920, 0, 150), 0, None, 0),
        (save(l1, "c_l1"), 0.2, None, 60),
        (save(l2, "c_l2"), 1.0, None, 60),
        (save(l3, "c_l3"), 1.8, None, 40),
        (gradient("c_gtop", 0, 450, 140, 0), 6.5, None, 0),
        (save(l4, "c_l4"), 6.8, None, 50),
    ]
    render(src, 0.0, 13.6, blur_mask(src, "c_mask"), layers, OUT / "C_top_master.mp4")


# ---- D: тар шрифт + сары баға ---------------------------------------------------
def ad_d():
    src = "v1_wet.mp4"
    top = layer()
    put(top, 175, [("АКЦИЯ", WHITE)], 150, OSW, "Bold")
    put(top, 365, [("қызылордалық сұлуларға", YELLOW)], 86, SCRIPT, None)
    bot = layer()
    put(bot, 1330, [("КІРПІК ҰЗАРТУ ", WHITE), ("8 000 ₸", YELLOW)], 92, OSW, "Bold")
    put(bot, 1450, [("БАРЛЫҚ ОБЪЕМ, ", WHITE), ("КЕЗ КЕЛГЕН ЭФФЕКТ", YELLOW)], 70, OSW, "SemiBold")
    put(bot, 1560, [("Директке жазыңыз · орын шектеулі", WHITE)], 50, OSW, "Medium")
    layers = [
        (gradient("d_gtop", 0, 650, 160, 0), 0, None, 0),
        (gradient("d_gbot", 1150, 1920, 0, 190), 0, None, 0),
        (save(top, "d_top"), 0.15, None, 60),
        (save(bot, "d_bot"), 1.2, None, 80),
    ]
    render(src, 16.0, 14.0, blur_mask(src, "d_mask"), layers, OUT / "D_yellow_promo.mp4")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    TMP.mkdir(parents=True, exist_ok=True)
    print("Reels:")
    ad_a()
    ad_b()
    ad_c()
    ad_d()


if __name__ == "__main__":
    main()

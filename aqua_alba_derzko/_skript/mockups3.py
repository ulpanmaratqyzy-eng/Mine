import sys, os, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gfx3 import *
import gfx
from PIL import Image, ImageFilter, ImageEnhance, ImageDraw
D = os.path.dirname(os.path.abspath(__file__)); S = os.path.dirname(D)
OUT = '/home/user/Mine/aqua_alba_derzko/maketter'; os.makedirs(OUT, exist_ok=True)
BLUR = {'a3': [(200, 530), (1350, 1650)], 'a2': [(1370, 1570)], 'a4': [(200, 520)]}

def frame(src, t):
    p = f'{D}/work/mk_{src}_{t}.png'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', f'{S}/m/src/{src}.mp4', '-frames:v', '1', '-vf', 'scale=1080:1920', p], check=True)
    im = Image.open(p).convert('RGBA')
    for y0, y1 in BLUR.get(src, []):
        im.paste(im.crop((0, y0, 1080, y1)).filter(ImageFilter.GaussianBlur(40)), (0, y0))
    im = ImageEnhance.Color(im).enhance(1.2); shade(im); return im

def save(im, n):
    check_safe(n); im.convert('RGB').save(f'{OUT}/{n}.jpg', quality=93); print('saved', n)

def phone_bar(im, y=1300):
    d = ImageDraw.Draw(im)
    d.rectangle([90, y, 990, y + 120], fill=(37, 211, 102)); d.rectangle([90, y + 120, 990, y + 130], fill=BK)
    d.text((W / 2, y + 62), 'WhatsApp ' + WA_PHONE, font=fit('WhatsApp ' + WA_PHONE, F_BLACK, 840, 58), fill=WH, anchor='mm', stroke_width=3, stroke_fill=BK)
    reg('phone', (90, y, 990, y + 130))

# 1 STOP card + offer
im = card([('СТОП!', 220, RD, False), ('Ата-анаңыз', 110, None, False), ('соңғы рет қашан', 90, None, False), ('ДЕМАЛДЫ?', 130, None, True)], footer=False, cy=740)
sticker(im, '25% ЖЕҢІЛДІК • 5 КҮН 90 000 ₸', 1210, bg=BK, fg=Y, size=46, rot=2); phone_bar(im, 1320)
save(im, 'D1_stories_STOP_KZ')
# 2 18000
im = card([('18 000 ₸', 200, None, False), ('ТӘУЛІГІНЕ', 110, None, True), ('Иә, дұрыс оқыдыңыз', 72, None, False)], bg=BK, fg=Y, footer=False, cy=740)
sticker(im, 'ЕМ • ТАМАҚ • ОРЫН • КИНО — БӘРІ ІШІНДЕ', 1210, size=40, rot=-2); phone_bar(im, 1320)
save(im, 'D2_stories_18000_KZ')
# 3 photo + caption
im = frame('a4', 10); bug(im); caption(im, 'Шипажайда *зерігеді* деп кім айтты?', y=620)
stamp(im, '-25%', 'ЖЕҢІЛДІК', 800, 1110, size=90); phone_bar(im, 1320)
save(im, 'D3_stories_zerigu_KZ')
# 4 New Year
im = card([('Жаңа жылға', 110, None, False), ('тағы ТЕЛЕФОН', 110, None, False), ('сыйлайсыз ба?', 100, None, True), ('ДЕНСАУЛЫҚ СЫЙЛАҢЫЗ!', 90, RD, False)], footer=False, cy=740)
sticker(im, '7 КҮН — 126 000 ₸, БӘРІ ІШІНДЕ', 1210, bg=BK, fg=Y, size=44, rot=2); phone_bar(im, 1320)
save(im, 'D4_stories_zhana_zhyl_KZ')
# 5 end card as static
save(end_card(), 'D5_stories_OILANBA_ZHAZ_KZ')
# 6 RU
im = card([('СТОП!', 220, RD, False), ('Когда ваши', 100, None, False), ('родители', 110, None, False), ('ОТДЫХАЛИ?', 120, None, True)], footer=False, cy=740)
sticker(im, 'СКИДКА 25% • 5 ДНЕЙ 90 000 ₸', 1210, bg=BK, fg=Y, size=46, rot=2); phone_bar(im, 1320)
save(im, 'D6_stories_STOP_RU')

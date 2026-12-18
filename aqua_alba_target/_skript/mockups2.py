import sys, os, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gfx2 import *
import gfx
from PIL import Image, ImageFilter, ImageEnhance

S = os.path.dirname(os.path.abspath(__file__))
OUT = '/home/user/Mine/aqua_alba_target/maketter'
os.makedirs(OUT, exist_ok=True)
BLUR = {'a3': [(200, 530), (1350, 1650)], 'a2': [(1370, 1570)], 'a4': [(200, 520)]}


def frame(src, t, h=1920, top=None):
    p = f'{S}/work/mk_{src}_{t}.png'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', f'{S}/src/{src}.mp4', '-frames:v', '1',
                    '-vf', 'scale=1080:1920', p], check=True)
    im = Image.open(p).convert('RGBA')
    for y0, y1 in BLUR.get(src, []):
        im.paste(im.crop((0, y0, 1080, y1)).filter(ImageFilter.GaussianBlur(40)), (0, y0))
    im = ImageEnhance.Color(im).enhance(1.12)
    vignette(im)
    if h != 1920:
        top = (1920 - h) // 2 if top is None else top
        im = im.crop((0, top, 1080, top + h))
    return im


def save(im, name):
    check_safe(name)
    im.convert('RGB').save(f'{OUT}/{name}.jpg', quality=93)
    print('saved', name)


# 1 Stories: price
im = frame('a3', 31); dim(im, 80)
header(im); hook(im, 'Манкенттегі шипажайда *25% жеңілдік!*', y=390, size=66)
price_badge(im, y=720); sale_sticker(im, 880, 730, 88); cta(im, y=1230)
save(im, 'M1_stories_25_zhenildik_KZ')

# 2 Stories: included
im = frame('a3', 67); dim(im, 90)
header(im); title_tag(im, 'ЖОЛДАМАҒА КІРЕДІ:', 390, size=46)
for i, s in enumerate(['4 мезгіл дәмді тамақ', '40-тан аса ем түрі', 'Жайлы жатын орын', 'Күтіп алу трансфері',
                       'Кино, концерт, сыйлықты ойындар', 'Бильярд, теннис, жаттығу залы']):
    list_item(im, s, 505 + i * 106, h=94)
ribbon(im, '7 күн — 126 000 ₸', 1150, size=44)
cta(im, y=1260) if False else None
f = font(F_BLACK, 50); text(im, (W / 2, 1320), 'WhatsApp: ' + WA_PHONE, f, fill=WHITE, stroke=4)
text(im, (W / 2, 1385), 'Қоңырау: ' + CALL_PHONE, font(F_XB, 40), fill=(230, 255, 240), stroke=3)
save(im, 'M2_stories_ishine_kiredi_KZ')

# 3 Stories: 40 procedures
im = frame('a3', 45); dim(im, 100)
header(im); title_tag(im, '40-ТАН АСА ЕМ ТҮРІ', 390, size=48)
y = chips(im, ['Озонотерапия', 'Массаж', 'Фитобочка', 'Тұзды бөлме', 'Ингаляция', 'Парафин', 'Магнит терапия',
               'Су процедурасы', 'Электрофорез', 'Дарсонваль', 'Биоптрон', 'Қан тазарту (ВЛОК)', 'УВЧ', 'SMAS лифтинг'], 515)
ribbon(im, 'Барлығы жолдама бағасының ішінде!', y + 20, size=40)
text(im, (W / 2, y + 160), 'WhatsApp: ' + WA_PHONE, font(F_BLACK, 50), fill=WHITE, stroke=4)
save(im, 'M3_stories_40_em_KZ')

# 4 Stories: New Year
im = frame('a4', 9); dim(im, 90)
header(im); ny_badge(im, y=470)
hook(im, 'Ата-анаңызға *денсаулық* сыйлаңыз!', y=850, size=60)
ribbon(im, '7 күн — 126 000 ₸, бәрі кіреді', 1140, size=42)
cta(im, y=1250) if False else None
text(im, (W / 2, 1320), 'WhatsApp: ' + WA_PHONE, font(F_BLACK, 50), fill=WHITE, stroke=4)
text(im, (W / 2, 1385), 'Қоңырау: ' + CALL_PHONE, font(F_XB, 40), fill=(230, 255, 240), stroke=3)
save(im, 'M4_stories_zhana_zhyl_KZ')

# 5 Feed 1080x1350 price
gfx.SAFE = (60, 60, 1020, 1290)
im = frame('a3', 31, h=1350); dim(im, 85)
header(im, y=70); hook(im, 'Манкенттегі шипажай', y=175, size=58)
price_badge(im, y=360); sale_sticker(im, 890, 370, 80)
for i, s in enumerate(['4 мезгіл дәмді тамақ', '40-тан аса ем түрі', 'Кино, концерт, ойындар']):
    list_item(im, s, 850 + i * 104, h=92)
text(im, (W / 2, 1220), 'WhatsApp: ' + WA_PHONE, font(F_BLACK, 46), fill=WHITE, stroke=4)
save(im, 'M5_lenta_25_zhenildik_KZ')

# 6 Feed 1080x1350 service hook
im = frame('a2', 9, h=1350, top=200); dim(im, 90)
header(im, y=70); hook(im, 'Осындай сервисті *қай шипажайдан* көрдіңіз?!', y=175, size=60)
day_price(im, y=520)
ribbon(im, 'Ем, тамақ, кино, концерт — бәрі кіреді', 870, size=38)
text(im, (W / 2, 1100), 'WhatsApp: ' + WA_PHONE, font(F_BLACK, 46), fill=WHITE, stroke=4)
text(im, (W / 2, 1165), 'Қоңырау: ' + CALL_PHONE, font(F_XB, 38), fill=(230, 255, 240), stroke=3)
save(im, 'M6_lenta_servis_KZ')

# 7 Feed RU
im = frame('a3', 31, h=1350); dim(im, 85)
header(im, y=70, lang='ru'); hook(im, 'Санаторий в Манкенте', y=175, size=58)
price_badge(im, y=360, lang='ru'); sale_sticker(im, 890, 370, 80, lang='ru')
for i, s in enumerate(['Вкусное 4-разовое питание', 'Более 40 видов лечения', 'Кино, концерты, игры с призами']):
    list_item(im, s, 850 + i * 104, h=92)
text(im, (W / 2, 1220), 'WhatsApp: ' + WA_PHONE, font(F_BLACK, 46), fill=WHITE, stroke=4)
save(im, 'M7_lenta_skidka_RU')

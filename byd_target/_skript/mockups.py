import sys, os, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gfx import *
from PIL import Image, ImageFilter, ImageEnhance

S = os.path.dirname(os.path.abspath(__file__))
OUT = '/home/user/Mine/byd_target/maketter'
os.makedirs(OUT, exist_ok=True)
BLUR = {'v1': [(0, 600), (1540, 1880)], 'v2': [(140, 460)]}


def frame(src, t, h=1920):
    p = f'{S}/work/mk_{src}_{t}.png'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', f'{S}/src/{src}.mp4', '-frames:v', '1',
                    '-vf', 'scale=1080:1920', p], check=True)
    im = Image.open(p).convert('RGBA')
    for y0, y1 in BLUR.get(src, []):
        im.paste(im.crop((0, y0, 1080, y1)).filter(ImageFilter.GaussianBlur(40)), (0, y0))
    im = ImageEnhance.Color(im).enhance(1.12)
    if h != 1920:
        top = (1920 - h) // 2 if src != 'v7' else 300
        im = im.crop((0, top, 1080, top + h))
    return im


def save(im, name):
    check_safe(name)
    im.convert('RGB').save(f'{OUT}/{name}.jpg', quality=93)
    print('saved', name)


# 1. Stories: price + CTA
im = frame('v1', 36); dim(im, 70)
header(im); hook(im, 'Өзбекстандағы шипажай — *бәрі бағаның ішінде!*', y=390, size=70)
price_badge(im, y=740); cta(im, y=1250)
save(im, 'M1_stories_baga_KZ')

# 2. Stories: what's included
im = frame('v3', 2); dim(im, 90)
header(im); title_tag(im, 'БАҒАҒА КІРЕДІ:', 390, size=46)
for i, s in enumerate(['Дәрігер кеңесі және 30-дан аса ем түрі', 'Жайлы бөлме және 4 мезгіл тамақ',
                       'Шипажайға дейін трансфер', 'Ташкентке экскурсия', 'Таңғы жаттығу және кешкі дискотека']):
    list_item(im, s, 510 + i * 112)
ribbon(im, 'Вокзалдан 24/7 күтіп аламыз!', 1100, size=46)
cta(im, y=1250)
save(im, 'M2_stories_ishine_kiredi_KZ')

# 3. Stories: New Year gift
im = frame('v1', 39); dim(im, 80)
header(im); ny_badge(im, y=470)
hook(im, 'Ата-анаңызға *денсаулық* сыйлаңыз!', y=850, size=60)
ribbon(im, '20 000 ₸ / тәулік — бәрі кіреді', 1140, size=44)
cta(im, y=1275)
save(im, 'M3_stories_zhana_zhyl_KZ')

# 4. Stories: review
im = frame('v7', 8); dim(im, 40)
header(im); quote_card(im, 'Ата-анаңыз да *осылай демалып*, рахмет айтсын!', 400, size=54)
ribbon(im, '20 000 ₸ / тәулік — бәрі кіреді', 1110, size=44)
cta(im, y=1250)
save(im, 'M4_stories_otzyv_KZ')

# 5. Feed 1080x1350: price (KZ)
import gfx
gfx.SAFE = (60, 60, 1020, 1290)
im = frame('v1', 36, h=1350); dim(im, 80)
header(im, y=70); hook(im, 'Өзбекстандағы шипажай', y=175, size=58)
price_badge(im, y=380)
for i, s in enumerate(['Дәрігер кеңесі және 30-дан аса ем түрі', 'Жайлы бөлме және 4 мезгіл тамақ', 'Вокзалдан 24/7 күтіп аламыз']):
    list_item(im, s, 830 + i * 108, h=94)
ft = font(F_BLACK, 46)
text(im, (W / 2, 1210), 'WhatsApp: +7 771 662 93 80', ft, fill=WHITE, stroke=4)
reg('wa', (W / 2 - tw(ft, 'WhatsApp: +7 771 662 93 80') / 2, 1180, W / 2 + tw(ft, 'WhatsApp: +7 771 662 93 80') / 2, 1240))
save(im, 'M5_lenta_baga_KZ')

# 6. Feed 1080x1350: New Year (KZ)
im = frame('v2', 4, h=1350); dim(im, 90)
header(im, y=70); ny_badge(im, y=250)
hook(im, 'Ата-анаңызға *денсаулық* сыйлаңыз!', y=640, size=64)
ribbon(im, '20 000 ₸ / тәулік — бәрі кіреді', 900, size=44)
text(im, (W / 2, 1150), 'WhatsApp: +7 771 662 93 80', ft, fill=WHITE, stroke=4)
save(im, 'M6_lenta_zhana_zhyl_KZ')

# 7. Feed 1080x1350: RU all inclusive
im = frame('v1', 36, h=1350); dim(im, 80)
header(im, y=70, lang='ru'); hook(im, 'Санаторий в Узбекистане', y=175, size=56)
price_badge(im, y=380, lang='ru')
for i, s in enumerate(['Консультация врача и 30+ видов лечения', 'Уютный номер и 4-разовое питание', 'Встретим на вокзале 24/7']):
    list_item(im, s, 830 + i * 108, h=94)
text(im, (W / 2, 1210), 'WhatsApp: +7 771 662 93 80', ft, fill=WHITE, stroke=4)
save(im, 'M7_lenta_vse_vklyucheno_RU')

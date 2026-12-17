import sys, os, subprocess, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gfx import *
from PIL import Image

S = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/home/user/Mine/byd_target'
ONLY = sys.argv[2].split(',') if len(sys.argv) > 2 else None
os.makedirs(OUT, exist_ok=True)
WORK = f'{S}/work'; os.makedirs(WORK, exist_ok=True)

BLUR = {'v1': [(0, 600), (1540, 1880)], 'v2': [(140, 460)]}
MUS = {k: f'{S}/music/m{k}.mp3' for k in ['801', '1072', '840', '3', '866', '505', '691']}


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        print(r.stderr[-3000:]); raise SystemExit(1)


def make_seg(src, ss, dur, path):
    vf = ['scale=1080:1920:force_original_aspect_ratio=increase', 'crop=1080:1920', 'setsar=1', 'fps=30',
          'eq=saturation=1.12:contrast=1.04']
    chain = ','.join(vf)
    blurs = BLUR.get(src, [])
    if blurs:
        fc = f'[0:v]{chain}[b0];'
        cur = 'b0'
        for i, (y0, y1) in enumerate(blurs):
            h = y1 - y0
            fc += f'[{cur}]split[m{i}][c{i}];[c{i}]crop=1080:{h}:0:{y0},boxblur=40:3[k{i}];[m{i}][k{i}]overlay=0:{y0}[b{i+1}];'
            cur = f'b{i+1}'
        fc = fc.rstrip(';')
        vargs = ['-filter_complex', fc, '-map', f'[{cur}]', '-map', '0:a']
    else:
        vargs = ['-vf', chain, '-map', '0:v', '-map', '0:a']
    run(['ffmpeg', '-v', 'error', '-y', '-ss', str(ss), '-t', str(dur), '-i', f'{S}/src/{src}.mp4', *vargs,
         '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p',
         '-c:a', 'aac', '-ar', '44100', '-ac', '2', '-b:a', '160k', path])


def build(name, segs, layers, audio='music', music='801', snow=False, music_vol=1.0):
    if ONLY and name.split('_')[0] not in ONLY:
        return
    print('==', name)
    tag = name.split('_')[0]
    parts = []
    for i, (src, ss, dur) in enumerate(segs):
        p = f'{WORK}/{tag}_s{i}.mp4'
        make_seg(src, ss, dur, p); parts.append(p)
    lst = f'{WORK}/{tag}_list.txt'
    open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
    base = f'{WORK}/{tag}_base.mp4'
    run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', base])
    D = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', base]))
    # render layers
    inputs = ['-i', base]
    fc = []
    cur = '0:v'
    idx = 1
    for li, (t0, t1, fn, anim) in enumerate(layers):
        t1 = min(t1, D + 1)
        img = canvas(); fn(img)
        check_safe(f'{name} L{li}')
        png = f'{WORK}/{tag}_L{li}.png'; img.save(png)
        inputs += ['-loop', '1', '-framerate', '30', '-t', f'{D:.3f}', '-i', png]
        fo = f',fade=t=out:st={t1 - 0.3:.2f}:d=0.3:alpha=1' if t1 < D else ''
        fc.append(f'[{idx}:v]format=rgba,fade=t=in:st={t0:.2f}:d=0.35:alpha=1{fo}[l{idx}]')
        yexp = f"if(lt(t,{t0}),0,40*pow(max(0,1-(t-{t0})/0.4),2))" if anim == 'up' else '0'
        fc.append(f"[{cur}][l{idx}]overlay=x=0:y='{yexp}':eval=frame:enable='between(t,{t0},{t1})'[v{idx}]")
        cur = f'v{idx}'; idx += 1
    if snow:
        inputs += ['-stream_loop', '-1', '-i', f'{S}/snow.mov']
        fc.append(f'[{idx}:v]scale=1080:1920,format=rgba,colorchannelmixer=aa=0.85[sn]')
        fc.append(f'[{cur}][sn]overlay=0:0:shortest=1[vs]')
        cur = 'vs'; idx += 1
    fc.append(f'[{cur}]format=yuv420p[vout]')
    fo_st = max(0, D - 1.5)
    if audio in ('music', 'mix'):
        inputs += ['-i', MUS[music]]
        mu = f'[{idx}:a]atrim=0:{D:.3f},asetpts=N/SR/TB,afade=t=in:d=0.4,afade=t=out:st={fo_st:.2f}:d=1.5'
        if audio == 'music':
            fc.append(f'{mu},volume={music_vol},loudnorm=I=-15:TP=-1.5:LRA=11[aout]')
        else:
            fc.append(f'{mu},volume=0.14[mu]')
            fc.append(f'[0:a]loudnorm=I=-15:TP=-1.5:LRA=11[or]')
            fc.append(f'[or][mu]amix=inputs=2:normalize=0:duration=first[aout]')
    else:
        fc.append(f'[0:a]loudnorm=I=-15:TP=-1.5:LRA=11,afade=t=out:st={fo_st:.2f}:d=1.5[aout]')
    out = f'{OUT}/{name}.mp4'
    run(['ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', ';'.join(fc), '-map', '[vout]', '-map', '[aout]',
         '-t', f'{D:.3f}', '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-profile:v', 'high',
         '-pix_fmt', 'yuv420p', '-r', '30', '-c:a', 'aac', '-b:a', '160k', '-ar', '44100', '-movflags', '+faststart', out])
    print(f'   -> {out} ({D:.1f}s, {os.path.getsize(out) / 1e6:.1f} MB)')


# ------------------------------------------------------------------ helpers
KZ_ITEMS = ['Дәрігер кеңесі және 30-дан аса ем түрі', 'Жайлы бөлме және 4 мезгіл тамақ',
            'Шипажайға дейін трансфер', 'Ташкентке экскурсия', 'Таңғы жаттығу және кешкі дискотека']
RU_ITEMS = ['Консультация врача и 30+ видов лечения', 'Уютный номер и 4-разовое питание',
            'Трансфер до санатория', 'Экскурсия по Ташкенту', 'Утренняя зарядка и вечерняя дискотека']


def L(t0, t1, fn, anim='up'):
    return (t0, t1, fn, anim)


def hdr(lang='kz'):
    return L(0, 999, lambda im: header(im, lang=lang), 'none')


def items_layers(t0, t_end, items, y=560, title='БАҒАҒА КІРЕДІ:', step=1.3):
    out = []
    if title:
        out.append(L(t0, t_end, lambda im, t=title: title_tag(im, t, y - 118, size=44)))
    for i, s in enumerate(items):
        out.append(L(t0 + 0.4 + i * step, t_end, lambda im, s=s, i=i: list_item(im, s, y + i * 114)))
    return out


def end_card(t0, lang='kz', sub=None, top=None):
    sub = sub or ('Желтоқсанның соңына дейін ғана!' if lang == 'kz' else 'Только до конца декабря!')
    return [L(t0, 999, lambda im: dim(im, 125), 'none'),
            L(t0 + 0.15, 999, lambda im: price_badge(im, y=420, lang=lang, top=top)),
            L(t0 + 0.6, 999, lambda im: cta(im, y=1010, lang=lang, sub=sub))]


def H(spec, y=420, size=72, **kw):
    return lambda im: hook(im, spec, y=y, size=size, **kw)


def total(segs):
    return sum(s[2] for s in segs)


# ------------------------------------------------------------------ videos
def v01():
    segs = [('v1', 35, 3), ('v3', 0, 2.5), ('v3', 9.3, 2.5), ('v1', 10.5, 3), ('v4', 0, 2.5), ('v2', 2, 3),
            ('v1', 27, 3), ('v5', 13.6, 2.5), ('v1', 37.5, 4.5)]
    D = total(segs)
    lay = [hdr(), L(0.1, 3.6, H('Өзбекстандағы шипажай — *бәрі бағаның ішінде!*'))]
    lay += items_layers(3.6, 16.4, KZ_ITEMS, y=560)
    lay += [L(16.5, 20.4, lambda im: ribbon(im, 'Вокзалдан 24/7 күтіп аламыз!', 440, sub='Шипажайға дейін өзіміз жеткіземіз'))]
    lay += end_card(D - 4.4)
    build('01_bari_kiredi_KZ', segs, lay, music='801')


def v02():
    segs = [('v1', 0, 42.6)]
    D = total(segs)
    lay = [hdr(), L(0.1, 5.5, lambda im: price_badge(im, y=420))]
    lay += items_layers(5.6, 25.5, KZ_ITEMS, y=540, step=3.2)
    lay += [L(26.0, 31.8, lambda im: ribbon(im, 'Вокзалдан 24/7 күтіп аламыз!', 440, sub='Шипажайға дейін өзіміз жеткіземіз')),
            L(32.0, 37.8, H('Бір баға: *ем, тамақ, бөлме, трансфер*'))]
    lay += end_card(D - 4.6)
    build('02_23500_ornyna_20000_KZ_dauyspen', segs, lay, audio='orig')


def v03():
    segs = [('v1', 26.2, 6), ('v1', 32.2, 5), ('v1', 10.5, 3.5), ('v5', 14, 3), ('v1', 38, 4.5)]
    D = total(segs)
    lay = [hdr(), L(0.1, 3.4, H('Өзбекстанға жол алыс па? *Уайымдамаңыз!*')),
           L(3.5, 11.3, lambda im: ribbon(im, 'Вокзалдан 24/7 КҮТІП АЛАМЫЗ!', 440, size=50, sub='Шипажайға дейін өзіміз жеткіземіз')),
           L(11.4, 17.4, H('Жайлы бөлме, 4 мезгіл тамақ, *30-дан аса ем түрі*'))]
    lay += end_card(D - 4.4)
    build('03_kutip_alamyz_KZ', segs, lay, music='1072')


def v04():
    segs = [('v3', 0, 18.2), ('v4', 14, 4)]
    D = total(segs)
    lay = [hdr(), L(0.1, 4, H('Бел, буын, қан қысымы *мазалай ма?*')),
           L(4.1, 10.8, lambda im: title_tag(im, '30-ДАН АСА ЕМ ТҮРІ', 440, size=56)),
           L(10.9, 17.8, H('Барлығы *дәрігер бақылауымен*', size=66))]
    lay += end_card(D - 4.2)
    build('04_30_em_turi_KZ', segs, lay, music='840')


def v05():
    segs = [('v4', 0, 17.8), ('v1', 37, 4.4)]
    D = total(segs)
    lay = [hdr(), L(0.1, 4, H('Арқа мен мойын *ауырып жүр ме?*')),
           L(4.1, 10.8, lambda im: title_tag(im, 'МАССАЖ • БАНКА • ФИЗИОЕМ', 440, size=46)),
           L(10.9, 17.6, lambda im: ribbon(im, 'Бәрі 20 000 ₸ ішінде!', 440, size=56, sub='Тәулігіне — ем, тамақ, бөлме'))]
    lay += end_card(D - 4.2)
    build('05_massazh_em_KZ', segs, lay, music='3')


def v06():
    segs = [('v2', 0, 13.8), ('v5', 13.5, 4.9)]
    D = total(segs)
    lay = [hdr(), L(0.1, 3.8, H('Мұнда *зерікпейсіз!*', y=470, size=84))]
    lay += items_layers(3.9, 13.9, ['Таңғы жаттығу', 'Кешкі дискотека', 'Ташкентке экскурсия', 'Жаңа достар, жақсы көңіл-күй'],
                        y=600, title='ДЕМАЛЫС ТА БАҒАҒА КІРЕДІ', step=1.5)
    lay += end_card(D - 4.6)
    build('06_zerikpeysiz_KZ', segs, lay, music='840')


def v07():
    segs = [('v5', 0, 18.4), ('v1', 37, 4)]
    D = total(segs)
    lay = [hdr(), L(0.1, 4.4, H('Әр қонақты *дәрігер* қарайды'))]
    lay += items_layers(4.5, 17.8, ['Дәрігер кеңесі — бағаның ішінде', 'Қан қысымы мен оттегі тексеріледі',
                                    'Сізге лайық ем тағайындалады'], y=560, title='ДЕНСАУЛЫҚҚА ҚАМҚОРЛЫҚ', step=2.0)
    lay += end_card(D - 4.0)
    build('07_dariger_KZ', segs, lay, music='1072')


def v08():
    segs = [('v6', 0, 37.1)]
    D = total(segs)
    lay = [hdr(), L(0.1, 4.5, H('Шипажайдың *ішін* көрсетейік!'))]
    lay += items_layers(5, 17.8, ['Жайлы бөлме', '4 мезгіл тамақ', '30-дан аса ем түрі'], y=560, step=2.2)
    lay += [L(18.5, 25.3, lambda im: ribbon(im, 'Дәрігер кеңесі бағаның ішінде', 440, size=46)),
            L(25.5, 31.8, lambda im: price_badge(im, y=420))]
    lay += end_card(D - 5)
    build('08_shipazhay_ishi_KZ_dauyspen', segs, lay, audio='orig')


def v09():
    segs = [('v1', 35, 4), ('v2', 2, 3), ('v3', 0, 3), ('v4', 14, 3), ('v5', 14, 3), ('v1', 10.5, 3), ('v1', 38, 4.6)]
    D = total(segs)
    lay = [hdr(), L(0.1, 5, lambda im: ny_badge(im, y=470)),
           L(5.1, 10, H('Ата-анаңызға *денсаулық* сыйлаңыз!', size=76)),
           L(10.1, 15.2, H('Өзбекстандағы шипажайға жолдама — *ең жақсы сыйлық!*')),
           L(15.3, 19, lambda im: ribbon(im, 'Ем, тамақ, бөлме, трансфер — бәрі кіреді', 440, size=40))]
    lay += end_card(D - 4.6, sub='Жаңа жылға дейін брондап үлгеріңіз!')
    build('09_zhana_zhyl_syilyk_1_KZ', segs, lay, music='866', snow=True)


def v10():
    segs = [('v2', 0, 13.8), ('v3', 13.7, 4.5), ('v1', 36, 4.4)]
    D = total(segs)
    lay = [hdr(), L(0.1, 4.4, H('Жаңа жылды *жаңа күшпен* қарсы алыңыз!', y=470)),
           L(4.5, 9, lambda im: ny_badge(im, y=470))]
    lay += items_layers(9.1, 18.2, KZ_ITEMS, y=560, step=1.0)
    lay += end_card(D - 4.4, sub='Жаңа жылға дейін брондап үлгеріңіз!')
    build('10_zhana_zhyl_syilyk_2_KZ', segs, lay, music='505', snow=True)


def v11():
    segs = [('v7', 0, 32.4)]
    D = total(segs)
    lay = [hdr(), L(0.1, 5.8, H('Қонағымыздың *шынайы пікірі*', y=390, size=64)),
           L(5.9, 27.2, lambda im: quote_card(im, 'Сіз де *осылай* демалыңыз!', 400, size=60))]
    lay += end_card(D - 5)
    build('11_otzyv_siz_de_osylay_KZ', segs, lay, audio='orig')


def v12():
    segs = [('v7', 0, 32.4)]
    D = total(segs)
    lay = [hdr(), L(0.1, 14, lambda im: quote_card(im, 'Ата-анаңыз да *осылай демалып*, рахмет айтсын!', 400, size=54)),
           L(14.1, 27.2, H('Жаңа жылға ата-анаңызға *осындай демалыс* сыйлаңыз!', y=400, size=58))]
    lay += end_card(D - 5, sub='Жаңа жылға дейін брондап үлгеріңіз!')
    build('12_otzyv_ata_ana_rahmet_KZ', segs, lay, audio='mix', music='866', snow=True)


def v13():
    cuts = [('v1', 35), ('v3', 2), ('v4', 1), ('v2', 6), ('v5', 15), ('v3', 15), ('v4', 5), ('v1', 11), ('v2', 10),
            ('v5', 1), ('v1', 28), ('v3', 8)]
    segs = [(s, t, 1.3) for s, t in cuts] + [('v1', 38, 4.5)]
    D = total(segs)
    lay = [hdr(), L(0.1, 3.5, H('*Желтоқсанның соңына дейін* ғана!', size=76)),
           L(3.6, 9.0, lambda im: price_badge(im, y=420))]
    lay += items_layers(9.1, 15.5, KZ_ITEMS, y=560, step=0.9)
    lay += end_card(D - 4.5)
    build('13_zhedel_aktsiya_KZ', segs, lay, music='840')


def v14():
    segs = [('v1', 35, 3), ('v4', 0, 2.5), ('v3', 0, 2.5), ('v1', 10.5, 3), ('v3', 9.3, 2.5), ('v2', 6, 3),
            ('v1', 27, 3), ('v5', 13.6, 2.5), ('v1', 37.5, 4.5)]
    D = total(segs)
    lay = [hdr('ru'), L(0.1, 3.6, H('Санаторий в Узбекистане — *всё включено!*'))]
    lay += items_layers(3.6, 16.4, RU_ITEMS, y=560, title='В СТОИМОСТЬ ВХОДИТ:')
    lay += [L(16.5, 20.4, lambda im: ribbon(im, 'Встретим на вокзале 24/7!', 440, sub='Сами довезём до санатория'))]
    lay += end_card(D - 4.4, lang='ru')
    build('14_vse_vklyucheno_RU', segs, lay, music='691')


def v15():
    segs = [('v7', 0, 32.4)]
    D = total(segs)
    lay = [hdr('ru'), L(0.1, 14, lambda im: quote_card(im, 'Отдыхайте *так же*, как наши гости!', 400, size=58)),
           L(14.1, 27.2, lambda im: quote_card(im, 'Пусть ваши родители тоже *так отдохнут* и скажут спасибо!', 400, size=52))]
    lay += end_card(D - 5, lang='ru')
    build('15_otzyv_roditeli_RU', segs, lay, audio='orig')


for f in [v01, v02, v03, v04, v05, v06, v07, v08, v09, v10, v11, v12, v13, v14, v15]:
    f()

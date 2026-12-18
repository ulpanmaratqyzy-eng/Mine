import sys, os, subprocess, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'm'))
from gfx2 import *
from PIL import Image

S = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/home/user/Mine/byd_target'
ONLY = sys.argv[2].split(',') if len(sys.argv) > 2 else None
os.makedirs(OUT, exist_ok=True)
WORK = f'{S}/m/work'; os.makedirs(WORK, exist_ok=True)

BLUR = {'a3': [(200, 530), (1350, 1650)], 'a2': [(1370, 1570)], 'a4': [(200, 520)]}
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
    run(['ffmpeg', '-v', 'error', '-y', '-ss', str(ss), '-t', str(dur), '-i', f'{S}/m/src/{src}.mp4', *vargs,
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
KZ_ITEMS = ['4 мезгіл дәмді тамақ', '40-тан аса ем түрі', 'Жайлы жатын орын', 'Күтіп алу трансфері',
            'Кино, концерт, сыйлықты ойындар', 'Бильярд, теннис, жаттығу залы']
RU_ITEMS = ['Вкусное 4-разовое питание', 'Более 40 видов лечения', 'Уютный номер', 'Встреча и трансфер',
            'Кино, концерты, игры с призами', 'Бильярд, теннис, тренажёрный зал']
PROCS = ['Озонотерапия', 'Массаж', 'Фитобочка', 'Тұзды бөлме', 'Ингаляция', 'Парафин', 'Магнит терапия',
         'Су процедурасы', 'Электрофорез', 'Дарсонваль', 'Биоптрон', 'Қан тазарту (ВЛОК)']


def L(t0, t1, fn, anim='up'):
    return (t0, t1, fn, anim)


def hdr(lang='kz'):
    return L(0, 999, lambda im: (vignette(im), header(im, lang=lang)), 'none')


def items_layers(t0, t_end, items, y=560, title='ЖОЛДАМАҒА КІРЕДІ:', step=1.3):
    out = []
    if title:
        out.append(L(t0, t_end, lambda im, t=title: title_tag(im, t, y - 118, size=44)))
    for i, s in enumerate(items):
        out.append(L(t0 + 0.4 + i * step, t_end, lambda im, s=s, i=i: list_item(im, s, y + i * 110)))
    return out


def end_card(t0, lang='kz', sub=None):
    sub = sub or ('Бос орындарды қарап береміз!' if lang == 'kz' else 'Подберём свободные даты!')
    return [L(t0, 999, lambda im: dim(im, 125), 'none'),
            L(t0 + 0.15, 999, lambda im: price_badge(im, y=400, lang=lang)),
            L(t0 + 0.35, 999, lambda im: sale_sticker(im, 880, 410, 88, lang=lang), 'none'),
            L(t0 + 0.6, 999, lambda im: cta(im, y=960, lang=lang, sub=sub))]


def H(spec, y=420, size=72, **kw):
    return lambda im: hook(im, spec, y=y, size=size, **kw)


def total(segs):
    return sum(s[2] for s in segs)


def a01():
    segs = [('a3', 30.5, 3), ('a3', 36, 2.5), ('a3', 43, 2.5), ('a3', 57, 2.5), ('a3', 66, 2.5), ('a2', 0, 3),
            ('a4', 2, 3), ('a4', 22, 2.5), ('a3', 0, 4.6)]
    D = total(segs)
    lay = [hdr(), L(0.1, 3.4, H('Манкенттегі шипажайда *25% жеңілдік!*'))]
    lay += items_layers(3.5, D - 4.7, KZ_ITEMS, y=560, step=1.2)
    lay += end_card(D - 4.6)
    build('01_25_zhenildik_KZ', segs, lay, music='801')


def a02():
    segs = [('a3', 0, 40)]
    D = total(segs)
    lay = [hdr(), L(0.2, 8, lambda im: price_badge(im, y=420)), L(0.5, 8, lambda im: sale_sticker(im, 880, 430, 88), 'none')]
    lay += items_layers(8.3, 26.5, KZ_ITEMS, y=560, step=2.4)
    lay += [L(27, 34.8, lambda im: day_price(im, y=440)),
            L(27.4, 34.8, lambda im: ribbon(im, '7 күн — 126 000 ₸, бәрі кіреді', 790, size=42))]
    lay += end_card(D - 5)
    build('02_25_zhenildik_KZ_dauyspen', segs, lay, audio='orig')


def a03():
    segs = [('a2', 0, 21.7), ('a3', 0, 4.3)]
    D = total(segs)
    lay = [hdr(), L(0.1, 4.5, H('Осындай сервисті *қай шипажайдан* көрдіңіз?!', size=68)),
           L(4.6, 11.3, lambda im: ribbon(im, 'Кешке — кино мен попкорн!', 440, size=50, sub='Бәрі жолдама бағасының ішінде')),
           L(11.5, 18, H('Ем де, демалыс та — *бір жерде*'))]
    lay += end_card(D - 4.5)
    build('03_kino_servis_KZ', segs, lay, music='1072')


def a04():
    segs = [('a4', 0, 29.8)]
    D = total(segs)
    lay = [hdr(), L(0.1, 4, H('Мұнда *зерікпейсіз!*', y=460, size=84))]
    lay += items_layers(4.1, 20.8, ['Концерт', 'Сыйлықты ойындар', 'Кино', 'Бильярд және теннис', 'Жаттығу залы'],
                        y=600, title='ДЕМАЛЫС ТА ЖОЛДАМАҒА КІРЕДІ', step=1.6)
    lay += [L(21, 25.2, lambda im: ribbon(im, 'Ойын ойнап, сыйлық ұтыңыз!', 440, size=50))]
    lay += end_card(D - 4.5)
    build('04_zerikpeysiz_konsert_KZ', segs, lay, music='840')


def a05():
    segs = [('a3', 36, 27)]
    D = total(segs)
    lay = [hdr(), L(0.1, 4, H('Бел, буын, қан қысымы *мазалай ма?*')),
           L(4.1, 16, lambda im: title_tag(im, '40-ТАН АСА ЕМ ТҮРІ', 400, size=48))]
    for k in range(6):
        lay.append(L(4.5 + k * 0.6, 16, lambda im, k=k: chips(im, PROCS[k * 2:k * 2 + 2], 525 + k * 92)))
    lay += [L(16.2, 22.3, H('Барлық ем — *жолдама бағасының ішінде!*'))]
    lay += end_card(D - 4.6)
    build('05_40_em_turi_KZ', segs, lay, music='3')


def a06():
    segs = [('a3', 63, 3.5), ('a3', 51, 5.5), ('a3', 57, 3), ('a3', 39, 3), ('a3', 30.5, 4.5)]
    D = total(segs)
    lay = [hdr(), L(0.1, 3.4, H('Үйдегідей *жайлы* демалыс')),
           L(3.5, 8.9, lambda im: ribbon(im, 'Бильярд, теннис, жаттығу залы', 440, size=46, sub='Бос уақытыңыз қызықты өтеді')),
           L(9.0, 11.9, lambda im: ribbon(im, 'Су процедуралары', 440, size=54, sub='40-тан аса ем түрінің бірі')),
           L(12.0, 14.9, H('Және *4 мезгіл дәмді тамақ*'))]
    lay += end_card(D - 4.5)
    build('06_bolme_tamak_KZ', segs, lay, music='1072')


def a07():
    cuts = [('a3', 31), ('a3', 37), ('a3', 44), ('a3', 47), ('a3', 58), ('a2', 1), ('a4', 3), ('a3', 67), ('a4', 17),
            ('a4', 22), ('a3', 52), ('a2', 9)]
    segs = [(s, t, 1.3) for s, t in cuts] + [('a3', 0, 4.6)]
    D = total(segs)
    lay = [hdr(), L(0.1, 3.4, H('7 күн демалыс — *126 000 ₸*', size=78)),
           L(3.5, 8.8, lambda im: day_price(im, y=440)),
           L(3.9, 8.8, lambda im: ribbon(im, 'Ем, тамақ, бөлме — бәрі кіреді', 790, size=42))]
    lay += items_layers(9, 15.5, KZ_ITEMS, y=560, step=0.8)
    lay += end_card(D - 4.6)
    build('07_18000_taulik_KZ', segs, lay, music='840')


def a08():
    segs = [('a3', 33, 3), ('a4', 8, 3), ('a3', 43, 3), ('a2', 2, 3), ('a4', 22, 3), ('a4', 16, 3), ('a3', 0, 4.6)]
    D = total(segs)
    lay = [hdr(), L(0.1, 5, lambda im: ny_badge(im, y=470)),
           L(5.1, 10, H('Ата-анаңызға *денсаулық* сыйлаңыз!', size=76)),
           L(10.1, 15, H('Манкенттегі шипажайға жолдама — *ең жақсы сыйлық!*')),
           L(15.1, 18, lambda im: ribbon(im, 'Ем, тамақ, кино, концерт — бәрі кіреді', 440, size=40))]
    lay += end_card(D - 4.6, sub='Жаңа жылға дейін брондап үлгеріңіз!')
    build('08_zhana_zhyl_syilyk_1_KZ', segs, lay, music='866', snow=True)


def a09():
    segs = [('a4', 0, 25.3), ('a3', 0, 4.5)]
    D = total(segs)
    lay = [hdr(), L(0.1, 4.5, H('Жаңа жылды *жаңа күшпен* қарсы алыңыз!', y=460)),
           L(4.6, 9.5, lambda im: ny_badge(im, y=470))]
    lay += items_layers(9.6, 20.5, KZ_ITEMS, y=560, step=1.0)
    lay += [L(20.7, 25.2, lambda im: ribbon(im, 'Ата-анаңызға ең жақсы сыйлық!', 440, size=48))]
    lay += end_card(D - 4.5, sub='Жаңа жылға дейін брондап үлгеріңіз!')
    build('09_zhana_zhyl_syilyk_2_KZ', segs, lay, music='505', snow=True)


def a10():
    segs = [('a4', 0, 29.8)]
    D = total(segs)
    lay = [hdr(), L(0.1, 11, lambda im: quote_card(im, 'Ата-анаңыз да осылай *қуанып демалсын!*', 400, size=58)),
           L(11.1, 18, H('Олар бізді бағып өсірді — енді *біз қамқор болайық*', size=62)),
           L(18.1, 25.2, H('Сізге *рахмет* айтатын демалыс сыйлаңыз!', size=66))]
    lay += end_card(D - 4.5)
    build('10_ata_ana_quansyn_KZ', segs, lay, music='1072')


def a11():
    segs = [('a3', 30.5, 3), ('a3', 66, 3), ('a4', 4, 3), ('a2', 3, 3), ('a3', 44, 3), ('a3', 0, 4.6)]
    D = total(segs)
    lay = [hdr(), L(0.1, 5, H('Демалғыңыз келетін күнді *WhatsApp-қа жазыңыз*', size=66)),
           L(5.1, 10.4, lambda im: ribbon(im, 'Бос орындарды қарап береміз!', 440, size=48)),
           L(10.5, 15, H('Қалаған күніңізді *ертерек брондаңыз!*'))]
    lay += end_card(D - 4.6)
    build('11_bos_oryn_KZ', segs, lay, music='691')


def a12():
    segs = [('a3', 30.5, 3), ('a3', 43, 2.5), ('a3', 36, 2.5), ('a3', 66, 2.5), ('a3', 57, 2.5), ('a4', 2, 3),
            ('a2', 0, 3), ('a4', 22, 2.5), ('a3', 0, 4.6)]
    D = total(segs)
    lay = [hdr('ru'), L(0.1, 3.4, H('Санаторий в Манкенте — *скидка 25%!*'))]
    lay += items_layers(3.5, D - 4.7, RU_ITEMS, y=560, title='В ПУТЁВКУ ВХОДИТ:', step=1.2)
    lay += end_card(D - 4.6, lang='ru')
    build('12_skidka_25_RU', segs, lay, music='3')


def a13():
    segs = [('a2', 0, 12), ('a4', 4, 9), ('a3', 0, 4.5)]
    D = total(segs)
    lay = [hdr('ru'), L(0.1, 4.5, H('Где ещё вы видели *такой сервис?!*')),
           L(4.6, 11.8, lambda im: ribbon(im, 'Вечером — кино и попкорн!', 440, size=50, sub='Всё входит в стоимость путёвки')),
           L(12, 20.8, H('Концерты и *игры с призами* — скучно не будет!', size=64))]
    lay += end_card(D - 4.5, lang='ru')
    build('13_kino_konsert_RU', segs, lay, music='801')


for f in [a01, a02, a03, a04, a05, a06, a07, a08, a09, a10, a11, a12, a13]:
    f()

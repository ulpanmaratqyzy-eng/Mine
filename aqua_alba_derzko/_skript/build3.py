"""Bold-format builder for Aqua Alba (fast cuts, full-screen cards, zoom punch, sfx)."""
import sys, os, subprocess
D_DIR = os.path.dirname(os.path.abspath(__file__))
S = os.path.dirname(D_DIR)
sys.path.insert(0, D_DIR)
from gfx3 import *
from PIL import Image, ImageFilter

OUT = sys.argv[1] if len(sys.argv) > 1 else '/home/user/Mine/aqua_alba_derzko'
ONLY = sys.argv[2].split(',') if len(sys.argv) > 2 else None
os.makedirs(OUT, exist_ok=True)
WORK = f'{D_DIR}/work'; os.makedirs(WORK, exist_ok=True)
SRC = f'{S}/m/src'
BLUR = {'a3': [(200, 530), (1350, 1650)], 'a2': [(1370, 1570)], 'a4': [(200, 520)]}
MUS = {k: f'{D_DIR}/music/e{k}.mp3' for k in ['126', '989', '1135', '1133', '1068', '1085', '1064', '1077']}
MUS['xmas'] = f'{S}/music/m866.mp3'
WHOOSH = f'{D_DIR}/sfx/w1485.mp3'
IMPACT = f'{D_DIR}/sfx/i2150.mp3'


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        print(r.stderr[-3000:]); raise SystemExit(1)


ZOOM = "scale=w='trunc(1080*(1+{z}*t/{d})/2)*2':h=-2:eval=frame,crop=1080:1920"


def seg_video(src, ss, dur, path, z=0.07):
    base = 'scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,fps=30,eq=saturation=1.2:contrast=1.08'
    fc = f'[0:v]{base}[b0];'
    cur = 'b0'
    for i, (y0, y1) in enumerate(BLUR.get(src, [])):
        h = y1 - y0
        fc += f'[{cur}]split[m{i}][c{i}];[c{i}]crop=1080:{h}:0:{y0},boxblur=40:3[k{i}];[m{i}][k{i}]overlay=0:{y0}[b{i+1}];'
        cur = f'b{i+1}'
    fc += f'[{cur}]{ZOOM.format(z=z, d=dur)},format=yuv420p[v]'
    run(['ffmpeg', '-v', 'error', '-y', '-ss', str(ss), '-t', str(dur), '-i', f'{SRC}/{src}.mp4', '-filter_complex', fc,
         '-map', '[v]', '-an', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-r', '30', path])


def seg_card(img, dur, path, z=0.05):
    png = path.replace('.mp4', '.png')
    img.convert('RGB').save(png)
    run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-framerate', '30', '-t', str(dur), '-i', png,
         '-vf', f'{ZOOM.format(z=z, d=dur)},format=yuv420p', '-an', '-c:v', 'libx264', '-preset', 'veryfast',
         '-crf', '17', '-r', '30', path])


def build(name, segs, layers, music='126', snow=False):
    tag = name.split('_')[0]
    if ONLY and tag not in ONLY:
        return
    print('==', name)
    parts, cuts, cards = [], [], []
    t = 0
    for i, sg in enumerate(segs):
        p = f'{WORK}/{tag}_s{i}.mp4'
        if sg[0] == 'c':
            img = sg[1]() if callable(sg[1]) else sg[1]
            check_safe(f'{name} card{i}')
            seg_card(img, sg[2], p); cards.append(t)
            dur = sg[2]
        else:
            _, src, ss, dur = sg
            seg_video(src, ss, dur, p)
        parts.append(p)
        if i: cuts.append(t)
        t += dur
    lst = f'{WORK}/{tag}_list.txt'
    open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
    base = f'{WORK}/{tag}_base.mp4'
    run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', base])
    D = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', base]))
    inputs = ['-i', base]
    fc = []
    cur = '0:v'
    idx = 1
    for li, (t0, t1, fn) in enumerate(layers):
        t1 = min(t1, D + 1)
        img = canvas(); fn(img)
        check_safe(f'{name} L{li}')
        png = f'{WORK}/{tag}_L{li}.png'; img.save(png)
        inputs += ['-loop', '1', '-framerate', '30', '-t', f'{D:.3f}', '-i', png]
        fo = f',fade=t=out:st={t1 - 0.12:.2f}:d=0.12:alpha=1' if t1 < D else ''
        fc.append(f'[{idx}:v]format=rgba,fade=t=in:st={t0:.2f}:d=0.12:alpha=1{fo}[l{idx}]')
        yexp = f"if(lt(t,{t0}),0,-26*sin(min(1,(t-{t0})/0.22)*PI))"
        fc.append(f"[{cur}][l{idx}]overlay=x=0:y='{yexp}':eval=frame:enable='between(t,{t0},{t1})'[v{idx}]")
        cur = f'v{idx}'; idx += 1
    if snow:
        inputs += ['-stream_loop', '-1', '-i', f'{S}/snow.mov']
        fc.append(f'[{idx}:v]scale=1080:1920,format=rgba,colorchannelmixer=aa=0.85[sn]')
        fc.append(f'[{cur}][sn]overlay=0:0:shortest=1[vs]')
        cur = 'vs'; idx += 1
    fc.append(f'[{cur}]format=yuv420p[vout]')
    # audio: music + whoosh at cuts + impact at cards
    inputs += ['-i', MUS[music]]
    mi = idx; idx += 1
    fc.append(f'[{mi}:a]atrim=0:{D:.3f},asetpts=N/SR/TB,afade=t=in:d=0.2,afade=t=out:st={max(0, D - 1.2):.2f}:d=1.2,'
              f'loudnorm=I=-15:TP=-2:LRA=11,volume=0.9[mus]')
    mix = ['[mus]']
    for k, tc in enumerate(cuts):
        inputs += ['-i', WHOOSH]
        fc.append(f'[{idx}:a]volume=0.55,adelay={int(max(0, tc - 0.18) * 1000)}|{int(max(0, tc - 0.18) * 1000)}[w{k}]')
        mix.append(f'[w{k}]'); idx += 1
    for k, tc in enumerate(cards):
        inputs += ['-i', IMPACT]
        fc.append(f'[{idx}:a]volume=0.8,adelay={int(tc * 1000)}|{int(tc * 1000)}[i{k}]')
        mix.append(f'[i{k}]'); idx += 1
    fc.append(f"{''.join(mix)}amix=inputs={len(mix)}:normalize=0:duration=first,alimiter=limit=0.95[aout]")
    out = f'{OUT}/{name}.mp4'
    run(['ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', ';'.join(fc), '-map', '[vout]', '-map', '[aout]',
         '-t', f'{D:.3f}', '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-pix_fmt', 'yuv420p', '-r', '30',
         '-c:a', 'aac', '-b:a', '160k', '-ar', '44100', '-movflags', '+faststart', out])
    print(f'   -> {out} ({D:.1f}s, {os.path.getsize(out) / 1e6:.1f} MB)')


# ------------------------------------------------------------------ helpers
def L(t0, t1, fn):
    return (t0, t1, fn)


def base_layer():
    return L(0, 999, lambda im: (shade(im), bug(im)))


def C(lines, bg=Y, fg=BK, rot=-4):
    return lambda: card(lines, bg=bg, fg=fg, rot=rot)


def V(src, ss, dur):
    return ('v', src, ss, dur)


def CARD(fn, dur=1.0):
    return ('c', fn, dur)


def END(lang='kz', dur=3.8):
    return ('c', lambda: end_card(lang), dur)


def cap(spec, y=840, size=96, **kw):
    return lambda im: caption(im, spec, y=y, size=size, **kw)


def stk(s, y=700, **kw):
    return lambda im: sticker(im, s, y, **kw)


def timeline(segs):
    """start times of each segment"""
    out, t = [], 0
    for s in segs:
        out.append(t); t += s[-1]
    return out


def vid_caps(segs, caps):
    """caps: {seg_index: [fn, ...]} -> layers active during that video segment"""
    ts = timeline(segs)
    lay = []
    for i, fns in caps.items():
        t0, t1 = ts[i], ts[i] + segs[i][-1]
        for k, fn in enumerate(fns):
            lay.append(L(t0 + 0.08 + k * 0.35, t1 - 0.02, fn))
    return lay


def video(name, segs, caps, music='126', snow=False):
    ts = timeline(segs)
    D = ts[-1] + segs[-1][-1]
    # base layer only over video segments: simply keep for whole video, cards are opaque underneath? no:
    # layers draw over cards too, so restrict base layer to video segments.
    lay = []
    for i, s in enumerate(segs):
        if s[0] == 'v':
            lay.append(L(ts[i], ts[i] + s[-1], lambda im: (shade(im), bug(im))))
    lay += vid_caps(segs, caps)
    build(name, segs, lay, music=music, snow=snow)


# ------------------------------------------------------------------ videos
def d01():
    segs = [CARD(C([('СТОП!', 220, RD, False), ('Ата-анаңыз', 110, None, False), ('соңғы рет қашан', 90, None, False), ('ДЕМАЛДЫ?', 130, None, True)]), 1.8),
            V('a3', 30.5, 2.2), V('a3', 43, 1.8), V('a3', 57, 1.6), V('a3', 36, 1.6), V('a2', 1, 1.8), V('a4', 3, 1.8),
            CARD(C([('5 КҮН', 170, None, False), ('90 000 ₸', 150, RD, False), ('БӘРІ ІШІНДЕ', 100, None, True)]), 1.6),
            V('a4', 22, 1.8), END()]
    caps = {1: [cap('Манкент. *AQUA ALBA*')], 2: [cap('*40-тан аса* ем түрі')], 3: [cap('Су *процедуралары*')],
            4: [cap('*4 мезгіл* дәмді тамақ')], 5: [cap('Кешке — *кино!*')], 6: [cap('Концерт пен *ойындар*')],
            8: [cap('Сыйлықтар *да бар!*')]}
    video('01_STOP_ata_ana_KZ', segs, caps, music='126')


def d02():
    segs = [V('a4', 0.5, 2.6),
            CARD(C([('САНАТОРИЙ', 120, None, False), ('= ЗЕРІГУ?', 150, None, True)], bg=BK, fg=Y), 1.3),
            CARD(C([('ЖОҚ!', 300, RD, False)], rot=6), 0.9),
            V('a4', 6, 2), V('a2', 2, 2), V('a4', 12, 2), V('a4', 16.5, 2), V('a4', 22, 2), V('a4', 25, 1.8), END()]
    caps = {0: [cap('Шипажайда *зерігеді* деп кім айтты?')], 3: [stk('КОНЦЕРТ', 800, size=80)],
            4: [stk('КИНО + ПОПКОРН', 800, size=70)], 5: [stk('БИ', 800, size=110, rot=4)],
            6: [cap('Немерелер де *қуанады*')], 7: [stk('СЫЙЛЫҚТЫ ОЙЫНДАР', 800, size=54)],
            8: [cap('Бұл — *AQUA ALBA*')]}
    video('02_zerigu_JOQ_KZ', segs, caps, music='1068')


def d03():
    segs = [CARD(C([('18 000 ₸', 200, None, False), ('ТӘУЛІГІНЕ', 110, None, True), ('Иә, дұрыс оқыдыңыз', 72, None, False)], bg=BK, fg=Y), 2.0),
            CARD(C([('ІШІНДЕ НЕ БАР?', 120, None, True)]), 1.0),
            V('a3', 43, 1.5), V('a3', 47, 1.5), V('a3', 57, 1.4), V('a3', 37, 1.4), V('a3', 66, 1.4), V('a2', 8, 1.5),
            V('a4', 3, 1.5), V('a3', 52, 1.5),
            CARD(C([('7 КҮН', 170, None, False), ('126 000 ₸', 140, RD, False), ('БӘРІ ІШІНДЕ', 100, None, True)]), 1.5), END()]
    caps = {2: [stk('ЕМ', 760, size=110), cap('40-тан *аса*', y=900)],
            3: [cap('*Массаж*', size=120)], 4: [cap('Су *процедурасы*')], 5: [cap('*4 мезгіл* тамақ')],
            6: [cap('*Ем* бөлмелері')], 7: [cap('*Кино*', size=130)], 8: [cap('*Концерт*', size=120)],
            9: [cap('Жаттығу *залы*')]}
    video('03_18000_dursy_oqydynyz_KZ', segs, caps, music='989')


def d04():
    segs = [CARD(C([('Бел', 150, None, False), ('АУЫРАДЫ.', 130, None, True)]), 1.1),
            CARD(C([('Буын', 150, None, False), ('СЫЗДАЙДЫ.', 130, None, True)], rot=4), 1.1),
            CARD(C([('Қысым', 150, None, False), ('СЕКІРЕДІ.', 130, RD, True)], bg=BK, fg=Y), 1.1),
            CARD(C([('ТАНЫС ПА?', 160, RD, False)], rot=-6), 1.0),
            V('a3', 42, 2), V('a3', 45, 2), V('a3', 48, 1.8), V('a3', 57, 1.8), V('a3', 60, 1.8),
            CARD(C([('40+', 260, RD, False), ('ЕМ ТҮРІ', 120, None, True), ('БІР ЖЕРДЕ', 90, None, False)]), 1.5), END()]
    caps = {4: [cap('*Физиоем*', size=120)], 5: [cap('*Массаж*', size=120)], 6: [cap('Аппаратпен *ем*')],
            7: [cap('Су *процедуралары*')], 8: [cap('Заманауи *аппараттар*')]}
    video('04_bel_auyrady_KZ', segs, caps, music='1135')


def d05():
    segs = [CARD(C([('Жаңа жылға', 110, None, False), ('тағы ТЕЛЕФОН', 110, None, False), ('сыйлайсыз ба?', 100, None, True)]), 2.0),
            CARD(C([('ДЕНСАУЛЫҚ', 150, RD, False), ('СЫЙЛАҢЫЗ!', 130, None, True)], bg=BK, fg=Y, rot=4), 1.4),
            V('a3', 30.5, 2), V('a3', 43, 1.8), V('a4', 8, 2), V('a2', 2, 1.8), V('a4', 22, 2), V('a4', 16.5, 2), END()]
    caps = {2: [stk('ЖАҢА ЖЫЛДЫҚ СЫЙЛЫҚ', 760, size=52), cap('Шипажайға *жолдама*', y=880)],
            3: [cap('*40+* ем түрі')], 4: [cap('Ата-анаңыз *қуанады*')], 5: [cap('Кешке — *кино*')],
            6: [cap('Сыйлықтар *да бар!*')], 7: [cap('*Рахмет*, балам!', size=110)]}
    video('05_zhana_zhyl_telefon_emes_KZ', segs, caps, music='xmas', snow=True)


def d06():
    segs = [V('a2', 8, 2.4),
            CARD(C([('Бұл —', 120, None, False), ('КИНОТЕАТР', 140, None, True), ('емес.', 110, None, False)]), 1.3),
            CARD(C([('Бұл —', 120, None, False), ('ШИПАЖАЙ!', 150, RD, False)], bg=BK, fg=Y, rot=5), 1.3),
            V('a2', 1, 2), V('a2', 4, 2), V('a3', 43, 1.6), V('a3', 57, 1.6), V('a4', 4, 1.8), END()]
    caps = {0: [cap('Кешкі *кино* сеансы')], 3: [stk('ПОПКОРН', 800, size=90)], 4: [cap('Кино — *бағаның ішінде*')],
            5: [cap('Күндіз — *ем*')], 6: [cap('*Су* процедуралары')], 7: [cap('Кешке — *концерт*')]}
    video('06_kinoteatr_emes_KZ', segs, caps, music='1133')


def d07():
    segs = [CARD(C([('POV:', 150, RD, False), ('ата-анаңызды', 100, None, False), ('Манкентке', 110, None, True), ('жібердіңіз', 100, None, False)]), 1.9),
            V('a3', 30.5, 1.8), V('a3', 36, 1.8), V('a3', 43, 1.8), V('a3', 57, 1.6), V('a2', 2, 1.8), V('a4', 8, 2),
            V('a4', 25, 2), END()]
    caps = {1: [stk('1-КҮН', 700, size=80, bg=RD, fg=WH), cap('Бізді *күтіп алды*', y=820)],
            2: [cap('Жайлы *орналасты*')], 3: [stk('2-КҮН', 700, size=80, bg=RD, fg=WH), cap('Ем *басталды*', y=820)],
            4: [cap('Су *процедурасы*')], 5: [stk('КЕШКЕ', 700, size=80, bg=RD, fg=WH), cap('*Кино* мен попкорн', y=820)],
            6: [cap('Концерт, *би*, ойын')], 7: [cap('«*Рахмет*, балам!»', size=110)]}
    video('07_POV_ata_ana_KZ', segs, caps, music='1085')


def d08():
    segs = [CARD(C([('AQUA ALBA', 120, None, False), ('3 СЕБЕП', 170, RD, False), ('неге осында?', 90, None, True)]), 1.6),
            CARD(C([('1', 300, RD, False), ('40+ ЕМ ТҮРІ', 110, None, True)], rot=4), 0.9), V('a3', 43, 1.6), V('a3', 57, 1.6),
            CARD(C([('2', 300, RD, False), ('4 МЕЗГІЛ ТАМАҚ', 100, None, True)], bg=BK, fg=Y), 0.9), V('a3', 36, 1.6), V('a3', 38.6, 1.5),
            CARD(C([('3', 300, RD, False), ('ЗЕРІКПЕЙСІЗ', 110, None, True)], rot=-5), 0.9), V('a2', 2, 1.6), V('a4', 8, 1.6),
            END()]
    caps = {2: [cap('*Физиоем*, массаж')], 3: [cap('*Су* процедуралары')], 5: [cap('*Дәмді* тамақ')],
            6: [cap('Жайлы *жатын орын*')], 8: [cap('Кешке *кино*')], 9: [cap('*Концерт*, ойын')]}
    video('08_3_sebep_KZ', segs, caps, music='1068')


def d09():
    segs = [CARD(C([('25%', 260, RD, False), ('ЖЕҢІЛДІК', 130, None, True)]), 1.4),
            CARD(C([('МӘҢГІ', 150, None, False), ('ЕМЕС!', 160, Y, True)], bg=BK, fg=Y, rot=5), 1.1),
            V('a3', 31, 1.4), V('a3', 44, 1.3), V('a3', 57, 1.3), V('a2', 3, 1.3), V('a4', 4, 1.3), V('a4', 22, 1.3),
            CARD(C([('ОЙЛАНҒАНША', 120, None, False), ('ЖАЗ!', 220, RD, False)]), 1.2), END()]
    caps = {2: [cap('*5 күн* — 90 000 ₸', size=78)], 3: [cap('*7 күн* — 126 000 ₸', size=78)], 4: [cap('*40+* ем')], 5: [cap('*Кино*')],
            6: [cap('*Концерт*')], 7: [cap('*Сыйлықтар*')]}
    video('09_25_mangi_emes_KZ', segs, caps, music='126')


def d10():
    segs = [CARD(C([('СТОП!', 220, RD, False), ('Когда ваши', 100, None, False), ('родители', 110, None, False), ('ОТДЫХАЛИ?', 120, None, True)]), 1.8),
            V('a3', 30.5, 2), V('a3', 43, 1.8), V('a3', 57, 1.6), V('a3', 36, 1.6), V('a2', 1, 1.8), V('a4', 3, 1.8),
            CARD(C([('5 ДНЕЙ', 160, None, False), ('90 000 ₸', 150, RD, False), ('ВСЁ ВКЛЮЧЕНО', 90, None, True)]), 1.6),
            V('a4', 22, 1.8), END('ru')]
    caps = {1: [cap('Манкент. *AQUA ALBA*')], 2: [cap('*40+* видов лечения')], 3: [cap('Водные *процедуры*')],
            4: [cap('*4-разовое* питание')], 5: [cap('Вечером — *кино!*')], 6: [cap('Концерты и *игры*')],
            8: [cap('Подарки *тоже есть!*')]}
    video('10_STOP_roditeli_RU', segs, caps, music='1135')


def d11():
    segs = [V('a4', 0.5, 2.4),
            CARD(C([('Санаторий —', 110, None, False), ('это скучно?', 110, None, True)], bg=BK, fg=Y), 1.3),
            CARD(C([('СЕРЬЁЗНО?', 170, RD, False)], rot=6), 0.9),
            V('a4', 6, 2), V('a2', 2, 2), V('a4', 12, 2), V('a4', 16.5, 2), V('a4', 22, 2), END('ru')]
    caps = {0: [cap('Кто сказал, что в санатории *скучно?*')], 3: [stk('КОНЦЕРТ', 800, size=80)],
            4: [stk('КИНО + ПОПКОРН', 800, size=70)], 5: [stk('ТАНЦЫ', 800, size=100, rot=4)],
            6: [cap('Внуки тоже *в восторге*')], 7: [stk('ИГРЫ С ПРИЗАМИ', 800, size=56)]}
    video('11_skuchno_SERYOZNO_RU', segs, caps, music='989')


for f in [d01, d02, d03, d04, d05, d06, d07, d08, d09, d10, d11]:
    f()

"""December offers: BRV 35 000 (New Year) and Plasmolifting 15 000, both + hardware facial gift."""
import subprocess, sys
import build as B

BR = "eq=brightness=0.05:contrast=1.07:saturation=1.08"
ZOOM = "crop=560:996:80:170," + BR

def H(i, ss, d, cx=0.5):
    """Stock clip (Mixkit), crop to 9:16 around horizontal centre cx."""
    return (f"mk/{i}.mp4", ss, d, f"crop=w=ih*9/16:h=ih:x='max(0,min(iw-ow,{cx}*iw-ow/2))':y=0")

def O(src, ss, d, z=False):
    if src == "v6c.mp4":
        return (src, ss, d, ZOOM if z else BR)
    return (src, ss, d)

def dur(name):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", f"{B.ROOT}/vo2/{name}.mp3"]).decode())

def vo_times(names, start=0.3, gap=0.3):
    t, out = start, []
    for n in names:
        d = dur(n); out.append((f"vo2/{n}", round(t, 2), round(t + d, 2))); t += d + gap
    return out, round(t + 0.4, 2)

def fit(clips, total):
    out, acc = [], 0.0
    for c in clips:
        if acc >= total - 0.05: break
        d = min(c[2], round(total - acc, 3))
        out.append((c[0], c[1], d) + tuple(c[3:])); acc += d
    if acc < total - 0.05:  # stretch last clip
        last = out[-1]; out[-1] = (last[0], last[1], round(last[2] + total - acc, 3)) + tuple(last[3:])
    return out

B.CSS += """
.ny{display:inline-block;background:linear-gradient(90deg,#c9a24a,#f1d98a);color:#2b1420;font-weight:800;font-size:34px;letter-spacing:2px;padding:14px 28px;border-radius:999px;margin-bottom:22px}
.num{position:absolute;left:80px;top:640px;width:230px;height:230px;border-radius:50%;background:#b8395f;font-weight:900;font-size:140px;display:flex;align-items:center;justify-content:center;box-shadow:0 10px 40px rgba(0,0,0,.35)}
.numof{position:absolute;left:330px;top:720px;font-size:44px;font-weight:700;opacity:.9;text-shadow:0 2px 10px rgba(0,0,0,.5)}
.numt{position:absolute;left:80px;right:80px;top:920px;font-size:64px;font-weight:800;line-height:1.18;background:rgba(43,20,32,.8);border-radius:36px;padding:36px 44px}
.plist{position:absolute;left:70px;right:70px;top:700px;background:#fff;color:#2b1420;border-radius:40px;padding:44px 48px;box-shadow:0 20px 60px rgba(0,0,0,.35)}
.plist .row{display:flex;justify-content:space-between;align-items:center;font-size:46px;font-weight:700;padding:18px 0}
.plist .row b{font-weight:900;font-size:52px}
.plist .free b{color:#b8395f}
.plist .sep{border-top:4px dashed #e6c9d2;margin:14px 0}
.plist .tot{font-size:40px;font-weight:700;color:#7a1f3d;text-align:center;margin-top:10px}
"""

def ny_head(big, size=100, top=400):
    return f'<div class="head" style="top:{top}px"><div class="ny">🎄 ЖАҢА ЖЫЛДЫҚ АКЦИЯ</div><div class="big" style="font-size:{size}px">{big}</div></div>'

def numcard(n, text):
    return f'<div class="num">{n}</div><div class="numof">/ 7 әсер</div><div class="numt">{text}</div>'

PRICE_LIST = '''<div class="plist">
 <div class="row"><span>Биоревитализация</span><b>35 000 ₸</b></div>
 <div class="row free"><span>Аппараттық чистка</span><b>0 ₸ 🎁</b></div>
 <div class="sep"></div>
 <div class="tot">2 процедура — 1 баға</div></div>'''

OFFER_BRV = B.head('35 000 ₸', 'биоревитализация', size=160) + B.plate(['+ аппараттық чистка <b>СЫЙЛЫҚҚА</b> 🎁'], top=760)
OFFER_PL = B.head('15 000 ₸', 'плазмолифтинг', size=160) + B.plate(['+ аппараттық чистка <b>СЫЙЛЫҚҚА</b> 🎁'], top=760)
END_BRV = lambda extra: B.end("Биоревитализация", "35 000 ₸", "+ аппараттық бет тазалау сыйлыққа 🎁<br>" + extra, "Директке «ЖАҢА ЖЫЛ» жаз")
END_PL = lambda extra: B.end("Плазмолифтинг", "15 000 ₸", "+ аппараттық бет тазалау сыйлыққа 🎁<br>" + extra, "Директке «ПЛАЗМА» жаз", "#7a1f3d")

def subs(vt, texts):
    return [(a, b, B.sub(t)) for (_, a, b), t in zip(vt, texts) if t]

V = {}

# ---------- 6a: BRV New Year, female VO ----------
vt, T = vo_times(["a1", "a2", "a3", "a4", "a5"])
s = [x[1] for x in vt]
V["6a_brv35_janajyl_ozvuchka"] = {"vo": True, "vo_list": [(n, a) for n, a, _ in vt],
 "clips": fit([H(12674,2.0,1.6), H(20743,3.0,1.2,0.4), H(52042,2.0,1.5,0.4), O("v2c.mp4",0.0,1.5),
   O("v6c.mp4",0.0,0.9), O("v6c.mp4",1.2,1.4), O("v6c.mp4",4.0,1.3,1), O("v6c.mp4",10.9,1.3), O("v5c.mp4",2.2,1.2),
   O("v6c.mp4",17.4,1.3,1), O("v2c.mp4",4.3,1.4), H(52154,2.0,1.6,0.4), H(52146,3.0,1.6,0.45),
   H(51539,3.0,1.8,0.45), H(51553,8.0,1.8), H(46044,5.0,2.5)], T),
 "ov": [(0, s[4], B.brand()),
   (s[0], s[1], ny_head("Мерекеге<br>жарқыраған<br>терімен ✨")),
   (s[1], s[2], B.head("Косметолог<br>Акерке", "білікті маман") + B.plate(["🎄 Жаңа жылдық арнайы акция"], top=760)),
   (s[2], s[4], OFFER_BRV)] + subs(vt, [
   "Жаңа жыл жақындап қалды! Мерекеге жарқыраған терімен барғыңыз келе ме?",
   "Жаңа жылдың келуіне орай косметолог Акеркеде арнайы акция!",
   "Биоревитализация — 35 000 теңге,", "ал аппараттық бет тазалау — сыйлыққа!", None]) +
   [(s[4], T, END_BRV("Орын саны шектеулі ⏳"))]}

# ---------- 6b: BRV New Year, male VO "gift for your wife" ----------
vt, T = vo_times(["b1", "b2", "b3", "b4", "b5"])
s = [x[1] for x in vt]
V["6b_brv35_jigitter_ozvuchka"] = {"vo": True, "vo_list": [(n, a) for n, a, _ in vt],
 "clips": fit([H(12674,8.0,1.5), H(51530,2.0,1.8,0.6), H(51527,3.0,1.6,0.4),
   H(46044,2.0,1.6), H(48616,2.0,1.6), H(52165,5.0,1.6),
   O("v6c.mp4",0.0,0.9), O("v6c.mp4",7.7,1.3), O("v6c.mp4",14.0,1.3,1), O("v5c.mp4",4.9,1.3),
   H(52146,6.0,1.6,0.45), H(52153,2.0,1.6,0.4),
   H(51539,9.0,1.8,0.45), H(20743,10.0,1.6,0.4), H(52042,6.0,2.5,0.4)], T),
 "ov": [(0, s[4], B.brand()),
   (s[0], s[1], ny_head("Жігіттер,<br>сыйлық<br>таптыңыз ба? 🎁")),
   (s[1], s[2], B.head("Ең жақсы<br>сыйлық —") + B.plate(["жарқыраған, жас тері ✨"], top=700)),
   (s[2], s[4], OFFER_BRV)] + subs(vt, [
   "Жігіттер, Жаңа жылға жарыңызға не сыйлайтыныңызды әлі білмейсіз бе?",
   "Әр әйел үшін ең жақсы сыйлық — жарқыраған, жас тері.",
   "Косметолог Акеркеде биоревитализация 35 000 теңге,", "ал аппараттық бет тазалау — сыйлыққа.", None]) +
   [(s[4], T, END_BRV("Жарыңызға жаңа жылдық сыйлық 🎄"))]}

# ---------- 6c: BRV price-list, text only ----------
V["6c_brv35_prais"] = {
 "clips": [H(12674,12.0,1.3), H(20743,15.0,1.2,0.4),
   O("v6c.mp4",1.2,1.3), O("v6c.mp4",4.0,1.3,1), O("v6c.mp4",20.7,1.3), H(52146,8.0,1.3,0.45), H(52154,10.0,1.3,0.4),
   O("v5c.mp4",0.0,1.2), O("v2c.mp4",4.3,1.2), O("v6c.mp4",23.9,1.1,1),
   H(46044,8.0,1.8), H(51553,12.0,1.7)],
 "ov": [(0, 12.5, B.brand()),
   (0, 2.5, ny_head("Жаңа жылға<br>2 процедура<br>1 бағаға 🎁")),
   (2.5, 9.0, PRICE_LIST),
   (9.0, 12.5, B.plate(["Білікті маман Акерке 🤍", "Орын саны шектеулі ⏳"])),
   (12.5, 16.0, END_BRV("Жаңа жылдық акция 🎄"))]}

# ---------- 6d: BRV problem -> solution, text only ----------
V["6d_brv35_problema_sheshim"] = {
 "clips": [H(33462,5.0,1.5,0.3), H(36076,20.0,1.5,0.55),
   H(4515,10.0,1.7,0.75), H(33462,19.0,1.7,0.3),
   O("v6c.mp4",0.0,0.9), O("v6c.mp4",4.0,1.2,1), O("v6c.mp4",10.9,1.0), O("v5c.mp4",2.2,1.1),
   O("v2c.mp4",0.0,1.7), H(52154,12.0,1.7,0.4),
   H(46044,2.0,1.6), H(51539,15.0,1.6,0.45)],
 "ov": [(0, 14.0, B.brand()),
   (0, 3.0, B.head("Мерекеге дейін<br>тері шаршаңқы<br>ма? 😩", size=96)),
   (3.0, 6.4, B.plate(["✗ Құрғақтық, қабыршақтану", "✗ Бозарған, шаршаңқы түр", "✗ Ұсақ әжімдер"])),
   (6.4, 10.6, B.head("Шешімі —<br>биоревита-<br>лизация 💧")),
   (10.6, 14.0, OFFER_BRV),
   (14.0, 17.2, END_BRV("Жаңа жылдық акция 🎄"))]}

# ---------- 7a: Plasmolifting, VO effects ----------
vt, T = vo_times(["p1", "p2", "p3", "p4", "p5", "p6", "p7"])
s = [x[1] for x in vt]
V["7a_plazma_aserleri_ozvuchka"] = {"vo": True, "vo_list": [(n, a) for n, a, _ in vt],
 "clips": fit([H(17456,1.0,1.7), H(31563,4.0,1.7),
   H(32071,2.0,1.6,0.55), H(32079,3.0,1.6,0.4), H(33472,6.0,1.6),
   H(32077,2.0,1.4,0.4), H(48616,3.0,1.4), O("v2c.mp4",4.3,1.3),
   H(32079,9.0,1.5,0.4), H(17497,5.0,1.4), H(46044,6.0,1.4), H(52042,3.0,1.4,0.4),
   O("v6c.mp4",0.0,1.0), O("v6c.mp4",4.0,1.3,1), H(52146,4.0,1.5,0.45), H(52154,6.0,1.5,0.4), H(52153,4.0,1.5,0.4),
   H(46044,9.0,2.2), H(48616,7.0,2.5)], T),
 "ov": [(0, s[6], B.brand()),
   (s[0], s[1], B.head("Плазмолифтинг<br>қандай әсер<br>береді? 🤔", size=92)),
   (s[1], s[2], B.head("Плазмолифтинг", size=86) + B.plate(["✓ Табиғи жарқыл", "✓ Ылғалдылық пен сапа"])),
   (s[2], s[3], B.head("Плазмолифтинг", size=86) + B.plate(["✓ Ұсақ әжімдер азаяды", "✓ Коллаген түзіледі"])),
   (s[3], s[4], B.head("Плазмолифтинг", size=86) + B.plate(["✓ Безеуден кейін қалпына келу", "✓ Тонус пен серпімділік"])),
   (s[4], s[6], OFFER_PL)] + subs(vt, [None,
   "Терінің табиғи жарқырауын жақсартады, ылғалдылығы мен сапасын арттырады.",
   "Ұсақ әжімдерді азайтып, коллаген түзілуін ынталандырады.",
   "Безеуден кейінгі терінің қалпына келуіне көмектеседі, тонусы мен серпімділігін жақсартады.",
   "Қазір плазмолифтинг небәрі 15 000 теңге,", "ал аппараттық бет тазалау — сыйлыққа!", None]) +
   [(s[6], T, END_PL("Білікті маман Акерке"))]}

# ---------- 7b: Plasmolifting, "7 effects" listicle, text only ----------
EFF = ["Терінің табиғи жарқырауын жақсартады", "Ылғалдылығы мен жалпы сапасын жақсартады",
       "Ұсақ әжімдердің көрінісін азайтады", "Коллаген түзілуін ынталандырады",
       "Безеуден кейінгі терінің қалпына келуіне көмектеседі", "Тонусы мен серпімділігін жақсартады",
       "Терінің қалпына келу процесін жылдамдатады"]
EFF_CLIPS = [H(46044,0.5,2.0), H(52165,5.0,2.0), H(48616,4.0,2.0), H(32079,5.0,2.0,0.4),
             H(52146,7.0,2.0,0.45), H(46044,3.0,2.0), H(52042,9.0,2.0,0.4)]
ov = [(0, 18.4, B.brand()), (0, 2.4, B.head("Плазмолифтинг:<br>7 әсер 👇", size=100))]
for i, e in enumerate(EFF):
    a = 2.4 + i * 2.0; ov.append((a, a + 2.0, numcard(i + 1, e)))
ov += [(16.4, 20.4, OFFER_PL), (20.4, 23.6, END_PL("Шектеулі акция ⏳"))]
V["7b_plazma_7_aser"] = {"clips": [H(31563,0.5,1.2), H(17456,5.0,1.2)] + EFF_CLIPS +
   [O("v6c.mp4",0.0,1.0), O("v6c.mp4",4.0,1.0,1), H(52154,2.0,1.0,0.4), H(32077,6.0,1.0,0.4),
    H(46044,3.0,1.6), H(17456,8.0,1.6)], "ov": ov}

# ---------- 7c: Plasmolifting, VO "your own plasma" ----------
vt, T = vo_times(["q1", "q2", "q3", "q4", "q5"])
s = [x[1] for x in vt]
V["7c_plazma_tabigi_ozvuchka"] = {"vo": True, "vo_list": [(n, a) for n, a, _ in vt],
 "clips": fit([H(33462,6.0,1.6,0.3), H(4515,12.0,1.5,0.75), H(36076,22.0,1.5,0.55),
   H(32071,6.0,1.3,0.55), H(17456,3.0,1.3), H(31563,9.0,1.2), H(32079,12.0,1.3,0.4),
   H(32077,6.0,1.3,0.4), O("v6c.mp4",10.9,1.3), H(48616,5.0,1.4), H(33472,10.0,1.3), H(46044,3.0,1.4),
   O("v6c.mp4",17.4,1.3,1), H(52146,9.0,1.4,0.45), H(52153,5.0,1.4,0.4), H(52165,5.0,1.4),
   H(52042,8.0,1.6,0.4), H(46044,10.0,2.0)], T),
 "ov": [(0, s[4], B.brand()),
   (s[0], s[1], B.head("Табиғи жолмен<br>жасарғыңыз<br>келе ме? 🌿", size=96)),
   (s[1], s[2], B.head("Өз плазмаңызбен<br>жасару", "плазмолифтинг", size=92)),
   (s[2], s[3], B.plate(["✓ Коллаген түзіледі", "✓ Тері серпімді әрі жарқын ✨"])),
   (s[3], s[4], OFFER_PL)] + subs(vt, [
   "Бөгде затсыз, табиғи жолмен жасарғыңыз келе ме?",
   "Плазмолифтинг — өз қаныңыздан алынған плазмамен теріні жасарту.",
   "Тері өзін-өзі қалпына келтіре бастайды: коллаген түзіліп, тері серпімді әрі жарқын болады.",
   "Плазмолифтинг 15 000 теңге, ал аппараттық бет тазалау — сыйлыққа.", None]) +
   [(s[4], T, END_PL("Білікті маман Акерке"))]}

# ---------- 7d: Plasmolifting, short offer ----------
V["7d_plazma_qysqa"] = {
 "clips": [H(31563,6.0,1.2), H(32079,5.0,1.3,0.4),
   O("v6c.mp4",4.0,1.0,1), H(52154,8.0,1.0,0.4), H(32077,3.0,1.0,0.4),
   H(46044,4.0,1.5), H(48616,2.0,1.5)],
 "ov": [(0, 5.5, B.brand()),
   (0, 2.5, B.head("ПЛАЗМО-<br>ЛИФТИНГ", "акция", size=120)),
   (2.5, 5.5, OFFER_PL),
   (5.5, 8.5, END_PL("Шектеулі акция ⏳"))]}

if __name__ == "__main__":
    names = sys.argv[1:] or list(V)
    for k in names:
        B.build(k, V[k])

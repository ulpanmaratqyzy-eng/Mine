"""Mood / atmosphere videos: slow cuts, real music, minimal serif text, soft offer at the end."""
import sys
import build as B
from new_offers import H, O

SLOW = "setpts=1.6*PTS"
def Hs(i, ss, d, cx=0.5):
    c = H(i, ss, d, cx); return c[:3] + (c[3] + "," + SLOW,)
def Os(src, ss, d):
    c = O(src, ss, d); pre = (c[3] + ",") if len(c) > 3 else ""
    return (src, ss, d, pre + "setpts=1.25*PTS")

B.CSS += """
.mood{position:absolute;left:70px;right:70px;top:780px;text-align:center;font-family:'Cormorant Garamond',serif;font-weight:700;font-size:100px;line-height:1.05;text-shadow:0 4px 30px rgba(0,0,0,.65),0 1px 4px rgba(0,0,0,.5)}
.mv{position:absolute;inset:0;background:radial-gradient(ellipse 85% 20% at 50% 47%,rgba(43,20,32,.6),rgba(43,20,32,0))}
.mbrand{position:absolute;left:0;right:0;top:260px;text-align:center;font-weight:600;font-size:30px;letter-spacing:10px;opacity:.9;text-shadow:0 2px 10px rgba(0,0,0,.5)}
.msh{position:absolute;inset:0;background:linear-gradient(0deg,rgba(43,20,32,.88),rgba(43,20,32,.55) 50%,rgba(43,20,32,.25))}
.mend{position:absolute;left:80px;right:80px;top:640px;text-align:center}
.mend .t{font-family:'Cormorant Garamond',serif;font-weight:700;font-size:84px;line-height:1.05}
.mend .p{font-weight:800;font-size:110px;letter-spacing:-3px;margin-top:20px}
.mend .g{font-size:42px;font-weight:600;margin-top:18px;line-height:1.4}
.mend .c{display:inline-block;margin-top:50px;font-size:40px;font-weight:700;border:3px solid rgba(255,255,255,.8);border-radius:999px;padding:24px 50px}
"""
def mood(t): return f'<div class="mv"></div><div class="mood">{t}</div>'
BR = '<div class="mbrand">AKERKE COSMET</div>'
def mend(title, price, gift, cta):
    p = f'<div class="p">{price}</div>' if price else ''
    return f'<div class="msh"></div>{BR}<div class="mend"><div class="t">{title}</div>{p}<div class="g">{gift}</div><div class="c">{cta}</div></div>'

V = {}
V["8a_mood_janajyl_brv"] = {"music": ("music/916.mp3", 0, 1.0),
 "clips": [Hs(18354,1.0,2.2), Hs(12674,4.0,2.2), Hs(52042,4.0,2.3,0.4), Os("v6c.mp4",1.2,2.0),
           Hs(20743,5.0,2.0,0.4), Hs(46044,3.0,2.3), Hs(51553,9.0,2.0), Hs(12674,12.0,3.2)],
 "ov": [(0, 13.0, BR),
        (0.4, 4.4, mood("Жаңа жыл —<br>жаңа сен ✨")),
        (4.6, 8.5, mood("Өзіңе<br>уақыт бөл 🤍")),
        (8.7, 13.0, mood("Жарқыраған тері —<br>ең әдемі әшекей")),
        (13.0, 18.2, mend("Биоревитализация", "35 000 ₸", "+ аппараттық бет тазалау сыйлыққа 🎁<br>📍 Қызылорда", "Жазылу — директте"))]}
V["8b_mood_spa_plazma"] = {"music": ("music/660.mp3", 0, 1.1),
 "clips": [Hs(52141,1.0,2.4,0.45), Hs(52165,4.0,2.4), Hs(17456,2.0,2.2), Hs(52171,5.0,2.4,0.45),
           Hs(48616,4.0,2.4), Hs(46044,7.0,2.4), Hs(33472,8.0,3.4)],
 "ov": [(0, 12.0, BR),
        (0.4, 4.6, mood("Тыныштық.<br>Күтім.<br>Сен. 🤍")),
        (4.8, 9.6, mood("Табиғи жарқыл —<br>өз плазмаңнан 🌿")),
        (9.8, 14.2, mood("Тері — сенің<br>ең әдемі<br>киімің")),
        (14.2, 17.6, mend("Плазмолифтинг", "15 000 ₸", "+ аппараттық бет тазалау сыйлыққа 🎁<br>📍 Қызылорда", "Жазылу — директте"))]}
V["8c_mood_akerke_kabinet"] = {"music": ("music/351.mp3", 0, 1.0),
 "clips": [Os("v3c.mp4",4.7,1.8), Os("v3c.mp4",8.4,1.4), Os("v6c.mp4",0.0,2.0), Os("v6c.mp4",7.7,2.0),
           Os("v4c.mp4",15.4,2.0), Os("v6c.mp4",14.0,2.0), Os("v4c.mp4",61.9,1.8), Os("v2c.mp4",0.0,2.2), Hs(46044,8.0,3.6)],
 "ov": [(0, 15.2, BR),
        (0.3, 5.0, mood("Әр клиентке —<br>мұқият қол 🤍")),
        (5.2, 9.6, mood("Косметолог<br>Акерке")),
        (9.8, 15.2, mood("Сіздің теріңіз —<br>біздің қамқорлық")),
        (15.2, 18.8, mend("Желтоқсан акциялары 🎄", None,
           "Биоревитализация — <b>35 000 ₸</b><br>Плазмолифтинг — <b>15 000 ₸</b><br>+ аппараттық чистка сыйлыққа 🎁", "Жазылу — директте"))]}

if __name__ == "__main__":
    for k in (sys.argv[1:] or list(V)):
        B.build(k, V[k])

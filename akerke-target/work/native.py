"""Competitor-style creatives: karaoke VO, persistent 'tiktok' text, list format, premium gold."""
import json, os, sys, base64, subprocess
import build as B
from new_offers import H, O, fit

R = B.ROOT
OUTB = os.path.join(R, "..", "banners", "native"); os.makedirs(OUTB, exist_ok=True)

B.CSS += """
.loc{position:absolute;left:0;right:0;top:250px;text-align:center}
.loc span{display:inline-block;background:#e0262b;color:#fff;font-weight:800;font-size:36px;padding:14px 32px;border-radius:16px;box-shadow:0 4px 18px rgba(0,0,0,.3)}
.tt{position:absolute;left:50px;right:50px;top:350px;text-align:center;font-weight:900;font-size:58px;line-height:1.18;
 paint-order:stroke fill;-webkit-text-stroke:10px #000;text-shadow:0 4px 18px rgba(0,0,0,.4)}
.tt .y{color:#ffe14d}.tt .r{color:#ff4646}.tt .w{color:#fff}
.pr{position:absolute;left:40px;right:40px;top:1050px;text-align:center;font-weight:900;font-size:56px;line-height:1.2;color:#ffe14d;paint-order:stroke fill;-webkit-text-stroke:10px #000}
.kw{position:absolute;left:0;right:0;top:1360px;text-align:center}
.kw span{display:inline-block;background:#ffe14d;color:#111;font-weight:900;font-size:62px;text-transform:uppercase;padding:10px 28px;border-radius:14px;box-shadow:0 6px 20px rgba(0,0,0,.35)}
.lt{position:absolute;left:40px;right:40px;top:270px;text-align:center;font-weight:800;font-size:56px;line-height:1.15;text-shadow:0 0 6px #000,0 3px 14px rgba(0,0,0,.8)}
.lt small{display:block;font-size:44px;margin-top:6px}
.ll{position:absolute;left:70px;right:60px;top:1150px;font-weight:700;font-size:42px;line-height:1.45;text-shadow:0 0 6px #000,0 3px 14px rgba(0,0,0,.8)}
.ll .p{color:#ff4b4b;font-weight:900;font-size:66px;margin-top:14px;text-align:center}
.ll .c{text-align:center;font-size:44px}
"""

def words(name):
    return json.load(open(f"{R}/vo3/{name}.mp3.json"))

def karaoke(name, t0=0.3):
    ws = words(name); out = []
    for i, w in enumerate(ws):
        a = t0 + w["t"]; b = t0 + (ws[i+1]["t"] if i + 1 < len(ws) else w["t"] + w["d"] + 0.4)
        txt = w["w"].strip(",.!?—«»")
        if txt: out.append((round(a, 2), round(b, 2), f'<div class="kw"><span>{txt}</span></div>'))
    return out

LOC = '<div class="loc"><span>📍 Қызылорда · Косметолог Ақерке</span></div>'

def vo_len(name):
    return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f"{R}/vo3/{name}.mp3"]).decode())

V = {}
# ---- N1: BRV karaoke, single long take of Akerke ----
T = round(vo_len("brv") + 0.9, 2)
V["9a_brv_karaoke"] = {"vo": True, "vo_list": [("vo3/brv", 0.3)], "music": ("music/691.mp3", 0, 0.18),
 "clips": fit([O("v6c.mp4", 0.0, 26.0)], T),
 "ov": [(0, T, LOC + '<div class="tt"><span class="w">Жаңа жылды</span><br><span class="y">жаңа терімен қарсы ал! 🎄</span><br><span class="r">БИОРЕВИТАЛИЗАЦИЯ</span></div>'
                + '<div class="pr">35 000 ₸ + аппараттық<br>чистка СЫЙЛЫҚҚА 🎁</div>')] + karaoke("brv")}

# ---- N2: Plasma karaoke, raw process jump cuts ----
T = round(vo_len("plz") + 0.9, 2)
V["9b_plazma_karaoke"] = {"vo": True, "vo_list": [("vo3/plz", 0.3)], "music": ("music/691.mp3", 30, 0.18),
 "clips": fit([H(17456,1.5,1.6), H(31563,4.0,1.4), O("v6c.mp4",4.0,2.4,1), H(32079,3.0,2.4,0.4), O("v6c.mp4",10.9,2.4),
               H(32077,2.0,2.0,0.4), O("v1c.mp4",67.5,2.4), O("v1c.mp4",101.2,2.0), O("v6c.mp4",17.4,2.4,1),
               H(52154,2.0,2.0,0.4), O("v6c.mp4",20.7,3.0)], T),
 "ov": [(0, T, LOC + '<div class="tt"><span class="w">Табиғи жасару</span><br><span class="r">ПЛАЗМОЛИФТИНГ</span><br><span class="y">өз плазмаңызбен 🌿</span></div>'
                + '<div class="pr">15 000 ₸ + аппараттық<br>чистка СЫЙЛЫҚҚА 🎁</div>')] + karaoke("plz")}

# ---- N3/N4: list format "2 in 1", raw process, persistent text ----
def list_ov(title, sub, items, price):
    li = "".join(f"<div>{i}</div>" for i in items)
    return (f'<div class="lt">{title}<small>{sub}</small></div>'
            f'<div class="ll">{li}<div class="p">барлығы {price}</div><div class="c">үлгеріп жазылыңыз ⬇️</div></div>')
CHISTKA = [O("v1c.mp4",0.5,2.0), O("v1c.mp4",13.5,2.2), O("v1c.mp4",67.5,2.4), O("v1c.mp4",101.2,2.2), O("v1c.mp4",128.5,2.2)]
V["9c_plazma_2v1_tizim"] = {"music": ("music/691.mp3", 8, 0.9),
 "clips": CHISTKA + [H(17456,2.0,1.8), H(31563,5.0,1.6), O("v6c.mp4",1.2,2.4), O("v6c.mp4",4.0,2.4,1), H(32079,8.0,2.2,0.4), O("v6c.mp4",14.0,2.4)],
 "ov": [(0, 24.2, list_ov("Плазмолифтинг + чистка", "2-уі 1-де 🎁",
          ["1. Аппараттық чистка — сыйлыққа 🎁", "2. Плазмолифтинг", "Косметолог Ақерке · Қызылорда 📍"], "15 000 ₸"))]}
V["9d_brv_2v1_tizim"] = {"music": ("music/916.mp3", 5, 1.0),
 "clips": CHISTKA + [O("v6c.mp4",0.0,2.2), O("v6c.mp4",7.7,2.4), O("v6c.mp4",10.9,2.4,1), O("v6c.mp4",20.7,2.4), H(46044,3.0,2.2), H(12674,4.0,2.2)],
 "ov": [(0, 24.8, list_ov("Биоревитализация + чистка", "2-уі 1-де · Жаңа жылдық акция 🎄",
          ["1. Аппараттық чистка — сыйлыққа 🎁", "2. Биоревитализация", "Косметолог Ақерке · Қызылорда 📍"], "35 000 ₸"))]}

# ---- Premium gold (video window + static) ----
PCSS = """*{margin:0;padding:0;box-sizing:border-box}html,body{width:1080px;height:1920px;font-family:Montserrat,sans-serif;overflow:hidden;background:transparent}
.pbg{position:absolute;inset:0;background:radial-gradient(ellipse 70% 30% at 20% 12%,rgba(255,226,170,.35),transparent 60%),radial-gradient(ellipse 80% 40% at 90% 85%,rgba(255,214,150,.25),transparent 60%),linear-gradient(170deg,#5a4434 0%,#3b2a20 45%,#2a1d16 100%)}
.arc{position:absolute;border-radius:50%;border:3px solid rgba(255,220,160,.55);filter:drop-shadow(0 0 12px rgba(255,210,140,.6))}
.brand{position:absolute;left:0;right:0;top:262px;text-align:center;color:#f3dfc0;font-size:34px;letter-spacing:16px;font-weight:500}
.win{position:absolute;left:90px;top:330px;width:900px;height:690px;border-radius:44px;box-shadow:0 0 0 3px rgba(255,220,160,.6),0 20px 60px rgba(0,0,0,.5);overflow:hidden}
.win img{width:100%;height:100%;object-fit:cover}
.lbl{position:absolute;bottom:22px;padding:10px 26px;border-radius:999px;font-size:30px;font-weight:600;color:#fff;background:rgba(40,28,22,.75)}
.ttl{position:absolute;left:30px;right:30px;top:1040px;text-align:center;font-family:'Cormorant Garamond',serif;font-weight:700;font-size:100px;line-height:1;
 background:linear-gradient(180deg,#fff6e6,#f0cf98 55%,#c99a5a);-webkit-background-clip:text;color:transparent;filter:drop-shadow(0 4px 14px rgba(0,0,0,.5))}
.sub{position:absolute;left:0;right:0;top:1150px;text-align:center;color:#f6ead8;font-size:40px;font-weight:500}
.glass{position:absolute;left:90px;right:90px;top:1222px;height:110px;border-radius:28px;border:2px solid rgba(255,220,160,.7);background:rgba(255,240,220,.08);display:flex;align-items:center}
.glass div{flex:1;text-align:center;color:#fff;font-size:32px;font-weight:600;line-height:1.2}
.glass i{width:2px;height:60px;background:rgba(255,220,160,.5)}
.icons{position:absolute;left:60px;right:60px;top:1352px;display:flex}
.icons div{flex:1;text-align:center;color:#f6ead8;font-size:26px;line-height:1.25;border-right:1px solid rgba(255,220,160,.35)}
.icons div:last-child{border:none}
.icons svg{width:60px;height:60px;display:block;margin:0 auto 8px}
.price{position:absolute;left:140px;right:140px;top:1478px;height:110px;border-radius:999px;background:linear-gradient(180deg,#fbe6c2,#d9b27a);display:flex;align-items:center;justify-content:center;gap:28px;box-shadow:0 10px 30px rgba(0,0,0,.4)}
.price b{font-size:66px;font-weight:800;color:#2a1d16}.price i{width:3px;height:60px;background:#2a1d16;opacity:.5}.price span{font-size:32px;font-weight:700;color:#2a1d16;line-height:1.1}
"""
G = 'fill="none" stroke="#e9c48a" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"'
IC = {"drop": f'<svg viewBox="0 0 48 48"><path {G} d="M24 6C18 15 12 22 12 29a12 12 0 0024 0c0-7-6-14-12-23z"/></svg>',
      "wave": f'<svg viewBox="0 0 48 48"><path {G} d="M6 18c6-5 12 5 18 0s12 5 18 0M6 26c6-5 12 5 18 0s12 5 18 0M6 34c6-5 12 5 18 0s12 5 18 0"/></svg>',
      "spark": f'<svg viewBox="0 0 48 48"><path {G} d="M22 8l3 10 10 3-10 3-3 10-3-10-10-3 10-3zM37 30l1.5 4.5L43 36l-4.5 1.5L37 42l-1.5-4.5L31 36l4.5-1.5z"/></svg>',
      "leaf": f'<svg viewBox="0 0 48 48"><path {G} d="M40 8C20 8 8 18 8 32c0 4 2 8 2 8s4-2 8-2c14 0 22-12 22-30zM10 40L28 22"/></svg>'}

def premium(title, sub, glass, icons, price, win_html=""):
    ic = "".join(f'<div>{IC[k]}{t}</div>' for k, t in icons)
    hole = "M0,0 H1080 V1920 H0 Z M134,330 H946 A44,44 0 0 1 990,374 V956 A44,44 0 0 1 946,1000 H134 A44,44 0 0 1 90,956 V374 A44,44 0 0 1 134,330 Z"
    return f'''<div style="position:absolute;inset:0;clip-path:path(evenodd,'{hole}')"><div class="pbg"></div><div class="arc" style="width:1400px;height:900px;left:-300px;top:-420px"></div>
<div class="arc" style="width:1500px;height:700px;left:-200px;top:1500px"></div></div>
<div class="brand">AKERKE COSMET</div><div class="win" style="{"" if win_html else "background:transparent"}">{win_html}</div>
<div class="ttl">{title}</div><div class="sub">{sub}</div>
<div class="glass"><div>{glass[0]}</div><i></i><div>{glass[1]}</div></div>
<div class="icons">{ic}</div>
<div class="price"><b>{price}</b><i></i><span>+ аппараттық<br>чистка 🎁</span></div>'''

PREM = {
 "brv": ("БИОРЕВИТА-<br>ЛИЗАЦИЯ", "Косметолог Ақерке · Қызылорда", ("🎄 Жаңа жылдық<br>акция", "🎁 Аппараттық чистка<br>сыйлыққа"),
         [("drop","Терең<br>ылғалдандыру"),("wave","Серпімділік<br>артады"),("spark","Табиғи<br>жарқыл"),("leaf","Ұсақ әжімдер<br>азаяды")], "35 000 ₸"),
 "plz": ("ПЛАЗМО-<br>ЛИФТИНГ", "Косметолог Ақерке · Қызылорда", ("🌿 Өз плазмаңызбен<br>жасару", "🎁 Аппараттық чистка<br>сыйлыққа"),
         [("spark","Табиғи<br>жарқыл"),("wave","Коллаген<br>түзіледі"),("drop","Ылғал мен<br>сапа"),("leaf","Тез қалпына<br>келу")], "15 000 ₸"),
}
PCSS_TITLE_FIX = ".ttl{font-size:88px;top:1030px}.sub{top:1215px}.glass{top:1280px;height:100px}.glass div{font-size:28px}.icons{top:1400px}.icons div{font-size:24px}.icons svg{width:52px;height:52px}.price{top:1530px;height:96px}.price b{font-size:58px}.win{height:670px}"

def img64(p): return "data:image/jpeg;base64," + base64.b64encode(open(p, "rb").read()).decode()

def render(items):
    jp = os.path.join(R, "ov", "native_prem.json")
    json.dump({"css": PCSS + PCSS_TITLE_FIX, "items": items}, open(jp, "w"), ensure_ascii=False)
    subprocess.run(["node", os.path.join(R, "render_ov.js"), jp], check=True)

def make_premium():
    items = []
    for k, (t, s, g, ic, p) in PREM.items():
        items.append({"path": os.path.join(R, "ov", f"prem_{k}_frame.png"), "html": premium(t, s, g, ic, p)})
    # statics: left/right split inside window
    split = lambda a, b, la, lb: (f'<div style="display:flex;height:100%"><img src="{img64(a)}" style="width:50%"><img src="{img64(b)}" style="width:50%;border-left:3px solid rgba(255,220,160,.7)"></div>'
                                  f'<div class="lbl" style="left:22px">{la}</div><div class="lbl" style="right:22px">{lb}</div>')
    fr = os.path.join(R, "frames")
    items.append({"path": os.path.join(OUTB, "premium-brv35.png"), "html": premium(*PREM["brv"][:4], PREM["brv"][4],
                  win_html=split(f"{fr}/s_akerke_2.2.jpg", f"{fr}/s_glow.jpg", "Ақерке 🤍", "Ылғал 💧"))})
    items.append({"path": os.path.join(OUTB, "premium-plazma15.png"), "html": premium(*PREM["plz"][:4], PREM["plz"][4],
                  win_html=split(f"{fr}/p_tube.jpg", f"{fr}/p_inj2.jpg", "Өз плазмаңыз", "Процедура"))})
    render(items)

WIN = "scale=900:670:force_original_aspect_ratio=increase,crop=900:670,pad=1080:1920:90:330:black"
def W(c):
    pre = (c[3] + ",") if len(c) > 3 and c[3] else ""
    return (c[0], c[1], c[2], pre + WIN)

V["9e_brv_premium"] = {"music": ("music/916.mp3", 20, 1.0),
 "clips": [W(O("v6c.mp4",1.2,2.4)), W(O("v6c.mp4",4.0,2.4,1)), W(H(46044,3.0,2.2)), W(O("v6c.mp4",10.9,2.4)), W(H(12674,4.0,2.2)), W(O("v6c.mp4",20.7,2.4))],
 "ov": [(0, 14.0, "__prem_brv")]}
V["9f_plazma_premium"] = {"music": ("music/660.mp3", 10, 1.1),
 "clips": [W(H(17456,1.5,2.2)), W(H(31563,4.0,2.0)), W(O("v6c.mp4",4.0,2.4,1)), W(H(32079,3.0,2.4,0.4)), W(O("v6c.mp4",17.4,2.4)), W(H(46044,4.0,2.6))],
 "ov": [(0, 14.0, "__prem_plz")]}

_orig_render = B.render_overlays
def render_overlays(name, spec):
    if spec["ov"] and spec["ov"][0][2].startswith("__prem_"):
        return [os.path.join(R, "ov", f"prem_{spec['ov'][0][2][7:]}_frame.png")]
    return _orig_render(name, spec)
B.render_overlays = render_overlays

if __name__ == "__main__":
    names = sys.argv[1:] or list(V)
    if any("premium" in n for n in names) or names == ["statics"]:
        make_premium()
    for k in names:
        if k in V: B.build(k, V[k])

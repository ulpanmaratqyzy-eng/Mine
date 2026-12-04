"""Direct-sale static mockups 1080x1920 for Dec offers."""
import json, os, subprocess, base64
R = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(R, "..", "banners", "dec")
os.makedirs(OUT, exist_ok=True)

def img(name):
    return "data:image/jpeg;base64," + base64.b64encode(open(f"{R}/frames/{name}.jpg", "rb").read()).decode()

CSS = """*{margin:0;padding:0;box-sizing:border-box}html,body{width:1080px;height:1920px;font-family:Montserrat,sans-serif;color:#fff;overflow:hidden;background:#2b1420}
.bg{position:absolute;inset:0;background-size:cover;background-position:center}
.gt{position:absolute;left:0;right:0;top:0;height:900px;background:linear-gradient(180deg,rgba(43,20,32,.88),rgba(43,20,32,.4) 60%,rgba(43,20,32,0))}
.gb{position:absolute;left:0;right:0;bottom:0;height:1150px;background:linear-gradient(0deg,rgba(43,20,32,.97),rgba(43,20,32,.85) 55%,rgba(43,20,32,0))}
.safe{position:absolute;left:80px;right:80px;top:250px;bottom:340px;display:flex;flex-direction:column}
.ny{display:inline-block;align-self:flex-start;background:linear-gradient(90deg,#c9a24a,#f1d98a);color:#2b1420;font-weight:800;font-size:34px;letter-spacing:2px;padding:14px 30px;border-radius:999px}
.tag{display:inline-block;align-self:flex-start;background:#b8395f;font-weight:700;font-size:34px;letter-spacing:2px;padding:14px 30px;border-radius:999px;text-transform:uppercase}
.serif{font-family:'Cormorant Garamond',serif;font-weight:700}
.h{font-weight:900;line-height:1.02;letter-spacing:-2px;text-shadow:0 4px 24px rgba(0,0,0,.45)}
.price{font-weight:900;letter-spacing:-6px;line-height:.95}
.gift{display:flex;align-items:center;gap:26px;background:#fff;color:#2b1420;border-radius:36px;padding:30px 38px;margin-top:28px}
.gift .e{font-size:80px}.gift small{display:block;font-size:28px;font-weight:700;letter-spacing:3px;color:#b8395f}
.gift b{font-size:46px;font-weight:800;line-height:1.1}
.cta{margin-top:34px;border-radius:999px;font-weight:800;font-size:48px;text-align:center;padding:36px 20px;box-shadow:0 10px 40px rgba(0,0,0,.35)}
.addr{font-size:36px;font-weight:600;color:#ffd9c6;margin-top:24px;text-align:center}
.coupon{position:relative;background:#fff;color:#2b1420;border-radius:40px;padding:56px 50px;margin-top:40px}
.coupon:before,.coupon:after{content:"";position:absolute;top:50%;width:70px;height:70px;border-radius:50%;background:#2b1420;transform:translateY(-50%)}
.coupon:before{left:-35px}.coupon:after{right:-35px}
.coupon .ttl{font-size:34px;font-weight:800;letter-spacing:4px;color:#b8395f;text-align:center}
.coupon .row{display:flex;justify-content:space-between;align-items:baseline;font-size:42px;font-weight:700;padding:20px 0}
.coupon .row b{font-size:56px;font-weight:900}
.coupon .cut{border-top:5px dashed #e6c9d2;margin:18px 0}
.coupon .free b{color:#b8395f}
.coupon .tot{text-align:center;font-size:38px;font-weight:800;color:#7a1f3d}
.chk{font-size:40px;font-weight:700;line-height:1.55;margin-top:24px}
.chk div:before{content:"✓ ";color:#ffb7c9;font-weight:900}
"""
ADDR = '<div class="addr">📍 Қызылорда қ. · Косметолог Акерке</div>'
GIFT = '<div class="gift"><div class="e">🎁</div><div><small>СЫЙЛЫҚҚА</small><b>Аппараттық<br>бет тазалау</b></div></div>'

items = []
def add(name, html):
    items.append({"path": os.path.join(OUT, name + ".png"), "html": html})

# BRV 35k — festive price
add("brv35-1-baga", f'''<div class="bg" style="background-image:url({img("s_glow")})"></div><div class="gt"></div><div class="gb"></div>
<div class="safe"><span class="ny">🎄 ЖАҢА ЖЫЛДЫҚ АКЦИЯ</span>
<div class="serif" style="font-size:104px;line-height:1;margin-top:30px">Биоревита-<br>лизация</div>
<div style="margin-top:auto"><div class="price" style="font-size:230px">35 000<span style="font-size:120px"> ₸</span></div>
{GIFT}<div class="cta" style="background:#b8395f">Директке «ЖАҢА ЖЫЛ» жаз</div>{ADDR}</div></div>''')

# BRV 35k — coupon
add("brv35-2-kupon", f'''<div class="bg" style="background-image:url({img("s_tree")});filter:blur(6px) brightness(.55);transform:scale(1.05)"></div>
<div class="safe"><span class="ny" style="align-self:center">🎄 ЖАҢА ЖЫЛДЫҚ КУПОН</span>
<div class="h" style="font-size:88px;text-align:center;margin-top:40px">2 процедура —<br>1 баға</div>
<div class="coupon"><div class="ttl">AKERKE COSMET</div>
<div class="row"><span>Биоревитализация</span><b>35 000 ₸</b></div>
<div class="cut"></div>
<div class="row free"><span>Аппараттық чистка</span><b>0 ₸ 🎁</b></div>
<div class="cut"></div><div class="tot">Купон жаңа жылға дейін жарамды</div></div>
<div style="margin-top:auto"><div class="cta" style="background:linear-gradient(90deg,#c9a24a,#f1d98a);color:#2b1420">Скриншот жасап, директке жібер</div>{ADDR}</div></div>''')

# BRV 35k — expert Akerke
add("brv35-3-maman", f'''<div class="bg" style="background-image:url({img("s_akerke_2.2")});background-position:center 0;top:-60px"></div><div class="gb" style="height:1050px"></div>
<div class="safe"><span class="ny">🎄 Жаңа жылдық акция</span>
<div style="margin-top:auto"><span class="tag">Білікті маман</span>
<div class="h" style="font-size:84px;margin-top:18px">Косметолог Акерке</div>
<div style="font-size:46px;font-weight:700;margin-top:20px">Биоревитализация</div>
<div class="price" style="font-size:180px">35 000 ₸</div>
<div style="font-size:46px;font-weight:700;margin-top:10px">+ аппараттық чистка <span style="color:#ffb7c9">СЫЙЛЫҚҚА</span> 🎁</div>
<div class="cta" style="background:#b8395f">Орын брондау → Директ</div></div></div>''')

# Plasma 15k — price
add("plazma15-1-baga", f'''<div class="bg" style="background-image:url({img("s_tubes")})"></div><div class="gt"></div><div class="gb"></div>
<div class="safe"><span class="tag" style="background:#7a1f3d">Акция</span>
<div class="h" style="font-size:112px;margin-top:26px">ПЛАЗМО-<br>ЛИФТИНГ</div>
<div style="font-size:44px;font-weight:600;margin-top:20px">Өз плазмаңызбен табиғи жасару 🌿</div>
<div style="margin-top:auto"><div class="price" style="font-size:230px">15 000<span style="font-size:120px"> ₸</span></div>
{GIFT}<div class="cta" style="background:#7a1f3d">Директке «ПЛАЗМА» жаз</div>{ADDR}</div></div>''')

# Plasma 15k — checklist
add("plazma15-2-aserler", f'''<div class="bg" style="background-image:url({img("s_jaw")})"></div><div class="gt"></div><div class="gb" style="height:1350px"></div>
<div class="safe"><span class="tag" style="background:#7a1f3d">Плазмолифтинг</span>
<div class="h" style="font-size:88px;margin-top:26px">Қандай әсер<br>береді? 👇</div>
<div style="margin-top:auto"><div class="chk">
<div>Табиғи жарқыл</div><div>Ылғалдылық пен сапа</div><div>Ұсақ әжімдер азаяды</div><div>Коллаген түзіледі</div>
<div>Безеуден кейін қалпына келу</div><div>Тонус пен серпімділік</div><div>Тез қалпына келу</div></div>
<div style="display:flex;align-items:baseline;gap:24px;margin-top:26px"><div class="price" style="font-size:150px">15 000 ₸</div></div>
<div style="font-size:42px;font-weight:700">+ аппараттық чистка <span style="color:#ffb7c9">СЫЙЛЫҚҚА</span> 🎁</div>
<div class="cta" style="background:#7a1f3d">Директке «ПЛАЗМА» жаз</div></div></div>''')

# Plasma 15k — 2 for 1 split card
add("plazma15-3-2v1", f'''<div class="bg" style="background-image:url({img("s_inj")})"></div><div class="gt"></div><div class="gb"></div>
<div class="safe"><span class="tag" style="background:#7a1f3d">Шектеулі акция ⏳</span>
<div class="h" style="font-size:96px;margin-top:26px">1 бағаға —<br><span style="color:#ffc2d1">2 процедура</span></div>
<div style="margin-top:auto"><div class="coupon" style="margin-top:0">
<div class="row"><span>Плазмолифтинг</span><b>15 000 ₸</b></div><div class="cut"></div>
<div class="row free"><span>Аппараттық чистка</span><b>0 ₸ 🎁</b></div></div>
<div class="cta" style="background:#7a1f3d">Директке «ПЛАЗМА» жаз</div>{ADDR}</div></div>''')

jp = os.path.join(R, "ov", "sales_mockups.json")
json.dump({"css": CSS, "items": items}, open(jp, "w"), ensure_ascii=False)
subprocess.run(["node", os.path.join(R, "render_ov.js"), jp], check=True)

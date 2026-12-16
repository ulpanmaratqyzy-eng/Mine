"""Reference-style (big yellow sticker on a single take) creatives, short ~10s with VO."""
import json, os, sys, subprocess
import build as B
from new_offers import H, O, fit
R = B.ROOT

B.CSS += """
.sb{position:absolute;left:0;right:0;top:255px;text-align:center;font-family:Unbounded,Montserrat,sans-serif;font-weight:900;font-size:40px;letter-spacing:1px;color:#fff;text-shadow:0 2px 12px rgba(0,0,0,.55)}
.sb small{display:block;font-family:Montserrat;font-weight:700;font-size:28px;letter-spacing:6px;margin-top:4px}
.st{position:absolute;left:30px;right:30px;top:830px;text-align:center;color:#ffe600;font-family:Unbounded,Montserrat,sans-serif;
 text-shadow:0 3px 18px rgba(0,0,0,.55),0 1px 3px rgba(0,0,0,.6)}
.st .a{font-weight:700;font-size:50px;line-height:1}
.st .b{font-weight:900;font-size:156px;line-height:1.02;letter-spacing:-6px;white-space:nowrap}
.st .c{display:flex;justify-content:space-between;font-weight:700;font-size:40px;padding:0 70px;margin-top:-6px}
.sl{position:absolute;left:0;right:0;top:1470px;text-align:center;font-weight:800;font-size:36px;color:#fff;text-shadow:0 0 6px #000,0 2px 12px rgba(0,0,0,.8)}
"""
SB = '<div class="sb">AKERKE COSMET<small>ҚЫЗЫЛОРДА</small></div>'
SL = '<div class="sl">📍 Қызылорда · Косметолог Ақерке</div>'
def st(a, b, l, r, size=None):
    s = f' style="font-size:{size}px"' if size else ''
    return f'<div class="st"><div class="a">{a}</div><div class="b"{s}>{b}</div><div class="c"><span>{l}</span><span>{r}</span></div></div>'

def vlen(n): return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f"{R}/vo4/{n}.mp3"]).decode())

V = {}
T = round(vlen("a") + 0.8, 2)
V["10a_brv_stiker"] = {"vo": True, "vo_list": [("vo4/a", 0.3)], "music": ("music/691.mp3", 60, 0.15),
 "clips": fit([O("v6c.mp4", 1.0, 14.0)], T),
 "ov": [(0, T, SB + SL + st("биоревитализация", "35 000 ₸", "+ чистка", "сыйлыққа 🎁"))]}
T = round(vlen("b") + 0.8, 2)
V["10b_plazma_stiker"] = {"vo": True, "vo_list": [("vo4/b", 0.3)], "music": ("music/691.mp3", 90, 0.15),
 "clips": fit([O("v2c.mp4", 0.0, 8.0), O("v6c.mp4", 13.0, 6.0)], T),
 "ov": [(0, T, SB + SL + st("плазмолифтинг", "15 000 ₸", "+ чистка", "сыйлыққа 🎁"))]}
T = round(vlen("c") + 0.8, 2); h = 4.6
V["10c_brv_chistka100"] = {"vo": True, "vo_list": [("vo4/c", 0.3)], "music": ("music/691.mp3", 120, 0.15),
 "clips": fit([O("v3c.mp4", 14.0, 6.0), O("v3c.mp4", 64.0, 6.0)], T),
 "ov": [(0, h, SB + SL + st("аппараттық чистка", "−100%", "биоревитпен", "бірге 🎁")),
        (h, T, SB + SL + st("биоревитализация", "35 000 ₸", "+ чистка", "сыйлыққа 🎁"))]}
T = round(vlen("d") + 0.8, 2); h = 4.4
V["10d_plazma_chistka100"] = {"vo": True, "vo_list": [("vo4/d", 0.3)], "music": ("music/691.mp3", 150, 0.15),
 "clips": fit([O("v4c.mp4", 40.0, 12.0)], T),
 "ov": [(0, h, SB + SL + st("аппараттық чистка", "−100%", "плазмамен", "бірге 🎁")),
        (h, T, SB + SL + st("плазмолифтинг", "15 000 ₸", "+ чистка", "сыйлыққа 🎁"))]}

if __name__ == "__main__":
    for k in (sys.argv[1:] or list(V)):
        B.build(k, V[k])

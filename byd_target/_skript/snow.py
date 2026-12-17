import random, math, os
from PIL import Image, ImageDraw, ImageFilter
random.seed(7); W,H=540,960; T=8; FPS=30; N=T*FPS
fl=[]
for i in range(110):
    r=random.choice([1.5,2,2.5,3,3.5,4,5])
    fl.append(dict(x=random.uniform(0,W),y=random.uniform(0,H),r=r,k=1 if r<3.5 else 2,ph=random.uniform(0,6.28),amp=random.uniform(6,22),a=random.randint(150,235)))
os.makedirs('snowf',exist_ok=True)
for f in range(N):
    t=f/FPS; im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    for p in fl:
        y=(p['y']+p['k']*H*t/T)%H; x=p['x']+p['amp']*math.sin(2*math.pi*t/T*2+p['ph'])
        d.ellipse([x-p['r'],y-p['r'],x+p['r'],y+p['r']],fill=(255,255,255,p['a']))
    im.filter(ImageFilter.GaussianBlur(0.8)).save(f'snowf/{f:04d}.png')

"""python3 mix.py <жұмыс папкасы> <3|4> <музыка нөмірі> <шығатын mp4>"""
import subprocess, sys, wave
import numpy as np
S, v, mus, out = sys.argv[1:5]
A = {'3': [('c1', .15), ('c2', 2.55), ('c3', 5.4), ('c4', 7.55), ('c5', 10.0), ('c6', 14.1), ('c7', 17.3)],
     '4': [('d1', .15), ('d2', 2.0), ('d3', 3.0), ('d4', 4.15), ('d5', 5.5), ('d6', 8.5), ('d7', 11.1), ('d8', 13.9)]}[v]
D = {'3': 20.4, '4': 18.8}[v]
sr = 44100
rng = np.random.default_rng(1)
x = np.zeros(int(D * sr) + sr)


def put(t, y):
    i = int(t * sr)
    x[i:i + len(y)] += y


n = int(.12 * sr)
q = np.arange(n) / sr
POP = np.sin(2 * np.pi * (700 - 2500 * q) * q) * np.exp(-q * 40) * .4
m = int(.4 * sr)
f = np.fft.rfft(rng.standard_normal(m))
fr = np.fft.rfftfreq(m, 1 / sr)
f[(fr < 250) | (fr > 1800)] = 0
W = np.fft.irfft(f, m)
WH = W / abs(W).max() * np.sin(np.pi * np.linspace(0, 1, m)) ** 2 * .35
if v == '3':
    for _, s in A[1:]:
        put(s - .2, WH)
    for t in (10.25, 12.5, 15.0):
        put(t, POP)
else:
    for t in (2.0, 3.0, 4.15, 5.5, 6.95):
        put(t, POP)
    for t in (8.3, 10.9, 13.7):
        put(t, WH)
    for i in range(5):
        put(11.35 + i * .3, POP)
w = wave.open(f'{S}/fx{v}.wav', 'wb')
w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
w.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes()); w.close()
cmd = ['ffmpeg', '-v', 'error', '-y', '-framerate', '30', '-i', f'{S}/g{v}/%04d.jpg', '-i', f'{S}/music/{mus}.mp3', '-i', f'{S}/fx{v}.wav']
g = ''
for i, (a, s) in enumerate(A):
    cmd += ['-i', f'{S}/vo/{a}.mp3']
    g += f'[{i+3}]adelay={int(s*1000)}:all=1[v{i}];'
g += ''.join(f'[v{i}]' for i in range(len(A))) + f'amix=inputs={len(A)}:normalize=0,volume=1.6,apad,asplit[vo][sc];'
g += f'[1]atrim=0:{D},volume=0.45,afade=t=out:st={D-1.3}:d=1.3[mu];[mu][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=350[md];'
g += f'[vo][md][2]amix=inputs=3:normalize=0,atrim=0:{D},loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000[a]'
cmd += ['-filter_complex', g, '-map', '0:v', '-map', '[a]', '-t', str(D), '-c:v', 'libx264', '-crf', '18', '-vf', 'scale=out_range=tv',
        '-pix_fmt', 'yuv420p', '-color_range', 'tv', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out]
subprocess.run(cmd, check=True)

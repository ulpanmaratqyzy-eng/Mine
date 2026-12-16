# Synthesized instrumental "Jingle Bells" (public domain, J. Pierpont 1857) – celesta + bells + bass + sleigh bells
import numpy as np, wave
SR = 44100; BPM = 120; beat = 60 / BPM
N = {'C4':261.63,'D4':293.66,'E4':329.63,'F4':349.23,'G4':392.0,'A4':440.0,'B4':493.88,
     'C5':523.25,'D5':587.33,'E5':659.25,'F5':698.46,'G5':783.99,'A5':880.0,'C3':130.81,'D3':146.83,'E3':164.81,'F3':174.61,'G3':196.0,'A3':220.0,'B2':123.47,'G2':98.0,'A2':110.0,'F2':87.31,'D2':73.42,'C2':65.41}
A = [('E5',1),('E5',1),('E5',2)]
B1 = [('E5',1),('G5',1),('C5',1.5),('D5',.5),('E5',4)]
F1 = [('F5',1),('F5',1),('F5',1.5),('F5',.5),('F5',1),('E5',1),('E5',1),('E5',.5),('E5',.5)]
melody = A + A + B1 + F1 + [('E5',1),('D5',1),('D5',1),('E5',1),('D5',2),('G5',2)] + A + A + B1 + F1 + [('G5',1),('G5',1),('F5',1),('D5',1),('C5',4)]
chords = ['C','C','C','C','F','C','D7','G7','C','C','C','C','F','C','G7','C']
CH = {'C':['C4','E4','G4'],'F':['F4','A4','C5'],'D7':['D4','F4','A4'],'G7':['G4','B4','D5']}
BASS = {'C':('C3','G2'),'F':('F2','C3'),'D7':('D3','A2'),'G7':('G2','D3')}
total = 64 * beat + 2.5
out = np.zeros(int(total * SR))
def add(sig, t):
    i = int(t * SR); out[i:i + len(sig)] += sig[:len(out) - i]
def celesta(f, dur, amp=.32):
    t = np.arange(int((dur + 1.4) * SR)) / SR
    env = np.exp(-t * 3.2) * np.minimum(1, t / .004)
    s = np.sin(2*np.pi*f*t) + .35*np.sin(2*np.pi*2*f*t)*np.exp(-t*6) + .12*np.sin(2*np.pi*4*f*t)*np.exp(-t*10) \
        + .08*np.sin(2*np.pi*2.76*f*t)*np.exp(-t*8)
    return amp * env * s
def pad(fs, dur, amp=.05):
    t = np.arange(int(dur * SR)) / SR
    env = np.minimum(1, t / .4) * np.minimum(1, (dur - t) / .5)
    s = sum(np.sin(2*np.pi*f*t) + .3*np.sin(2*np.pi*f*1.003*t) for f in fs)
    return amp * env * s
def bass(f, dur, amp=.22):
    t = np.arange(int(dur * SR)) / SR
    env = np.exp(-t * 2.5) * np.minimum(1, t / .01)
    return amp * env * (np.sin(2*np.pi*f*t) + .25*np.sin(2*np.pi*2*f*t))
rng = np.random.default_rng(7)
def sleigh(amp=.05):
    n = int(.12 * SR); t = np.arange(n) / SR
    noise = rng.standard_normal(n)
    noise = np.diff(np.concatenate([[0], noise]))  # high-pass-ish
    jingles = sum(np.sin(2*np.pi*f*t) for f in (5200, 6400, 7900)) * .3
    return amp * np.exp(-t * 40) * (noise + jingles)
t0 = 0.0
pos = 0
for n, d in melody:
    add(celesta(N[n], d * beat), t0 + pos * beat); add(celesta(N[n] / 2, d * beat, .08), t0 + pos * beat); pos += d
for bar, ch in enumerate(chords):
    bt = t0 + bar * 4 * beat
    add(pad([N[x] / 2 for x in CH[ch]], 4 * beat + .3), bt)
    r, fth = BASS[ch]
    add(bass(N[r], 2 * beat), bt); add(bass(N[fth], 2 * beat), bt + 2 * beat)
    for k in range(8): add(sleigh(.06 if k % 2 == 0 else .035), bt + k * beat / 2)
# final ring
add(celesta(N['C5'], 2, .25), t0 + 64 * beat); add(celesta(N['E5'], 2, .18), t0 + 64 * beat); add(celesta(N['G5'], 2, .15), t0 + 64 * beat)
# simple reverb (feedback delays)
rev = out.copy()
for dly, g in ((.031, .35), (.047, .3), (.073, .25), (.113, .2), (.167, .15)):
    k = int(dly * SR); tmp = np.zeros_like(out); tmp[k:] = out[:-k] * g; rev += tmp
out = rev / np.max(np.abs(rev)) * .9
st = np.stack([out, np.roll(out, 300)], 1)
w = wave.open('../assets/music_jingle.wav', 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((st * 32767).astype(np.int16).tobytes()); w.close()
print(total)

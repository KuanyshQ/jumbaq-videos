import numpy as np, wave, sys
SR = 48000; DUR = 36.3
VK=[0,2.45,5.45,8.8,13.15,18.35,23.05,27.85,33.2]; RK=[0,3.0,6.75,12.5,16.9,23.15,27.0,31.8,36.3]
N = int(SR * DUR); L = np.zeros(N); R = np.zeros(N)
rng = np.random.default_rng(7)

def add(sig, t, gain=1.0, pan=0.0):
    t = float(np.interp(t, VK, RK))
    i = int(t * SR); j = min(N, i + len(sig))
    if i >= N: return
    s = sig[:j - i] * gain
    L[i:j] += s * np.sqrt((1 - pan) / 2) * 1.41; R[i:j] += s * np.sqrt((1 + pan) / 2) * 1.41

def env(n, a, d):  # attack/decay seconds, exp decay
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) / d)

def lowpass(x, fc):
    a = np.exp(-2 * np.pi * fc / SR); y = np.zeros_like(x); z = 0.0
    # vectorised one-pole via lfilter-like loop on blocks (simple loop ok for short sigs)
    for k in range(len(x)): z = (1 - a) * x[k] + a * z; y[k] = z
    return y

def sweep_noise(dur, f0, f1, up=True):
    n = int(dur * SR); x = rng.standard_normal(n)
    # time-varying one-pole lowpass
    fc = np.geomspace(f0, f1, n); a = np.exp(-2 * np.pi * fc / SR); y = np.zeros(n); z = 0.0
    for k in range(n): z = (1 - a[k]) * x[k] + a[k] * z; y[k] = z
    y = y - lowpass(y, 120)
    shape = np.sin(np.linspace(0, np.pi, n)) ** (1.5 if up else 2)
    if up: shape = shape * np.linspace(.3, 1, n)
    return y * shape / (np.abs(y).max() + 1e-9)

def whoosh(t, g=.55, dur=.45):
    add(sweep_noise(dur, 300, 6000), t - dur * .6, g, -.3)
    add(sweep_noise(dur * .9, 400, 5000), t - dur * .55, g * .8, .3)

def impact(t, g=.9, f=55):
    n = int(.9 * SR); tt = np.arange(n) / SR
    body = np.sin(2 * np.pi * (f + 90 * np.exp(-tt * 30)) * tt) * env(n, .002, .28)
    click = rng.standard_normal(n) * env(n, .0005, .012)
    add(body + .5 * click, t, g)

def pop(t, g=.35, f=900, pan=0):
    n = int(.12 * SR); tt = np.arange(n) / SR
    s = np.sin(2 * np.pi * (f * (1 + 1.5 * np.exp(-tt * 60))) * tt) * env(n, .001, .03)
    add(s, t, g, pan)

def clack(t, g=.5, pan=0):  # dice / wood hit
    n = int(.15 * SR); tt = np.arange(n) / SR
    s = (np.sin(2 * np.pi * 1800 * tt) + .6 * np.sin(2 * np.pi * 2900 * tt) + .4 * np.sin(2 * np.pi * 4300 * tt)) * env(n, .0005, .018)
    s += rng.standard_normal(n) * env(n, .0003, .006) * .8
    add(s, t, g, pan)

def tick(t, g=.25, pan=0):
    n = int(.03 * SR); s = rng.standard_normal(n) * env(n, .0002, .004)
    s = s - lowpass(s, 2000); add(s, t, g, pan)

def sparkle(t, dur=1.2, g=.18, seed=0):
    r = np.random.default_rng(seed)
    for k in range(int(dur * 22)):
        f = r.uniform(3000, 7500); n = int(.25 * SR); tt = np.arange(n) / SR
        add(np.sin(2 * np.pi * f * tt) * env(n, .002, .05), t + r.uniform(0, dur), g * r.uniform(.4, 1), r.uniform(-.8, .8))

def riser(t, dur, g=.35):
    add(sweep_noise(dur, 200, 9000, up=True), t, g)

def thump(t, g=.6):
    impact(t, g, 75)

# ---- air bed (very soft brown-ish noise)
bed = lowpass(rng.standard_normal(N), 400); bed /= np.abs(bed).max()
L += bed * .035; R += np.roll(bed, 2000) * .035

# ---- S1
riser(0.0, 0.6, .25); sparkle(0.2, .6, .12, 1)
for i, tt in enumerate([.25, .47, .69, .91]): pop(tt + .08, .3, 700 + 150 * i, (-1) ** i * .3)
riser(1.6, .85, .35); whoosh(2.45, .7)
# ---- S2 dice
add(sweep_noise(.9, 300, 7000), 2.4, .35)  # star spin-in whoosh
for k, x in enumerate([1 / 2.75, 2 / 2.75, 2.5 / 2.75]):
    thump(2.4 + x, .5 * (.6 ** k)); pop(2.4 + x, .25 * (.6 ** k), 1200 + 300 * k)
sparkle(2.9, .6, .12, 9)
impact(3.42, 1.0, 48); sparkle(3.42, .9, .15, 2)
for i in range(11): tick(2.4 + 1.25 + i * .045 + .25, .35, -.6 + i * .12)
pop(4.35, .3, 1100); whoosh(5.45, .7)
# ---- S3 montage cuts
for i in range(7):
    c = 5.5 + 1.1 * i; impact(c, .55, 60); tick(c, .5); pop(c + .05, .2, 1400)
    if i: add(sweep_noise(.25, 500, 7000), c - .18, .35, (-1) ** i * .4)
whoosh(13.15, .7)
# ---- S4 box
riser(13.25, 1.0, .25); thump(14.38, .5); sparkle(14.4, .9, .16, 3)
for i in range(4):
    pop(14.85 + i * .18, .35, 800 + 120 * i, -.4 + i * .27)
whoosh(18.35, .65)
# ---- S5 calendar + flaps
thump(18.85, .45); tick(18.4, .3); pop(18.42, .25, 900)
tt = 19.4
while tt < 21.2: tick(tt, .22, rng.uniform(-.5, .5)); tt += .042
for i in range(4): clack(20.2 + i * .2, .45, -.45 + .3 * i)
pop(20.65, .25, 1000); whoosh(23.05, .65)
# ---- S6 pin
n = int(.6 * SR); tm = np.arange(n) / SR
add(np.sin(2 * np.pi * np.cumsum(np.linspace(2200, 500, n)) / SR) * env(n, .05, .5) * .5, 23.65, .22)
for k, x in enumerate([1 / 2.75, 2 / 2.75, 2.5 / 2.75]): thump(24.0 + .7 * x, .55 * (.55 ** k))
n = int(.5 * SR); tm = np.arange(n) / SR
add(np.sin(2 * np.pi * (180 + 60 * np.sin(2 * np.pi * 9 * tm) * np.exp(-tm * 6)) * tm) * env(n, .002, .18), 24.26, .35)
add(sweep_noise(.4, 300, 4000), 24.45, .35); pop(24.9, .2, 900)
whoosh(27.85, .65)
# ---- S7
for i in range(2): pop(27.95 + .1 + i * .18, .3, 800 + 200 * i)
impact(28.25, .8, 50); sparkle(28.2, 2.8, .2, 4)
for i in range(3): pop(28.7 + i * .2, .28, 900 + 150 * i, -.3 + .3 * i)
sparkle(29.5, 1.5, .1, 5); riser(31.7, 1.0, .12)

# ---- master: soft clip + fade out
mix = np.stack([L, R], 1)
fade = np.ones(N); fs = int(35.4 * SR); fade[fs:] = np.linspace(1, 0, N - fs)
mix *= fade[:, None]
mix = np.tanh(mix * 1.1) / np.tanh(1.1)
mix *= .89 / np.abs(mix).max()
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype('<i2').tobytes())
print('ok')

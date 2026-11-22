import numpy as np, wave, sys
SR = 48000
DUR = 17.34
N = int(SR * DUR)
t = np.arange(N) / SR
rng = np.random.default_rng(7)

def env(points):
    xs = [p[0] for p in points]; ys = [p[1] for p in points]
    return np.interp(t, xs, ys)

def lp(x, cutoff):
    # one-pole lowpass with (possibly time-varying) cutoff
    cutoff = np.broadcast_to(cutoff, x.shape)
    a = np.exp(-2 * np.pi * cutoff / SR)
    y = np.empty_like(x); s = 0.0
    for i in range(len(x)):
        s = (1 - a[i]) * x[i] + a[i] * s
        y[i] = s
    return y

def lp_fast(x, cutoff, order=2):
    # block-wise approximation for speed
    out = x.copy()
    for _ in range(order):
        out = lp(out, cutoff)
    return out

def saw(f, phase=0.0):
    ph = np.cumsum(np.broadcast_to(f, t.shape) / SR) + phase
    return 2 * (ph % 1.0) - 1

def note(n):
    return 440.0 * 2 ** ((n - 69) / 12)

L = np.zeros(N); R = np.zeros(N)

# 1) deep drone (D1/D2) building through the opening
d = sum(np.sin(2 * np.pi * note(m) * t * (1 + dt)) for m, dt in [(26, 0), (38, 0.0015), (38, -0.0012)])
d *= env([(0, 0), (0.8, 0.15), (4.5, 0.35), (9.6, 0.5), (9.9, 0.0), (13.5, 0)])
L += d * 0.5; R += d * 0.5

# 2) airy noise wind (camera glide), band-limited
wn = rng.standard_normal(N)
wind = lp_fast(wn, 900, 2) - lp_fast(wn, 150, 1)
wind *= env([(0, 0), (1.0, 0.25), (4.0, 0.35), (6.8, 0.6), (9.6, 0.9), (9.85, 0), (13.5, 0)])
L += wind * 0.18; R += np.roll(wind, 900) * 0.18

# 3) shimmer when the light appears (f62 ~ 2.6s): high detuned sines with tremolo
sh = np.zeros(N)
for m in [81, 86, 88, 93]:
    for dt in (-0.003, 0.003):
        sh += np.sin(2 * np.pi * note(m) * (1 + dt) * t + rng.uniform(0, 6))
sh *= (0.6 + 0.4 * np.sin(2 * np.pi * 5.5 * t))
sh *= env([(0, 0), (2.4, 0), (3.4, 0.05), (6.5, 0.035), (9.0, 0.02), (9.8, 0), (13.5, 0)])
L += sh * 0.6; R += np.roll(sh, 300) * 0.6

# 4) riser into the reveal (6.5 -> 9.8s): rising filtered saw cluster
rise_f = env([(0, 110), (6.5, 110), (9.8, 220)])
rs = sum(saw(rise_f * k * (1 + dt)) for k in (1, 1.5, 2) for dt in (-0.004, 0.004))
rs = lp_fast(rs, env([(0, 200), (6.5, 200), (9.8, 5000), (13.5, 5000)]), 2)
rs *= env([(0, 0), (6.5, 0), (9.6, 0.12), (9.82, 0.0), (13.5, 0)])
L += rs * 0.5; R += rs * 0.5

# 5) impact at logo landing (f236 -> 9.83s)
T0 = 9.83
k = t >= T0
tt = np.clip(t - T0, 0, None)
boom = np.sin(2 * np.pi * (45 * tt + 30 * (1 - np.exp(-tt * 18)) / 18)) * np.exp(-tt * 2.2) * k
crack = lp_fast(rng.standard_normal(N), 3000, 1) * np.exp(-tt * 14) * k
L += boom * 0.9 + crack * 0.5; R += boom * 0.9 + crack * 0.5

# 6) warm brass-like D major chord blooming after the impact
chord = [38, 45, 50, 54, 57, 62, 66]
br = np.zeros(N)
for m in chord:
    for dt in (-0.0025, 0.0, 0.0025):
        br += saw(note(m) * (1 + dt), rng.uniform())
cut = env([(0, 300), (T0, 300), (T0 + 0.25, 2600), (T0 + 2.0, 1300), (13.5, 900), (17.34, 700)])
br = lp_fast(br, cut, 2)
br *= env([(0, 0), (T0 - 0.02, 0), (T0 + 0.08, 0.10), (T0 + 1.2, 0.085), (12.6, 0.065), (16.2, 0.05), (17.3, 0)])
L += br * 0.9; R += br * 0.9

# 7) sparkle chimes (f256 ~ 10.67s, f272 ~ 11.33s)
for T1, pan, base in [(10.67, 0.35, 93), (11.33, 0.75, 98)]:
    tt = np.clip(t - T1, 0, None); k = t >= T1
    ch = sum(np.sin(2 * np.pi * note(base) * r * tt) * a for r, a in [(1, 1), (2.76, 0.4), (5.4, 0.2)])
    ch *= np.exp(-tt * 3.0) * k * 0.12
    L += ch * (1 - pan); R += ch * pan

# simple stereo reverb (exponential noise IR)
irn = int(SR * 2.2)
irt = np.arange(irn) / SR
ir_l = rng.standard_normal(irn) * np.exp(-irt * 3.0)
ir_r = rng.standard_normal(irn) * np.exp(-irt * 3.0)
ir_l[:int(0.02 * SR)] = 0; ir_r[:int(0.027 * SR)] = 0
def conv(x, ir):
    n = len(x) + len(ir)
    F = np.fft.rfft(x, n) * np.fft.rfft(ir, n)
    return np.fft.irfft(F, n)[:len(x)]
wl = conv(L, ir_l); wr = conv(R, ir_r)
wl /= np.max(np.abs(wl)) + 1e-9; wr /= np.max(np.abs(wr)) + 1e-9
L = L / (np.max(np.abs(L)) + 1e-9) + 0.35 * wl
R = R / (np.max(np.abs(R)) + 1e-9) + 0.35 * wr
# master fade + normalize
fade = env([(0, 0), (0.3, 1), (16.3, 1), (17.34, 0)])
L *= fade; R *= fade
pk = max(np.max(np.abs(L)), np.max(np.abs(R)))
L = np.tanh(L / pk * 1.1) * 0.89; R = np.tanh(R / pk * 1.1) * 0.89
out = (np.stack([L, R], 1) * 32767).astype(np.int16)
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(out.tobytes())
print('audio ok')

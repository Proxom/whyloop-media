# p129 automatic watch: kinematics + HARD GATE 5.2 checks. Units mm / rad / s. Writes geom.json + kin.json.
# Watch back faces the camera (+z). Gravity = -y on screen. psi = case tilt (arm swing, in the watch's own plane, as when walking).
# Rotor = physical pendulum on its pivot: world angle th of its centre of mass. th'' = -wn^2 sin(th + pi/2) - c (th' - psi')  (bearing + winding drag couple it to the case)
# phi = th - psi = rotor angle in the case. Rotor gear (z20) meshes the reverser input wheel (z16): both ways.
# Reverser output pinion (z8, coaxial) only ever turns one way: out = -(20/16) * cumulative |d phi|. It drives the barrel ratchet wheel (z30) -> arbor winds the mainspring.
import json, math, numpy as np
from shapely.geometry import Polygon
from shapely import affinity
vo = json.load(open('vo/vo.json')); D = [d['dur'] for d in vo]
VO_AT = [0.25, 4.1, 8.95, 15.45, 19.05, 22.75, 26.6]
LOOP = 31.6
T = dict(cutIn=3.75, s1=3.95, s2=8.8, s3=15.3, s4=19.0, flipA=22.45, s5=22.6, flipB=26.15, ans=26.35, back=30.2)
for i in range(len(VO_AT) - 1): assert VO_AT[i] + D[i] < VO_AT[i + 1], ('VO overlap', i)
assert VO_AT[-1] + D[-1] < LOOP - 0.8
M = 0.35; Z = dict(rotor=20, rev=16, out=8, bar=30)
rp = {k: Z[k] * M / 2 for k in Z}
P = dict(rotor=(0.0, 0.0), rev=(0.0, rp['rotor'] + rp['rev']))
a = math.radians(150); d = rp['out'] + rp['bar']; P['bar'] = (P['rev'][0] + d * math.cos(a), P['rev'][1] + d * math.sin(a))
P['bal'] = (10.4, 3.6)
FPS = 120; N = int(round(LOOP * FPS)) + 1; tt = np.arange(N) / FPS
sm = lambda u: np.clip(u, 0, 1) ** 2 * (3 - 2 * np.clip(u, 0, 1))
def ramp(t, a, b): return sm((t - a) / (b - a))
D2R = math.pi / 180
# ---- case tilt psi(t): amplitude envelope x sin(phase) ----
def psi_of(t):
    # start + end: same 1.6 s swing, so the last frame flows into the first
    p0 = 32 * D2R * (1 - ramp(t, 3.2, 4.4)) * math.sin(2 * math.pi * t / 1.6) if t < 4.4 else 0.0
    pe = 32 * D2R * ramp(t, 26.3, 27.1) * math.sin(2 * math.pi * (t - LOOP) / 1.6) if t > 26.3 else 0.0
    pm = 0.0
    if 9.0 < t < 22.4:
        # frequency 1/2.4 Hz (s2, readable), 1/1.8 Hz from s3; phase integrated so it stays smooth
        f1, f2, tc = 1 / 2.4, 1 / 1.8, T['s3']
        ph = 2 * math.pi * (f1 * (min(t, tc) - 9.0) + (f2 * (t - tc) if t > tc else 0))
        amp = 40 * D2R * ramp(t, 9.0, 9.7) * (1 - 0.25 * ramp(t, 18.6, 19.4)) * (1 - ramp(t, 21.6, 22.4))
        pm = amp * math.sin(ph)
    return p0 + pe + pm
psi = np.array([psi_of(t) for t in tt])
dpsi = np.gradient(psi, tt)
# ---- rotor pendulum, 3 passes for a periodic loop ----
wn, c = 2 * math.pi * 1.25, 2 * 0.28 * 2 * math.pi * 1.25
sub = 10; dt = 1 / (FPS * sub)
th, w = -math.pi / 2, 0.0
for pas in range(3):
    TH = np.zeros(N)
    for i in range(N):
        TH[i] = th
        if i == N - 1: break
        for k in range(sub):
            u = k / sub; dp = dpsi[i] * (1 - u) + dpsi[i + 1] * u
            acc = -wn * wn * math.sin(th + math.pi / 2) - c * (w - dp); w += acc * dt; th += w * dt
    th = TH[-1]  # carry state into the next pass (start state = end state)
TH = TH - (round((TH[0] + math.pi / 2) / (2 * math.pi)) * 2 * math.pi)
phi = TH - psi
dphi = np.diff(phi, prepend=phi[0])
A = np.cumsum(np.abs(dphi))                     # cumulative rotor swing in the case (rad), both directions
# reverser: input follows phi (both ways); output pinion turns one way only
rev_in = np.array([-(Z['rotor'] / Z['rev']) * p + math.pi / Z['rev'] + (math.pi / 2) * (1 + Z['rotor'] / Z['rev']) for p in phi])   # final angle (mesh phase for a centre at 90 deg)
out = -(Z['rotor'] / Z['rev']) * A
# hidden correction while the dial faces the camera, so out(LOOP) = out(0) - k * 6 pi (barrel + spring + pinion all repeat)
k6 = math.ceil((-out[-1]) / (6 * math.pi)); corr_total = -(k6 * 6 * math.pi) - out[-1]
corr = corr_total * np.array([ramp(t, T['flipA'] + 0.6, T['flipB'] - 0.6) for t in tt])
out = out + corr
bar = np.array([-(Z['out'] / Z['bar']) * o + math.pi / Z['bar'] + a * (1 + Z['out'] / Z['bar']) for o in out])   # final angle (mesh phase for a centre at 150 deg)   # barrel ratchet wheel / arbor angle (CCW = winding)
# mainspring: wound turns n = n0 + W - R; W = winding turns (arbor travel / 2 pi, no correction), R = running (unwinds while the dial shows, and as much as is wound at the end)
W = (Z['out'] / Z['bar']) * (Z['rotor'] / Z['rev']) * A / (2 * math.pi)
Wd0 = W[np.searchsorted(tt, T['flipA'])]; Wd1 = W[np.searchsorted(tt, T['flipB'])]
R = np.array([(Wd0 * ramp(t, T['flipA'] + 0.3, T['flipB'] - 0.3)) + ((W[-1] - Wd0) * ramp(t, T['flipA'] + 0.3, T['flipB'] - 0.3)) for t in tt])
n = W - R
print('psi max deg', round(np.abs(psi).max() / D2R, 1), '| rotor world dev from down max deg', round(np.abs(TH + math.pi / 2).max() / D2R, 1),
      '| swing in case total deg', round(A[-1] / D2R), '| barrel turns', round(W[-1], 2), '| loop dTH deg', round((TH[-1] - TH[0]) / D2R, 2), 'dpsi', round(psi[-1] - psi[0], 4))
# flip: 0 = back toward the camera, 1 = dial toward the camera
flip = np.array([ramp(t, T['flipA'], T['flipA'] + 0.55) * (1 - ramp(t, T['flipB'], T['flipB'] + 0.55)) for t in tt])
shot = np.array([0 if t < T['cutIn'] else 1 if t < T['flipA'] else 2 if t < T['flipB'] + 0.25 else 3 for t in tt])
# ---- HARD GATE 5.2: gear teeth never overlap (involute outlines, same as kit.gearOutline) ----
def outline(z, m, pa=20, backlash=0.05, ppf=8):
    rp_ = z * m / 2; rb = rp_ * math.cos(pa * D2R); ra = rp_ + m; rf = max(rp_ - 1.25 * m, 0.5 * m)
    inv = lambda a: math.tan(a) - a; half = math.pi / (2 * z) - backlash / (2 * rp_) + inv(pa * D2R); pts = []
    for i in range(z):
        cc = i * 2 * math.pi / z; fl = []
        for k in range(ppf + 1):
            r = max(rb, rf) + (ra - max(rb, rf)) * k / ppf; aa = math.acos(min(1, rb / r)); fl.append((r, inv(aa)))
        a0, a1, gap = cc - half, cc + half, math.pi / z
        fr, to = cc - 2 * gap + half + 0.012, a0 - 0.012
        for k in range(1, 4): x = fr + (to - fr) * k / 3; pts.append((rf * math.cos(x), rf * math.sin(x)))
        if rb > rf: pts.append((rb * 0.995 * math.cos(a0), rb * 0.995 * math.sin(a0)))
        for r, e in fl: pts.append((r * math.cos(a0 + e), r * math.sin(a0 + e)))
        for r, e in fl[::-1]: pts.append((r * math.cos(a1 - e), r * math.sin(a1 - e)))
        if rb > rf: pts.append((rb * 0.995 * math.cos(a1), rb * 0.995 * math.sin(a1)))
        pts.append((rf * math.cos(a1 + 0.012), rf * math.sin(a1 + 0.012)))
    return Polygon(pts).buffer(0)
G = {k: outline(Z[k], M) for k in Z}
def placed(k, ang, at): return affinity.translate(affinity.rotate(G[k], ang, origin=(0, 0), use_radians=True), *at)
worst = {'rotor-rev': 0, 'out-bar': 0}; mind = {'rotor-rev': 9, 'out-bar': 9}
for i in range(0, N, 1):
    ra_ = phi[i]; rv = rev_in[i]
    a1 = placed('rotor', ra_, P['rotor']); a2 = placed('rev', rv, P['rev'])
    b1 = placed('out', out[i], P['rev']); b2 = placed('bar', bar[i], P['bar'])
    for key, x, y in [('rotor-rev', a1, a2), ('out-bar', b1, b2)]:
        ov = x.intersection(y).area; worst[key] = max(worst[key], ov); mind[key] = min(mind[key], x.distance(y))
print('gear overlap area max (mm2)', worst, '| min gap', {k: round(v, 4) for k, v in mind.items()})
KIN_OK = all(v < 1e-6 for v in worst.values())
# barrel vs rotor gear / balance clearance (same plane parts)
cl = {'bar-rotorgear': math.dist(P['bar'], P['rotor']) - (rp['bar'] + M) - (rp['rotor'] + M), 'bar-bal': math.dist(P['bar'], P['bal']) - (rp['bar'] + M) - 4.3,
      'rev-bal': math.dist(P['rev'], P['bal']) - (rp['rev'] + M) - 4.3, 'bar-edge': 18.0 - (math.hypot(*P['bar']) + rp['bar'] + M)}
print('static clearances mm', {k: round(v, 2) for k, v in cl.items()}); KIN_OK = KIN_OK and all(v > 0.2 for v in cl.values())
print('KIN PASS' if KIN_OK else 'KIN FAIL')
rows = [[round(float(x), 5) for x in (tt[i], psi[i], TH[i], phi[i], rev_in[i], out[i], bar[i], n[i], flip[i], shot[i], np.sign(dphi[i]))] for i in range(N)]
json.dump(rows, open('kin.json', 'w'))
json.dump(dict(LOOP=LOOP, T=T, VO_AT=VO_AT, M=M, Z=Z, P=P, RP=rp, FPS_K=FPS, KIN_OK=KIN_OK, n_range=[float(n.min()), float(n.max())], n_s4=[float(n[np.searchsorted(tt, T['s4'])]), float(n[np.searchsorted(tt, T['flipA'])])]), open('geom.json', 'w'), indent=1)

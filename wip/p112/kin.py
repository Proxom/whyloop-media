# p112 utility knife slide lock "WHAT LOCKS / THE BLADE?" kinematics + HARD GATE 5.2 checks. Units mm, s. Knife-local coords: x forward (blade out), y up (button side), z = thickness (section z = 0).
# Handle top wall underside y = YTW (inside), notches (width NW, depth ND) at x = XN0 + k*P. The lock piece (button + tooth) rides on the blade holder, pushed up by a spring;
# pressing the button by d moves it down. The holder (with the blade) slides by s only while the tooth is clear of the notches. Rows: [t, s, d, cut, shot]
import json, math
FPS_K = 120
VO = [d['dur'] for d in json.load(open('vo/vo.json'))]
T = dict(vo0=0.15, cutIn=2.0, sect=3.2, s1=3.3, vo1=3.45, s2=7.6, vo2=7.75, pressA=8.2, pressB=8.6, slideA=9.4, slideB=10.9, s3=11.5, vo3=11.65, relA=12.6, relB=12.75,
         s4=14.6, vo4=14.75, tug=16.2, tug2=17.6, tug3=18.4, ans=19.5, vo5=19.65)
LOOP = 23.2
BACK = 1.5   # push-back play (gap drawn bigger): tooth 4 mm in a 7 mm notch
starts = [T['vo0'], T['vo1'], T['vo2'], T['vo3'], T['vo4'], T['vo5']]; nxt = [T['cutIn'], T['s2'], T['s3'], T['s4'], T['ans'], LOOP - 0.8]
for i in range(6): assert starts[i] + VO[i] < nxt[i], ('VO overlap', i, round(starts[i] + VO[i], 2), nxt[i])
G = dict(P=9.0, NW=7.0, ND=3.0, XN0=-25.0, NK=6, YTW=10.5, YTOP=15.0, X0=10.0, TOOTH_X=-35.0, TW=4.0, TTOP=13.2, BTN_B=19.5, DMAX=3.6, NOSE=48.0, NOSE_T=3.0,
         BLADE=[[-30, -9], [31, -9], [19, 9], [-18, 9]], SPR_Y0=-2.0, SPR_Y1=6.0, SPR_R=2.2, SPR_W=0.4, SPR_N=3, HOLD=[-56, -14, -9, -2], SLOT=[-37.0, 13.0])
P = G['P']
def ease(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)
def seg(t, a, b, v0, v1): return v0 if t <= a else (v1 if t >= b else v0 + (v1 - v0) * ease((t - a) / (b - a)))
HOOK = dict(pA=0.2, pB=0.4, sA=0.45, sB=1.05, rA=1.15, rB=1.27, s0=0.0, s1=3 * P)
def state(t):
    if t < T['cutIn']:
        h = HOOK; d = seg(t, h['pA'], h['pB'], 0, G['DMAX']) - seg(t, h['rA'], h['rB'], 0, G['DMAX']); s = seg(t, h['sA'], h['sB'], h['s0'], h['s1']); return s, d, 1.0, 0, 0.0
    d = seg(t, T['pressA'], T['pressB'], 0, G['DMAX']) - seg(t, T['relA'], T['relB'], 0, G['DMAX'])
    s = seg(t, T['slideA'], T['slideB'], 2 * P, 4 * P)
    # cutting load: the blade + holder + tooth are pushed back until the tooth's back face hits the notch wall (linear, stops dead), then two more pushes only jolt the knife
    if t > T['tug']: s -= BACK * min(1.0, (t - T['tug']) / 0.14)
    j = 0.0
    for a in (T['tug'] + 0.14, T['tug2'], T['tug3']):
        if a <= t < a + 0.35: j += 0.45 * math.sin((t - a) * 2 * math.pi * 14) * math.exp(-(t - a) / 0.08)
    cut = 0.0 if t < T['sect'] else 1.0
    return s, d, cut, 1, j
rows = []
for i in range(int(LOOP * FPS_K) + 2):
    t = i / FPS_K; s, d, cut, shot, j = state(t); rows.append([round(t, 5), s, d, cut, shot, j])
# ---- HARD GATE 5.2 checks ----
notch = [G['XN0'] + k * P for k in range(G['NK'])]
for t, s, d, cut, shot, j in rows:
    tx = G['X0'] + G['TOOTH_X'] + s; ttop = G['TTOP'] - d
    if ttop > G['YTW'] - 1e-6:   # tooth reaches into the top wall: it must sit inside a notch
        assert any(abs(tx - n) + G['TW'] / 2 <= G['NW'] / 2 + 1e-6 for n in notch), ('tooth in the wall', t, tx, ttop)
        assert ttop <= G['YTW'] + G['ND'] - 0.2, 'tooth hits the notch bottom'
    assert G['BTN_B'] - d > G['YTOP'] + 0.5, ('button hits the handle top', t)
    assert G['SPR_Y1'] - d - G['SPR_Y0'] > (G['SPR_N'] + 2) * 2 * G['SPR_W'] + 0.3, ('spring solid', t)
    # stem stays in the slot, holder stays inside the handle, the blade tip only leaves through the nose
    sx0, sx1 = G['X0'] - 46 + s, G['X0'] - 38 + s; assert G['SLOT'][0] <= sx0 and sx1 <= G['SLOT'][1], ('stem out of the slot', t)
    assert G['X0'] + G['HOLD'][1] + s < G['NOSE'] - 1, ('holder hits the nose', t)
for a, c in zip(rows, rows[1:]):   # nothing moves without a cause: the blade slides only while the button is pressed far enough, or (inside the notch play) under the cutting load
    if abs(c[1] - a[1]) > 1e-9 and c[4] == a[4]:
        if T['tug'] <= c[0] <= T['tug'] + 0.15: continue
        assert c[2] >= G['TTOP'] - G['YTW'] + 0.5 and a[2] >= G['TTOP'] - G['YTW'] + 0.5, ('blade slid while locked', c[0])
# the push-back ends exactly on the notch wall (tooth back face = wall), and the tooth was centred before it
k4 = G['XN0'] + 4 * P; tx_end = G['X0'] + G['TOOTH_X'] + rows[-1][1]
assert abs((tx_end - G['TW'] / 2) - (k4 - G['NW'] / 2)) < 1e-6, ('push-back does not end on the wall', tx_end)
assert abs(BACK - (G['NW'] - G['TW']) / 2) < 1e-9
G.update(LOOP=LOOP, T=T, FPS_K=FPS_K, HOOK=HOOK, BACK=BACK)
json.dump(G, open('geom.json', 'w'), indent=1); json.dump([[round(v, 5) for v in r] for r in rows], open('kin.json', 'w'))
print('kin PASS: notch pitch %.0f, tooth %.0f in notch %.0f, press %.1f (tooth clears by %.1f), blade out %.0f -> %.0f mm' % (P, G['TW'], G['NW'], G['DMAX'], G['YTW'] - (G['TTOP'] - G['DMAX']), G['X0'] + 31 + 2 * P - G['NOSE'] - 3, G['X0'] + 31 + 4 * P - G['NOSE'] - 3))

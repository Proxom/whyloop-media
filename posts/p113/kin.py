# p113 binder clip "WHAT KEEPS IT / SHUT?" kinematics + HARD GATE 5.2 checks. Units mm, s. Profile plane xy (clip width along z), jaws at the bottom (y 0), back at the top.
# Each side plate pivots (the spring steel bends) about its back corner C; the wire handle's foot sits in the loop at the jaw tip and its leg rests on the corner (fulcrum),
# so squeezing the handle ends together turns side + handle about C and pries the jaw open. Folding: the handle turns about its loop axis, away from the body.
# Rows: [t, phi_deg (jaw opening rotation, + = open), psi_deg (handle fold, 0 = up, + = folded outward/down), shot]
import json, math
FPS_K = 120
VO = [d['dur'] for d in json.load(open('vo/vo.json'))]
T = dict(vo0=0.15, cutIn=1.85, side=2.2, s1=2.3, vo1=2.45, s2=7.9, vo2=8.05, sqA=10.0, sqB=11.4, s3=13.4, vo3=13.55, relA=14.05, relB=14.35, s4=16.6, vo4=16.75, fdA=17.2, fdB=18.6, ans=19.9, vo5=20.05)
LOOP = 23.8
starts = [T['vo0'], T['vo1'], T['vo2'], T['vo3'], T['vo4'], T['vo5']]; nxt = [T['cutIn'], T['s2'], T['s3'], T['s4'], T['ans'], LOOP - 0.8]
for i in range(6): assert starts[i] + VO[i] < nxt[i], ('VO overlap', i, round(starts[i] + VO[i], 2), nxt[i])
G = dict(C=[10.0, 22.0], TIP=[3.0, 0.0], TS=0.8, RL=1.6, RW=0.65, LE=28.0, ZL=12.0, W=16.0, PAPER=3.0, PMAX=20.0, PSI_MAX=0.0)
C, TIP = G['C'], G['TIP']
def rot(p, c, a): x, y = p[0] - c[0], p[1] - c[1]; return (c[0] + x * math.cos(a) - y * math.sin(a), c[1] + x * math.sin(a) + y * math.cos(a))
# right side (x > 0); the left side mirrors. Opening phi turns the right side about C clockwise seen from +z? tip moves +x when the side turns by -phi (tip below C)
def side_pts(phi):  # inner-face tip, corner, loop centre
    a = math.radians(phi); tip = rot(TIP, C, a)
    d = (C[0] - TIP[0], C[1] - TIP[1]); L = math.hypot(*d); n = (d[1] / L, -d[0] / L)        # outward normal of the right side (points +x)
    lc0 = (TIP[0] + n[0] * (G['TS'] + G['RL']), TIP[1] + n[1] * (G['TS'] + G['RL']) + 0.6); lc = rot(lc0, C, a)
    f0 = (C[0] + n[0] * (G['TS'] + G['RW']), C[1] + n[1] * (G['TS'] + G['RW'])); f = rot(f0, C, a)
    return tip, lc, f, n
def handle_end(phi, psi):
    tip, lc, f, n = side_pts(phi); u = (f[0] - lc[0], f[1] - lc[1]); L = math.hypot(*u); u = (u[0] / L, u[1] / L)
    e = (lc[0] + u[0] * (L + G['LE']), lc[1] + u[1] * (L + G['LE'])); return rot(e, lc, -math.radians(psi)), lc, L + G['LE']
# fold target: the handle points straight down along the paper
tip0, lc0, f0, n0 = side_pts(0); u0 = math.atan2(f0[1] - lc0[1], f0[0] - lc0[0]); G['PSI_MAX'] = math.degrees(u0 - (-math.pi / 2)); G['LC0'] = lc0; G['F0'] = f0
# phi that just touches the paper (clamped state) is 0 by construction (TIP inner face at x = PAPER); squeeze opens to PMAX
def ease(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)
def seg(t, a, b, v0, v1): return v0 if t <= a else (v1 if t >= b else v0 + (v1 - v0) * ease((t - a) / (b - a)))
def state(t):
    if t < T['cutIn']: return seg(t, 0.2, 0.6, 0, G['PMAX']) - seg(t, 1.15, 1.27, 0, G['PMAX']), 0.0, 0
    phi = seg(t, T['sqA'], T['sqB'], 0, G['PMAX']) - seg(t, T['relA'], T['relB'], 0, G['PMAX'])
    psi = seg(t, T['fdA'], T['fdB'], 0, G['PSI_MAX'])
    return phi, psi, 1
rows = []
for i in range(int(LOOP * FPS_K) + 2):
    t = i / FPS_K; phi, psi, shot = state(t); rows.append([round(t, 5), phi, psi, shot])
# ---- HARD GATE 5.2 checks ----
for t, phi, psi, shot in rows:
    tip, lc, f, n = side_pts(phi)
    assert tip[0] >= G['PAPER'] - 1e-6, ('jaw cuts into the paper', t, tip)
    assert phi <= G['PMAX'] + 1e-9 and phi >= -1e-9
    e, lcc, Lh = handle_end(phi, psi)
    assert e[0] > 1.5, ('handle crosses the middle', t, e)                 # the two handle ends never cross
    # folding happens only while the jaws are closed, and the handle leg stays outside the paper face
    if psi > 1e-6: assert phi < 1e-6, 'fold while open'
    for k in range(1, 21):
        q = (lcc[0] + (e[0] - lcc[0]) * k / 20, lcc[1] + (e[1] - lcc[1]) * k / 20)
        if q[1] < 0: assert q[0] > G['PAPER'] + G['RW'] + 0.1, ('handle into the paper', t, q)
        # outside the body: right of the side line (C -> tip) when above the jaws
        if 0 < q[1] < C[1]:
            sx = tip[0] + (C[0] - tip[0]) * (q[1] - tip[1]) / (C[1] - tip[1]); assert q[0] >= sx + G['TS'] - 1e-6, ('handle through the side', t, q)
for a, c in zip(rows, rows[1:]):   # nothing moves without a cause: the jaws open only while the handles are up (squeezed)
    if c[1] > a[1] + 1e-9: assert c[2] < 1e-6, ('jaws opened with folded handles', c[0])
G.update(LOOP=LOOP, T=T, FPS_K=FPS_K)
json.dump(G, open('geom.json', 'w'), indent=1); json.dump([[round(v, 5) for v in r] for r in rows], open('kin.json', 'w'))
tipo = side_pts(G['PMAX'])[0]; e0 = handle_end(0, 0)[0]; e1 = handle_end(G['PMAX'], 0)[0]
print('kin PASS: jaw gap at full squeeze %.1f mm each side (paper %.0f mm), handle ends %.1f -> %.1f mm apart, handle travel %.1f mm, fold %.0f deg' % (tipo[0] - G['PAPER'], 2 * G['PAPER'], 2 * e0[0], 2 * e1[0], math.hypot(e0[0] - e1[0], e0[1] - e1[1]), G['PSI_MAX']))

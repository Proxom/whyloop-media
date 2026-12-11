# p111 caulk gun drive plate "WHY ONLY / FORWARD?" kinematics + HARD GATE 5.2 checks. Units mm, s. Section plane z = 0, rod axis = x axis (forward +x).
# Drive plate (gripping plate): thickness TP, hole DH, on a smooth rod DR. It tips (bottom forward) until the hole edges touch the rod:
#   the opening across the rod = DH cos(th) - TP sin(th); it equals DR at th = THB (bind). Rotation about the hole centre (on the axis).
# Trigger pivots at P; its tongue nub (radius RN) pushes the plate's rear face below the rod. A spring (wall <-> plate front face) returns the plate.
# Back plate (release plate) at XB is tipped the other way (bottom back) at THB: it lets the rod go forward and bites if the rod tries to go back.
# Rows: [t, xr (rod advance), xc (drive plate centre x), th_deg, phi_deg (trigger squeeze), bth_deg (back plate), cut, shot]
import json, math
FPS_K = 120
VO = [d['dur'] for d in json.load(open('vo/vo.json'))]
T = dict(vo0=0.15, cutIn=2.3, fadeA=2.45, fadeB=2.9, s1=2.95, vo1=3.1, bars=4.2, s2=8.3, vo2=8.45, s3=13.4, vo3=13.55, s4=17.6, vo4=17.75, tug=18.3,
         upA=18.15, upB=18.45, bkA=18.6, bkB=19.4, dnA=19.6, dnB=19.8, ans=22.6, vo5=22.75)
BACK = 6.0   # release demo: thumb stands the back plate up, caulk pressure slides the rod back 6 mm, release -> it bites
LOOP = 27.2
# cycles: tilt start, tilt end (bite), push end, untilt end, slide-back end; push starts at 'pa'
CYC = [dict(ta=0.3, tb=0.6, pa=0.6, pb=1.1, ua=1.45, ub=1.7, bb=2.05, shot=0),
       dict(ta=6.1, tb=7.9, pa=10.2, pb=12.2, ua=14.6, ub=15.3, bb=16.5, shot=1),
       dict(ta=23.2, tb=23.45, pa=23.45, pb=24.05, ua=24.4, ub=24.6, bb=25.0, shot=1)]
starts = [T['vo0'], T['vo1'], T['vo2'], T['vo3'], T['vo4'], T['vo5']]; nxt = [T['cutIn'], T['s2'], T['s3'], T['s4'], T['ans'], LOOP - 0.8]
for i in range(6): assert starts[i] + VO[i] < nxt[i], ('VO overlap', i, round(starts[i] + VO[i], 2), nxt[i])
G = dict(DR=8.0, DH=10.0, TP=2.5, STROKE=8.0, XC0=-26.0, PU=16.0, PD=-26.0, WALL=0.0, RN=2.5, P=[-33.0, -50.0], LT=26.0,
         XB=-60.0, BU=14.0, BD=-36.0, HEAD_R=-47.0, HEAD_T=21.5, HEAD_B=-30.0, YSPR=-15.0, SPR_R=5.6, SPR_W=0.9, BSPR_R=3.2, BSPR_W=0.6,
         HF=[[-24.0, -30.0], [-52.0, -140.0]], HR=[[-47.0, -30.0], [-78.0, -140.0]], TRIG_L=[15.0, -82.0], TRIG_W=12.0, TUBE_R=24.0, TUBE_X0=4.0, TUBE_X1=214.0)
DR, DH, TP = G['DR'], G['DH'], G['TP']
def opening(th): return DH * math.cos(th) - TP * math.sin(th)
lo, hi = 0.0, 1.0
for _ in range(60):
    m = (lo + hi) / 2; lo, hi = (m, hi) if opening(m) > DR else (lo, m)
THB = lo; G['THB'] = math.degrees(THB)
def ease(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)
def seg(t, a, b, v0, v1): return v0 if t <= a else (v1 if t >= b else v0 + (v1 - v0) * ease((t - a) / (b - a)))
def state(t):
    shot = 0 if t < T['cutIn'] else 1
    xr = 0.0; xc = G['XC0']; th = 0.0; bth = -THB
    for c in CYC:
        if c['shot'] != shot: continue
        if t <= c['ta']: break
        th = seg(t, c['ta'], c['tb'], 0, THB)
        push = seg(t, c['pa'], c['pb'], 0, G['STROKE'])
        xr += push
        if t < c['ua']: xc = G['XC0'] + push
        else:
            th = seg(t, c['ua'], c['ub'], THB, 0); xc = seg(t, c['ub'], c['bb'], G['XC0'] + G['STROKE'], G['XC0'])
        # back plate: dragged toward upright while the rod moves forward, springs back to the bite after
        bth = -THB + 4.0 * math.radians(1) * (seg(t, c['pa'] - 0.05, c['pa'] + 0.15, 0, 1) - seg(t, c['pb'], c['pb'] + 0.2, 0, 1))
        if c is CYC[1]:   # release demo between cycle 2 and cycle 3
            up = seg(t, T['upA'], T['upB'], 0, 1) - seg(t, T['dnA'], T['dnB'], 0, 1)
            if T['upA'] < t < T['dnB'] + 1e-9: bth = -THB + (THB - math.radians(6.0)) * up   # stood up to 6 deg: hole wide open, its spring not solid
            xr -= seg(t, T['bkA'], T['bkB'], 0, BACK)
    return xr, xc, th, bth, shot
# plate geometry helpers: plate centre (xc, 0), tilt th (bottom forward). u = in-plane up (-sin, cos), n = normal forward (cos, sin)
def face_x(xc, th, y, side):  # x of the rear (side -1) / front (+1) face at height y
    return xc + (side * TP / 2 - y * math.sin(th)) / math.cos(th)
def nub(phi):
    P = G['P']; a0 = math.atan2(G['NUB0'][0] - P[0], G['NUB0'][1] - P[1]); L = G['LT']
    return (P[0] + L * math.sin(a0 + phi), P[1] + L * math.cos(a0 + phi))
# rest: nub touches the upright rear face at y = -12
G['NUB0'] = [G['XC0'] - TP / 2 - G['RN'], -12.0]; G['LT'] = math.hypot(G['NUB0'][0] - G['P'][0], G['NUB0'][1] - G['P'][1])
def sdist(xc, th, q):  # signed distance of point q from the rear face plane (positive = behind the plate)
    n = (math.cos(th), math.sin(th)); return -((q[0] - xc) * n[0] + q[1] * n[1]) - TP / 2
def solve_phi(xc, th):
    lo, hi = -0.2, 1.2
    for _ in range(60):
        m = (lo + hi) / 2; lo, hi = (m, hi) if sdist(xc, th, nub(m)) > G['RN'] else (lo, m)
    return lo
def rot(p, a, P):  # rotate point p (trigger local, relative to P) clockwise by a
    x, y = p; return (P[0] + x * math.cos(a) + y * math.sin(a), P[1] - x * math.sin(a) + y * math.cos(a))
def cross(o, a, b): return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
rows = []
for i in range(int(LOOP * FPS_K) + 2):
    t = i / FPS_K; xr, xc, th, bth, shot = state(t); phi = solve_phi(xc, th)
    cut = 1.0 if t < T['cutIn'] else (0.0 if t < T['fadeA'] else ease((t - T['fadeA']) / (T['fadeB'] - T['fadeA'])))
    rows.append([round(t, 5), xr, xc, math.degrees(th), math.degrees(phi), math.degrees(bth), cut, shot])
# ---- HARD GATE 5.2 checks ----
for t, xr, xc, thd, phd, bthd, cut, shot in rows:
    th, phi, bth = math.radians(thd), math.radians(phd), math.radians(bthd)
    assert opening(th) >= DR - 1e-6, ('drive plate hole cuts into the rod', t)          # hole never narrower than the rod
    assert opening(abs(bth)) >= DR - 1e-6, ('back plate hole cuts into the rod', t)
    q = nub(phi); d = sdist(xc, th, q); assert abs(d - G['RN']) < 0.02, ('nub off the plate', t, d)
    u = (q[1] * math.cos(th) - (q[0] - xc) * math.sin(th)); assert G['PD'] + 2 < u < -DH / 2 - G['RN'], ('nub outside the plate tab', t, u)
    # spring: from the plate front face to the wall; length at the axis and at the coil top/bottom must stay above solid length
    for y in (-G['SPR_R'], 0.0, G['SPR_R']):
        L = G['WALL'] - face_x(xc, th, y, 1); assert L > (5 + 2) * 2 * G['SPR_W'] + 0.5, ('spring solid', t, L)
    # drive plate never hits the wall or the head rear wall
    for y in (G['PU'], G['PD']):
        for side in (-1, 1):
            x = face_x(xc, th, y, side) - y * 0  # corner x (approx: face line at that height)
            assert G['HEAD_R'] + 3 < x < G['WALL'] - 0.5, ('drive plate hits a wall', t, x)
        assert y * math.cos(th) < G['HEAD_T'] - 1.5 and y * math.cos(th) > G['HEAD_B'] - 30
    assert abs(G['PU'] * math.cos(th)) < G['HEAD_T'] - 1.5, 'plate top hits the head top'
    Lb = -50.0 - face_x(G['XB'], bth, G['YSPR'], 1); assert Lb > (5 + 2) * 2 * G['BSPR_W'] + 0.5, ('back spring solid', t, Lb)
    # back plate top clears the head rear wall outer face (x = HEAD_R - 3)
    xtop = face_x(G['XB'], bth, G['BU'], 1); assert xtop < G['HEAD_R'] - 3 - 1.0, ('back plate in the wall', t, xtop)
    # trigger: every outline point stays in front of the handle web (rear edge) and inside the head/handle in z (by construction)
    P = G['P']; tip = rot(G['TRIG_L'], phi, P)
    for (px, py) in [tip, rot((G['TRIG_L'][0] * 0.5, G['TRIG_L'][1] * 0.5), phi, P)]:
        rear = px - G['TRIG_W'] / 2
        a, b = G['HR']; s = cross(a, b, (rear, py)); assert s / math.hypot(b[0] - a[0], b[1] - a[1]) > 1.5, ('trigger hits the handle web', t, px, py)
    # nothing moves without a cause: rod moves only while the plate is tipped to the bite
for a, c in zip(rows, rows[1:]):
    if c[1] > a[1] + 1e-9 and c[7] == a[7]: assert abs(c[3] - G['THB']) < 1e-6, ('rod moved forward while the drive plate is not biting', c[0])
    if c[1] < a[1] - 1e-9 and c[7] == a[7]: assert opening(math.radians(abs(c[5]))) > DR + 1.0 and abs(c[3]) < 1e-6, ('rod went back while a plate bites', c[0])   # only with the back plate stood up and the drive plate upright
G.update(LOOP=LOOP, T=T, FPS_K=FPS_K, CYC=CYC, BACK=BACK)
json.dump(G, open('geom.json', 'w'), indent=1); json.dump([[round(v, 5) for v in r] for r in rows], open('kin.json', 'w'))
mx = max(r[4] for r in rows)
print('kin PASS: bind angle %.2f deg (hole %.0f, rod %.0f, plate %.1f), stroke %.0f, max trigger %.1f deg, tongue %.1f' % (G['THB'], DH, DR, TP, G['STROKE'], mx, G['LT']))

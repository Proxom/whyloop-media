# p128 steering lock: geometry + kinematics + HARD GATE 5.2 checks. Units mm (cut view drawn bigger and simplified: one notch).
# Cut view, xy plane, camera on +z, looking along the steering shaft. Collar centre (0,0), rotates by theta (deg, CCW +); its notch centre is at 90 deg + theta.
# Bolt (x in [-BW/2, BW/2]) slides along y above the collar; a spring pushes it DOWN; its side tab rests on the key cam finger (plug at PC, finger angle phi).
# Rows (1/120 s): [t, theta, yb, phi, shot, keyOut]   shot 0 = exterior wheel, 1 = cut view
import json, math
from shapely.geometry import Polygon, Point, box
from shapely.affinity import rotate, translate
from shapely.ops import unary_union
FPS = 120; DT = 1 / FPS
R, RS = 30.0, 11.0                    # collar outer radius, shaft radius
NW, ND = 10.0, 7.5                    # notch width, depth (notch bottom at y = 22.5, below the bolt stop 23.5: 1 mm gap, so the collar has play)
BW, BH = 9.0, 44.0                    # bolt width (0.5 mm clearance each side), height
TAB = (BW / 2, 16.0, 18.0, 24.0)      # tab: x from BW/2 to 16, y from yb + 18 to yb + 24
PC = (24.0, 40.5); FL, FR = 12.5, 3.0 # cam plug centre, finger length (centre to tip-circle centre), tip radius
PR = 7.5                              # plug radius
PHI_ON, PHI_OFF = 135.0, 245.0
LEDGE = (4.6, 7.6, 33.5, 41.5)        # fixed ledge under the tab: bolt stop (tab bottom rests on it at yb = 23.5)
YB_STOP = LEDGE[3] - TAB[2]           # 23.5
def collar(th):
    c = Point(0, 0).buffer(R, 128); n = box(-NW / 2, R - ND, NW / 2, R + 2)
    return rotate(c.difference(n), th, origin=(0, 0))
def bolt(yb): return box(-BW / 2, yb, BW / 2, yb + BH)
def tab(yb): return box(TAB[0] - 0.01, yb + TAB[2], TAB[1], yb + TAB[3])
def finger(phi):
    a = math.radians(phi); tip = Point(PC[0] + FL * math.cos(a), PC[1] + FL * math.sin(a)).buffer(FR, 48)
    stem = Polygon([(PC[0] + 2.6 * math.cos(a + s * math.pi / 2), PC[1] + 2.6 * math.sin(a + s * math.pi / 2)) for s in (1, -1)] +
                   [(PC[0] + FL * math.cos(a) + 2.6 * math.cos(a + s * math.pi / 2), PC[1] + FL * math.sin(a) + 2.6 * math.sin(a + s * math.pi / 2)) for s in (-1, 1)])
    return unary_union([tip, stem, Point(*PC).buffer(PR - 0.01, 48)])
ledge = box(LEDGE[0], LEDGE[2], LEDGE[1], LEDGE[3])
def free(yb, th, phi):
    return bolt(yb).intersection(collar(th)).area < 1e-4 and tab(yb).intersection(finger(phi)).area < 1e-4 and tab(yb).intersection(ledge).area < 1e-4
def yb_min(th, phi):                  # lowest bolt position the spring can push it to
    lo, hi = YB_STOP, 60.0
    if free(lo, th, phi): return lo
    for _ in range(36):
        mid = (lo + hi) / 2
        if free(mid, th, phi): hi = mid
        else: lo = mid
    return hi
ease = lambda u: u * u * (3 - 2 * u)
def approach(t, t0, tc, a, c, over=6.0, p=1.6):   # hand pushes the wheel: speeds up, passes c exactly at tc, keeps pushing to c + over
    uc = ((c - a) / (c + over - a)) ** (1 / p); t1 = t0 + (tc - t0) / uc; u = min(1, max(0, (t - t0) / (t1 - t0))); return a + (c + over - a) * u ** p
def lerp(t, t0, t1, a, b): u = ease(min(1, max(0, (t - t0) / (t1 - t0)))); return a + (b - a) * u
# ---------- timeline from the voiceover ----------
VO = json.load(open('vo/vo.json')); D = [v['dur'] for v in VO]; GAP = 0.3
T = {}; VO_AT = [0.15]
H = {}; H['kA'] = 0.08; H['kB'] = 0.38; H['oA'] = 0.42; H['oB'] = 0.72      # key turned off, pulled out
H['wA'] = 0.75; H['clunk'] = VO_AT[0] + D[0] + 0.05                          # wheel turned; the notch arrives on "Clunk!"
VO_AT.append(H['clunk']); H['w1'] = H['clunk'] + 0.45; H['w2'] = H['w1'] + 1.3
t = max(H['clunk'] + D[1] + 0.3, H['w2'] + 0.15)
T['cutIn'] = t; T['s1'] = t; VO_AT.append(t + 0.25); t += 0.25 + D[2] + GAP
T['s2'] = t; VO_AT.append(t + 0.1); t += 0.1 + D[3] + GAP
T['s3'] = t; VO_AT.append(t + 0.1); T['offA'] = t + 0.5; T['offB'] = t + 1.4; t += 0.1 + D[4] + GAP
T['s4'] = t; VO_AT.append(t + 0.1); T['turnA'] = t + 0.4; T['clunk'] = t + 0.1 + D[5] + 0.05; VO_AT.append(T['clunk'])
T['wig1'] = T['clunk'] + 1.1; T['wig2'] = T['wig1'] + 1.6; t = max(T['clunk'] + D[6] + GAP, T['wig2'] + 0.2)
T['s5'] = t; VO_AT.append(t + 0.1); T['onA'] = t + 0.9; T['onB'] = t + 1.7; T['spinA'] = t + 2.2; t += 0.1 + D[7] + GAP
T['ans'] = t; VO_AT.append(t + 0.1); T['offA2'] = t + 1.0; T['offB2'] = t + 1.6; T['clunk2'] = t + 0.1 + D[8] - 0.55; t = t + 0.1 + D[8] + 0.7
T['back'] = t; T['kin'] = t + 0.2; T['ret'] = t + 0.5; LOOP = round(t + 2.4, 2); T['retB'] = LOOP - 0.35
RATE = (300.0 + 150.0) / (T['s3'] - T['cutIn'])   # cut view: the collar turns from -150 to 300 deg while driving
# ---------- drivers: key angle, key out, wheel target ----------
TH0 = 28.0                           # start: notch 28 deg clockwise... (notch centre at 62 deg) -> wheel turned CCW +28 to lock
def drive(t):                         # -> phi, keyOut, theta target, shot
    if t < T['cutIn']:
        phi = lerp(t, H['kA'], H['kB'], PHI_ON, PHI_OFF); out = 1 if t > H['oA'] else 0
        th = approach(t, H['wA'], H['clunk'], TH0, 0.0, over=-6.0)
        if H['w1'] < t < H['w2']: th = -12 * math.sin(2 * math.pi * (t - H['w1']) / 0.65)
        return phi, out, th, 0
    if t < T['back']:
        if t < T['s3']: return PHI_ON, 0, -150 + RATE * (t - T['cutIn']), 1                                  # driving: wheel turns freely
        thS3 = -150 + RATE * (T['s3'] - T['cutIn'])
        if t < T['s4']: return lerp(t, T['offA'], T['offB'], PHI_ON, PHI_OFF), 1 if t > T['offB'] + 0.2 else 0, thS3, 1
        th_lock = 360.0
        if t < T['s5']:
            th = approach(t, T['turnA'], T['clunk'], thS3, th_lock)
            if T['wig1'] < t < T['wig2']: th = th_lock + 12 * math.sin(2 * math.pi * (t - T['wig1']) / 0.8)
            return PHI_OFF, 1, th, 1
        if t < T['ans']: phi = lerp(t, T['onA'], T['onB'], PHI_OFF, PHI_ON)
        else: phi = lerp(t, T['offA2'], T['offB2'], PHI_ON, PHI_OFF)                                       # payoff replay: key off again
        th = 360.0 if t < T['spinA'] else approach(t, T['spinA'], T['clunk2'], 360.0, 720.0)
        return phi, 1 if t > T['offB2'] + 0.1 else 0, th, 1
    return PHI_ON, 0, 'ret', 0
rows = []; th = TH0; yb = yb_min(TH0, PHI_ON); prev_shot = 0; spin0 = None; ret0 = None
n = int(LOOP * FPS) + 2
for i in range(n):
    t = i * DT; phi, out, tgt, shot = drive(t)
    if shot != prev_shot and shot == 1: th = -150.0; yb = yb_min(th, phi)          # cut: the driving state
    if shot != prev_shot and shot == 0: ret0 = th
    prev_shot = shot
    if tgt is None: tgt = th
    elif tgt == 'spin':
        if spin0 is None: spin0 = (t, th)
        tgt = spin0[1] - 30 * (t - spin0[0])
    elif tgt == 'ret':
        # back outside: wheel returns to the start angle (key in, bolt up: free)
        tgt = lerp(t, T['ret'], T['retB'], ret0, TH0 + 360 * round((ret0 - TH0) / 360))
    # theta: move toward the target unless the bolt blocks it
    if bolt(yb).intersection(collar(tgt)).area < 1e-4: th = tgt
    else:
        lo, hi = th, tgt
        for _ in range(30):
            mid = (lo + hi) / 2
            if bolt(yb).intersection(collar(mid)).area < 1e-4: lo = mid
            else: hi = mid
        th = lo
    yf = yb_min(th, phi); yb = yf if yf > yb else max(yf, yb - 260 * DT)
    rows.append([round(t, 4), round(th, 3), round(yb, 3), round(phi, 2), shot, out])
# exterior return: shift so the loop closes exactly at the start angle
# ---------- HARD GATE 5.2 checks ----------
bad = 0
for r in rows:
    t, th, yb_, phi = r[0], r[1], r[2], r[3]
    if bolt(yb_).intersection(collar(th)).area > 1e-3 or tab(yb_).intersection(finger(phi)).area > 1e-3 or tab(yb_).intersection(ledge).area > 1e-3: bad += 1
    if finger(phi).intersection(ledge).area > 1e-3 or finger(phi).intersection(bolt(yb_)).area > 1e-3: bad += 1; print('finger hit', r)
    if collar(th).intersection(Point(*PC).buffer(PR)).area > 1e-3: bad += 1; print('plug hit', r)
drops = [b[0] for a, b in zip(rows, rows[1:]) if a[2] > 26.5 >= b[2]]
print('drop events', drops)
VO_AT[1] = round(drops[0] - 0.03, 3); VO_AT[6] = round(drops[1] - 0.03, 3); H['drop'] = drops[0]; T['drop'] = drops[1]; T['drop2'] = drops[2]
def at(t): return rows[min(len(rows) - 1, int(round(t * FPS)))]
print('LOOP', LOOP, 'T', {k: round(v, 2) for k, v in T.items()})
print('hook clunk', round(H['clunk'], 2), 'theta before/after', at(H['clunk'] - 0.2)[1], at(H['clunk'] + 0.2)[1], 'yb', at(H['clunk'] - 0.2)[2], at(H['clunk'] + 0.3)[2])
print('wiggle hook range', min(r[1] for r in rows if H['w1'] < r[0] < H['w2']), max(r[1] for r in rows if H['w1'] < r[0] < H['w2']))
print('cut: on yb', at(T['s2'])[2], 'off rim yb', at(T['s4'] + 0.2)[2], 'locked yb', at(T['clunk'] + 0.4)[2], 'wiggle range', min(r[1] for r in rows if T['wig1'] < r[0] < T['wig2']), max(r[1] for r in rows if T['wig1'] < r[0] < T['wig2']))
print('cut clunk: drop time', [r[0] for r in rows if r[4] == 1 and r[2] < 27][:1], 'target', round(T['clunk'], 2))
print('drop2', T['drop2'], 'clunk2', round(T['clunk2'], 2), 'rim before drop2', at(T['offB2'] + 0.3)[2], 'lifted yb', at(T['spinA'])[2], 'end theta', rows[-1][1], 'start theta', rows[0][1], 'first/last yb', rows[0][2], rows[-1][2])
print('collisions', bad); assert bad == 0
print('KIN PASS')
json.dump(rows, open('kin.json', 'w'))
json.dump({'LOOP': LOOP, 'T': T, 'HOOK': H, 'VO_AT': VO_AT, 'FPS_K': FPS, 'R': R, 'RS': RS, 'NW': NW, 'ND': ND, 'BW': BW, 'BH': BH, 'TAB': TAB, 'PC': PC, 'FL': FL, 'FR': FR, 'PR': PR,
           'LEDGE': LEDGE, 'PHI_ON': PHI_ON, 'PHI_OFF': PHI_OFF, 'TH0': TH0}, open('geom.json', 'w'), indent=1)

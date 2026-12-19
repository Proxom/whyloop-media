# p119 pipe wrench kinematics + HARD GATE 5.2 checks (shapely, 1/120 s). Units mm, wrench plane = xy, pipe axis = z at (0,0).
# Model (Stillson, US 95,744): the handle carries the fixed heel jaw; a frame pivoted on the rear of the heel jaw (pin P) carries the
# hook jaw on its threaded shank + nut. Pulling the handle turns it on P against the hook jaw -> the jaws close on the pipe; a stop
# on the frame's lower part limits the swing (no crushing). Releasing / pushing back lets the frame swing open, the teeth slide.
# Bodies: HANDLE (heel jaw + column + bar), HOOK (hook jaw + shank + nut + frame plates). alpha = hook body rotation about P
# relative to the handle (+ = CCW = closing). beta = handle rotation about the heel contact (+ = CCW, the pull). psi = whole
# wrench rotation about the pipe axis; phiP = pipe rotation (= psi while gripping, held while the teeth slide back).
import json, math, numpy as np
from shapely.geometry import Polygon, Point, LineString
from shapely import affinity
FPS_K = 120
VO = [d['dur'] for d in json.load(open('vo/vo.json'))]
T = dict(vo0=0.5, cutIn=3.4, s1=3.4, vo1=3.55, w0=4.1, w1=6.9, s2=7.4, vo2=7.55, pA=8.0, pB=9.35, s3=13.45, vo3=13.6, fA=13.75, fB=15.35, tA=15.95, tB=18.35, s4=19.0, vo4=19.15, rA=19.65, rB=20.35, bA=20.55, bB=22.75, ans=23.5, vo5=23.65, aA=24.0, aB=24.5, oA=25.5, oB=25.95)
LOOP = 26.65
HOOK = dict(pA=0.12, pB=0.55, tA=0.6, tB=1.25, rA=1.45, rB=1.85, bA=1.95, bB=2.9)
starts = [T['vo0'], T['vo1'], T['vo2'], T['vo3'], T['vo4'], T['vo5']]; nxt = [T['cutIn'], T['s2'], T['s3'], T['s4'], T['ans'], LOOP - 1.25]
nxt[4] = T['ans']
for i in range(6): assert starts[i] + VO[i] < nxt[i], ('VO overlap', i, round(starts[i] + VO[i], 2), nxt[i])
R = 16.7                     # 1 inch pipe (33.4 mm OD)
GAP = 7.0                    # open gap at the hook teeth (real ~3 mm, drawn bigger)
P = np.array([26.0, -24.0])  # frame pin on the rear of the heel jaw
TURN = 32.0                  # degrees the pipe turns per pull in the story (hook: 25)
def teeth(x0, x1, y, h, down, n):      # saw-tooth jaw face, tips on y; body side = +h (down=True: teeth point down, body above)
    pts = []; w = (x1 - x0) / n; s = 1 if down else -1
    for i in range(n + 1):
        pts.append((x0 + i * w, y + s * h)); 
        if i < n: pts.append((x0 + (i + 0.5) * w, y))
    return pts
# ---- HANDLE body (frame = world at beta=0, psi=0) ----
HEEL = [(-14, -30)] + teeth(-14, 24, -R, 1.3, False, 8)[::-1][::-1] + [(30, -18.5), (31, -30)]
HEEL = [(-17, -31), (-17, -R - 1.3)] + teeth(-16.625, 21.375, -R, 1.3, False, 8) + [(31, -19), (31.5, -31)]
COLUMN = [(13, -31), (27, -31), (27, -96), (34, -112), (16, -112), (11, -96)]
BAR = [(16, -112), (34, -112), (33, -330), (17, -330)]
HANDLE = Polygon(HEEL).union(Polygon(COLUMN)).union(Polygon(BAR))
# ---- HOOK body at alpha = 0 (open); the tooth face is pre-tilted so it is ~level when closed ----
SX0, SX1 = 34.5, 42.5        # threaded shank, x range
def hook_parts(tilt):
    yb = R + GAP
    face = teeth(-19, 44, 0, 1.3, True, 9)                    # tips on y=0, body above
    jaw = [(-21, 1.3)] + face + [(46, 1.3), (46, 13), (30, 16), (-12, 14), (-21, 8)]
    jaw = [affinity.rotate(Point(x, y), tilt, origin=(SX0, 0)).coords[0] for x, y in jaw]
    jaw = [(x, y + yb) for x, y in jaw]
    JAW = Polygon(jaw)
    SHANK = Polygon([(SX0, yb + 6), (SX1, yb + 6), (SX1, -84), (SX0, -84)])
    NUT = Polygon([(SX0 - 5.5, -50), (SX1 + 5.5, -50), (SX1 + 5.5, -66), (SX0 - 5.5, -66)])   # knurled nut (axis = shank), seen from above
    return JAW, SHANK, NUT, jaw
def frame_plate(stopx):
    outer = Polygon([(20, -20), (49, -20), (52, -26), (52, -86), (47, -91), (stopx - 1, -91), (stopx - 3, -88), (stopx - 3, -74), (stopx, -71), (8, -71), (20, -44)])
    return outer
def xf(g, ang, org): return affinity.rotate(g, ang, origin=tuple(org))
pipe = Point(0, 0).buffer(R, 256)
# find the pre-tilt and alpha_c: closed (alpha_c) = face level and tangent to the pipe
def close_alpha(tilt, beta=0.0):
    JAW = hook_parts(tilt)[0]; lo, hi = 0.0, 25.0
    def placed(a): return xf(xf(JAW, a, P), beta, (0, -R))
    for _ in range(60):
        m = (lo + hi) / 2; (lo, hi) = (m, hi) if placed(m).distance(pipe) > 1e-7 else (lo, m)
    return lo
tilt = 0.0   # no pre-tilt: the closed hook face leans ~alpha_c (like a real hook jaw)
BETA = 2.0
A_C0 = close_alpha(tilt, 0.0); A_C = close_alpha(tilt, BETA)
JAW, SHANK, NUT, JAWPTS = hook_parts(tilt)
# stop bar on the frame's lower part (between the plates, left of the handle column): touches the column at alpha_c + 1.5 deg
def stop_poly(x): return Polygon([(x - 3, -92), (x, -92), (x, -70), (x - 3, -70)])
def stop_gap(x, a): return xf(stop_poly(x), a, P).distance(HANDLE)
lo, hi = -40.0, 13.5
for _ in range(60):
    m = (lo + hi) / 2; (lo, hi) = (m, hi) if stop_gap(m, A_C0 + 1.5) > 1e-6 else (lo, m)
STOPX = lo
STOP = stop_poly(STOPX); PLATE = frame_plate(STOPX)
# ---- timeline ----
def ease(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)
def seg(t, a, b, v0, v1): return v0 if t <= a else (v1 if t >= b else v0 + (v1 - v0) * ease((t - a) / (b - a)))
def state(t):   # -> alpha, beta, psi, phiP, shot, pull (0 none / 1 pull / -1 push back), force (0..1 arrow scale)
    if t < T['cutIn']:
        h = HOOK; turn = 25.0
        if t < h['tA']: f = ease((t - h['pA']) / (h['pB'] - h['pA'])); return A_C * f, BETA * f, 0, 0, 0, 1 if t > h['pA'] - 0.1 else 0, 0
        if t < h['rA']: p = seg(t, h['tA'], h['tB'], 0, turn); return A_C, BETA, p, p, 0, 1, 0
        if t < h['bA']: f = 1 - ease((t - h['rA']) / (h['rB'] - h['rA'])); return A_C * f, BETA * f, turn, turn, 0, -1, 0
        return 0, 0, seg(t, h['bA'], h['bB'], turn, 0), turn, 0, -1 if t < h['bB'] else 0, 0
    if t < T['s2']:
        u = (t - T['w0']) / (T['w1'] - T['w0']); a = 0.45 * A_C0 * math.sin(math.pi * 3 * u) ** 2 if 0 < u < 1 else 0.0
        return a, 0, 0, 0, 1, 0, 0
    if t < T['s3']: f = ease((t - T['pA']) / (T['pB'] - T['pA'])); return A_C * f, BETA * f, 0, 0, 2, 1 if t > T['pA'] - 0.3 else 0, 0
    if t < T['s4']:
        fo = 0.35 + 0.65 * ease((t - T['fA']) / (T['fB'] - T['fA'])); p = seg(t, T['tA'], T['tB'], 0, TURN); return A_C, BETA, p, p, 3, 1, fo
    if t < T['bA']: f = 1 - ease((t - T['rA']) / (T['rB'] - T['rA'])); return A_C * f, BETA * f, TURN, TURN, 4, -1 if t > T['rA'] - 0.3 else 0, 0
    if t < T['ans']: return 0, 0, seg(t, T['bA'], T['bB'], TURN, 0), TURN, 4, -1 if t < T['bB'] else 0, 0
    if t < T['oA']: f = ease((t - T['aA']) / (T['aB'] - T['aA'])); return A_C * f, BETA * f, 0, 0, 5, 1 if t > T['aA'] - 0.3 else 0, 0
    f = 1 - ease((t - T['oA']) / (T['oB'] - T['oA'])); return A_C * f, BETA * f, 0, 0, 5, -1 if t < T['oB'] + 0.2 else 0, 0
# pipe angle wraps: the story pipe ends at TURN; at the loop it must match 0 -> the pipe mark is drawn modulo 90 deg? No: hook ends at 25, story at 40.
# The pipe's paint mark is 4-fold symmetric (4 marks 90 deg apart) and 25+40+(25 more...) - see PIPE_SYM below.
rows = []
for i in range(int(LOOP * FPS_K) + 2):
    t = i / FPS_K; a, b, p, ph, sh, pl, fo = state(t); rows.append([round(t, 5), a, b, p, ph, sh, pl, fo])
# ---- placement + checks ----
def place_handle(b, p): return lambda g: xf(xf(g, b, (0, -R)), p, (0, 0))
def place_hook(a, b, p): return lambda g: xf(xf(xf(g, a, P), b, (0, -R)), p, (0, 0))
mins = dict(hook_pipe=9, heel_pipe=9, shank_handle=9, nut_handle=9, plate_pipe=9, stop_handle=9, hook_handle=9)
for r in rows[::2]:
    t, a, b, p, ph, sh, pl, fo = r
    H = place_handle(b, p); K_ = place_hook(a, b, p)
    pp = pipe  # pipe is round: its rotation does not change its outline
    def d(g1, g2): ov = g1.intersection(g2).area; return -ov if ov > 1e-3 else g1.distance(g2)
    mins['hook_pipe'] = min(mins['hook_pipe'], d(K_(JAW), pp)); mins['heel_pipe'] = min(mins['heel_pipe'], d(H(HANDLE), pp))
    mins['shank_handle'] = min(mins['shank_handle'], d(K_(SHANK), H(HANDLE))); mins['nut_handle'] = min(mins['nut_handle'], d(K_(NUT), H(HANDLE)))
    mins['plate_pipe'] = min(mins['plate_pipe'], d(K_(PLATE), pp)); mins['stop_handle'] = min(mins['stop_handle'], d(K_(STOP), H(HANDLE)))
    mins['hook_handle'] = min(mins['hook_handle'], d(K_(JAW), H(HANDLE)))
print('min distances (mm; negative = overlap mm2):', {k: round(v, 3) for k, v in mins.items()})
for k, v in mins.items(): assert v > -0.05, ('OVERLAP', k, v)
# contact only while gripping (alpha = A_C): hook teeth and heel teeth touch the pipe; open gap otherwise
for r in rows:
    t, a, b, p, ph, sh, pl, fo = r; K_ = place_hook(a, b, p)
    dd = K_(JAW).distance(pipe)
    if abs(a - A_C) < 1e-6: assert dd < 0.02, ('no contact while gripping', t, dd)
    if a < 0.5 * A_C0: assert dd > 1.0, ('touching while open', t, dd)
# causes: the jaws close only during a pull; the pipe turns only while gripped; the wrench swings back only with the jaws open (teeth slide)
for x, y in zip(rows, rows[1:]):
    if y[5] != x[5]: continue   # hard cut (flash): the pipe paint mark resets with the shot
    if y[1] > x[1] + 1e-9 and x[5] != 1: assert y[6] == 1, ('closed without a pull', y[0])
    if abs(y[4] - x[4]) > 1e-9: assert abs(y[1] - A_C) < 1e-6, ('pipe turned without grip', y[0])
    if y[3] < x[3] - 1e-9: assert y[1] < 0.2 * A_C, ('slid back while gripped', y[0])
assert all(abs(u - v) < 1e-6 for u, v in zip(rows[0][1:5], rows[-1][1:5])), 'loop not closed'
# loop: wrench pose returns to the start; the pipe mark is drawn with 4-fold symmetry? -> mark angle uses (phi mod 360); pipe ends 40 deg turned vs start 0:
# the story pipe angle resets at the cut to the answer card (hard cut, flash) and the hook pipe angle resets at the cutIn (flash). Rows store phiP per segment.
G = dict(R=R, GAP=GAP, P=P.tolist(), TILT=tilt, A_C=A_C, A_C0=A_C0, BETA=BETA, HEEL=HEEL, COLUMN=COLUMN, BAR=BAR, JAW=JAWPTS,
         SHANK=list(SHANK.exterior.coords), NUT=list(NUT.exterior.coords), SX=[SX0, SX1], PLATE=list(PLATE.exterior.coords), STOP=list(STOP.exterior.coords),
         STOPX=STOPX, LOOP=LOOP, T=T, HOOK=HOOK, FPS_K=FPS_K, TURN=TURN)
json.dump(G, open('geom.json', 'w'), indent=1)
json.dump([[round(v, 5) for v in r] for r in rows], open('kin.json', 'w'))
print('kin PASS: tilt %.2f deg, alpha_c %.2f (beta 0) / %.2f (beta %.1f), stop x %.2f, gap %.1f mm' % (tilt, A_C0, A_C, BETA, STOPX, GAP))

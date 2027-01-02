# p133 self-inking stamp: geometry + curved track + timeline + kinematics + HARD GATE 5.2 checks. Units mm.
# Side plane x-y (the stamp's narrow side), axle along z. Paper y = 0. Plate rotates about the axle by theta (CCW seen from +z):
# theta = 0 rubber faces up (pressed on the ink pad), theta = 180 rubber faces down (on the paper).
# The axle (carried by the handle's legs) slides straight down a vertical slot in the fixed frame's end walls.
# A peg on the plate's end arm (radius R_PEG from the axle) rides in a curved track cut in the same end wall.
# The track IS the path the peg must take, so the frame forces theta as a function of the handle stroke s (1 DOF).
# Rows (1/120 s): [t, s (handle stroke mm), theta (deg), shot, lift (whole stamp lifted, mm), ink (0/1 imprint on the paper), paper]
import json, math
import numpy as np
from shapely.geometry import Polygon, Point, LineString, box
from shapely.affinity import rotate, translate
from shapely.ops import unary_union
FPS = 120; DT = 1 / FPS
W = 7.0; D = 5.0                 # plate half width (x), axle -> rubber face distance
PAD_B = 30.0                     # ink pad bottom face
A0 = PAD_B - D; A1 = D; S = A0 - A1   # axle heights: rest / printing; stroke 20 mm
R_AX = 1.2; R_PEG = 1.2; R_ARM = 10.5; PHI0 = 0.0
FX = 16.0; FT = 2.0; FH = 38.0   # frame half width, wall thickness, height
PAD = box(-12.5, PAD_B, 12.5, 35.5)
ROOF = box(-FX, 35.5, FX, FH)
WALL_L = box(-FX, 0, -FX + FT, FH); WALL_R = box(FX - FT, 0, FX, FH)
# plate in its own frame (axle at origin): mount + rubber (x -7..7, y 0.6..5) + hub
RUB = box(-W + 0.6, D - 1.4, W - 0.6, D)
MOUNT = box(-W, 0.6, W, D - 1.4)
HUB = Point(0, 0).buffer(2.5, 32)
PLATE = unary_union([RUB, MOUNT, HUB])
# theta(s): monotone knots; the peg leaves the axle slot's band while still above it, the plate corners clear the pad and the paper
KN = [(0, 0), (1.5, 8), (3.0, 25), (4.3, 62), (5.6, 112), (7.5, 140), (10, 163), (12.2, 176), (14, 180), (20, 180)]
def pchip(xs, ys):
    xs = np.array(xs, float); ys = np.array(ys, float); h = np.diff(xs); dl = np.diff(ys) / h; m = np.zeros_like(ys)
    for i in range(1, len(xs) - 1):
        if dl[i - 1] * dl[i] > 0: w1 = 2 * h[i] + h[i - 1]; w2 = h[i] + 2 * h[i - 1]; m[i] = (w1 + w2) / (w1 / dl[i - 1] + w2 / dl[i])
    m[0] = dl[0] if dl[0] * dl[0] > 0 else 0; m[-1] = 0
    def f(x):
        x = min(max(x, xs[0]), xs[-1]); i = min(len(xs) - 2, np.searchsorted(xs, x, 'right') - 1); t = (x - xs[i]) / h[i]
        h00 = 2 * t ** 3 - 3 * t ** 2 + 1; h10 = t ** 3 - 2 * t ** 2 + t; h01 = -2 * t ** 3 + 3 * t ** 2; h11 = t ** 3 - t ** 2
        return h00 * ys[i] + h10 * h[i] * m[i] + h01 * ys[i + 1] + h11 * h[i] * m[i + 1]
    return f
TH = pchip([k[0] for k in KN], [k[1] for k in KN])
def axle(s): return A0 - s
def peg(s):
    a = math.radians(PHI0 + TH(s)); A = axle(s); return (R_ARM * math.cos(a), A + R_ARM * math.sin(a))
def plate_w(s): return translate(rotate(PLATE, TH(s), origin=(0, 0)), 0, axle(s))
# track (fixed, in the end wall) = the peg path; axle slot (fixed) = vertical
SS = np.linspace(0, S, 801)
TRACK = [peg(s) for s in SS]
TRACK_POLY = LineString(TRACK).buffer(R_PEG + 0.15, 24)
SLOT_POLY = LineString([(0, A1), (0, A0)]).buffer(R_AX + 0.15, 24)
gap_slots = TRACK_POLY.distance(SLOT_POLY)
print('track/axle-slot wall gap %.2f mm' % gap_slots)
assert gap_slots > 0.5, 'track cuts into the axle slot'
# wall limits for the track
minx, miny, maxx, maxy = TRACK_POLY.bounds
print('track bounds x %.1f..%.1f y %.1f..%.1f' % (minx, maxx, miny, maxy))
assert miny > 0.8 and maxy < FH - 1.5 and maxx < FX - 0.8 and minx > -FX + 0.8
# plate vs pad / paper / walls over the stroke
worst_pad = 0; worst_wall = 0; low = 99; min_pad_gap = 99
for s in SS:
    P = plate_w(s)
    if s > 1e-6: worst_pad = max(worst_pad, P.intersection(PAD).area); min_pad_gap = min(min_pad_gap, P.distance(PAD))
    worst_wall = max(worst_wall, P.intersection(WALL_L).area, P.intersection(WALL_R).area, P.intersection(ROOF).area)
    low = min(low, P.bounds[1])
print('plate/pad overlap %.2e, min gap after start %.3f mm, plate/wall %.2e, lowest plate y %.3f' % (worst_pad, min_pad_gap, worst_wall, low))
assert worst_pad < 1e-6 and worst_wall < 1e-6 and low > -1e-6
# the arm (end layer) stays inside the wall area and above the paper
arm_low = min(peg(s)[1] for s in SS) - R_PEG
print('peg lowest edge y %.2f' % arm_low); assert arm_low > 0.8
# contact: rubber face flat on the paper only at the end of the stroke
face_y_end = plate_w(S).bounds[1]; print('face at end y=%.4f, theta end %.2f' % (face_y_end, TH(S)))
assert abs(face_y_end) < 1e-6 and abs(TH(S) - 180) < 1e-9 and abs(TH(0)) < 1e-9
# 1-DOF check: the track is never parallel to the peg's circle around the axle where the plate must turn (else it could jam)
# transmission: angle between track tangent and the axle direction > 8 deg wherever dtheta/ds > 0.5 deg/mm
worst_tx = 90
for s0, s1 in zip(SS[:-1], SS[1:]):
    dth = (TH(s1) - TH(s0)) / (s1 - s0)
    if dth > 0.5 and 10 < TH(s0) < 170:   # the first/last 10 deg: plate pressed on the pad / squared by the straight end of the track
        p0, p1 = peg(s0), peg(s1); tx, ty = p1[0] - p0[0], p1[1] - p0[1]; ang = math.degrees(math.atan2(abs(tx), abs(ty)))
        worst_tx = min(worst_tx, ang)
print('smallest track angle from vertical while turning: %.1f deg' % worst_tx); assert worst_tx > 5, 'dead point: the track cannot turn the plate there'
# ---------------- timeline from the voiceover ----------------
vj = json.load(open('vo/vo.json')); DV = [d['dur'] for d in vj]
VO_AT = [0.05]; T = {}; H = {}
H['pressA'] = 0.0; H['thunk'] = VO_AT[0] + DV[0] + 0.03; VO_AT.append(H['thunk'])        # 'Thunk!' on the contact
H['relA'] = H['thunk'] + 0.2; H['relB'] = H['thunk'] + 0.8
H['liftA'] = H['thunk'] + 0.85; H['liftB'] = H['thunk'] + 1.45
T['cutIn'] = VO_AT[1] + DV[1] + 0.25
T['s1'] = T['cutIn']; VO_AT.append(T['s1'] + 0.35)
T['s2'] = VO_AT[2] + DV[2] + 0.25; VO_AT.append(T['s2'] + 0.2); VO_AT.append(VO_AT[3] + DV[3] + 0.25)
T['s3'] = VO_AT[4] + DV[4] + 0.25; VO_AT.append(T['s3'] + 0.1)
T['turnA'] = T['s3'] + 0.3; T['turnB'] = VO_AT[5] + DV[5] + 0.15
T['s4'] = T['turnB'] + 0.2; VO_AT.append(T['s4'] + 0.05)
T['thunk'] = VO_AT[6] + DV[6] + 0.1; VO_AT.append(T['thunk'])                             # 'Thunk!' on the contact
T['dropA'] = T['s4'] + 0.15
T['s5'] = VO_AT[7] + DV[7] + 0.25; VO_AT.append(T['s5'] + 0.1)
T['upA'] = T['s5'] + 0.35; T['upB'] = VO_AT[8] + DV[8] - 0.1
T['ans'] = VO_AT[8] + DV[8] + 0.35; VO_AT.append(T['ans'] + 0.3)
T['rA'] = T['ans'] + 0.45; T['rT'] = T['rA'] + 0.75; T['rB'] = T['rT'] + 0.2; T['rC'] = T['rT'] + 0.8
T['back'] = T['ans'] + max(DV[9] + 0.9, 3.3)
LOOP = round(T['back'] + 1.35, 2)
print('LOOP %.2f s' % LOOP, {k: round(v, 2) for k, v in T.items()})
def sm(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)
# slow-motion map: progress p in [0,1] -> stroke s, with equal weight on stroke and turning (the flip is not rushed)
cum = [0.0]
for s0, s1 in zip(SS[:-1], SS[1:]): cum.append(cum[-1] + math.hypot((s1 - s0) / S, (TH(s1) - TH(s0)) / 180))
cum = np.array(cum) / cum[-1]
def s_of_p(p): return float(np.interp(p, cum, SS))
P165 = float(np.interp(15.0, SS, cum))
def state(t):
    """(s, shot, lift, ink, paper)"""
    if t < T['cutIn']:                                        # hook: outside view
        ink = 1 if t >= H['thunk'] else 0
        if t < H['thunk']: s = S * sm((t - H['pressA']) / (H['thunk'] - H['pressA'])) ** 1.15
        elif t < H['relA']: s = S
        else: s = S * (1 - sm((t - H['relA']) / (H['relB'] - H['relA'])))
        lift = 46 * sm((t - H['liftA']) / (H['liftB'] - H['liftA']))
        return s, 0, lift, ink, 0
    if t < T['ans']:                                          # cut view
        if t < T['turnA']: return 0.0, 1, 0, 0, 1
        if t < T['s4'] + 0.15: return s_of_p(P165 * sm((t - T['turnA']) / (T['turnB'] - T['turnA']))), 1, 0, 0, 1
        if t < T['thunk']: return 15.0 + 5.0 * sm((t - T['dropA']) / (T['thunk'] - T['dropA'])) ** 1.3, 1, 0, 0, 1
        if t < T['upA']: return S, 1, 0, 1, 1
        return s_of_p(1 - sm((t - T['upA']) / (T['upB'] - T['upA']))), 1, 0, 1, 1
    if t < T['back']:                                         # payoff replay on fresh paper (outside view)
        ink = 1 if t >= T['rT'] else 0
        if t < T['rA']: s = 0
        elif t < T['rT']: s = S * sm((t - T['rA']) / (T['rT'] - T['rA'])) ** 1.15
        elif t < T['rB']: s = S
        else: s = S * (1 - sm((t - T['rB']) / (T['rC'] - T['rB'])))
        return s, 0, 0, ink, 2
    return 0.0, 0, 0, 0, 3                                    # fresh paper, stamp at rest = frame 0 (loop)
rows = []
n = int(round(LOOP * FPS)) + 1
for i in range(n):
    t = i * DT; s, shot, lift, ink, pap = state(t); rows.append([round(t, 5), round(s, 4), round(TH(s), 4), shot, round(lift, 3), ink, pap])
# contact events: ink appears only when the face is on the paper
for r in rows:
    if r[5] == 1 and r[6] in (0, 2) and (r[0] < H['thunk'] + 0.01 or (r[6] == 2 and r[0] < T['rT'] + 0.01)): assert abs(r[1] - S) < 1e-3
assert rows[0][1:] == [0.0, 0.0, 0, 0.0, 0, 0] and rows[-1][1] == 0 and rows[-1][4] == 0
G = dict(FPS_K=FPS, LOOP=LOOP, T=T, HOOK=H, VO_AT=[round(v, 3) for v in VO_AT], W=W, D=D, PAD_B=PAD_B, A0=A0, A1=A1, S=S, R_AX=R_AX, R_PEG=R_PEG, R_ARM=R_ARM, PHI0=PHI0,
         FX=FX, FT=FT, FH=FH, TRACK=[[round(x, 3), round(y, 3)] for x, y in TRACK[::8]],
         TRACK_OUT=[[round(x, 3), round(y, 3)] for x, y in list(TRACK_POLY.exterior.coords)[::2]],
         SLOT_OUT=[[round(x, 3), round(y, 3)] for x, y in list(SLOT_POLY.exterior.coords)[::2]])
json.dump(G, open('geom.json', 'w')); json.dump(rows, open('kin.json', 'w'))
print('KIN PASS rows', len(rows))

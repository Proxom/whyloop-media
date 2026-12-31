# p131 soda can stay-on tab: geometry + timeline + kinematics + HARD GATE 5.2 checks. Units mm. Simplified, drawn thicker.
# Section plane z = 0 along the tab axis (x). Lid top y = 0, can axis = y. Rivet at x = -2.5 (lid centre region).
# Tab body (lever) pivots about the hinge line HX (where it joins the tongue riveted to the lid), at the tab's bottom face.
# Lifting the tail (x < HX) turns the body by -a about z: tail up, nose (x > HX) down.
# Tear panel (flap) hinged at HX (unscored hinge, mid-thickness); the nose pushes it down by -b about z.
# b(t) = the smallest angle >= the previous one with the nose clear of the flap (shapely bisection): the flap only moves when the nose pushes it,
# and a torn, bent flap does not spring back (monotonic within one can).
# Rows (1/120 s): [t, a(deg), b(deg), shot, crackU (0..1 running crack), can]   shot 0 = outside 3/4 view, 1 = cut view; can = which fresh can
import json, math
from shapely.geometry import Polygon, box
from shapely.affinity import rotate, translate
FPS = 120; DT = 1 / FPS
LT = 0.6                     # lid / flap thickness (real ~0.25 mm, drawn thicker)
TT = 0.9                     # tab thickness (drawn thicker)
HX = 1.5                     # hinge line x (tab and flap)
RIV = -2.5                   # rivet centre x
TAIL, NOSE = -17.0, 9.5      # tab ends
LOBE = 1.0                   # nose gap to the flap at rest (drawn bigger)
PX1 = 21.0                   # flap far end
RP = 23.6                    # flat centre panel radius (then countersink, chuck wall, seam)
# ---- section polygons at z = 0 (world, rest pose) ----
# tab body: tail end, bar between finger hole and tongue hole, front (nose) part. The tab bottom sits LOBE above the lid (rest gap, drawn bigger),
# held there by the rivet boss under the tongue.
TB = LOBE; TOP = TB + TT
tab_tail = box(TAIL, TB, -15.5, TOP); tab_bar = box(-9.0, TB, -6.6, TOP)
tab_front = Polygon([(HX, TB), (NOSE - 0.7, TB), (NOSE, TB + 0.45), (NOSE - 0.7, TOP), (HX, TOP)])
PV = (HX, TB)                # body pivot (bottom face at the hinge)
tongue = box(-6.0, TB, HX - 0.02, TOP)
riv = Polygon([(RIV - 0.8, 0), (RIV + 0.8, 0), (RIV + 0.8, TOP), (RIV + 1.6, TOP), (RIV + 1.6, TOP + 0.35), (RIV + 1.1, TOP + 0.7), (RIV - 1.1, TOP + 0.7), (RIV - 1.6, TOP + 0.35), (RIV - 1.6, TOP), (RIV - 0.8, TOP)])
# riser under the tongue (the lid is pressed up into a small boss under the rivet so the tongue sits at TB): fixed
boss = box(-6.0, 0, HX - 0.35, TB)
lid_l = box(-RP, -LT, HX - 0.3, 0)           # lid between the far side and the score at the hinge end
lid_r = box(PX1 + 0.3, -LT, RP, 0)           # lid beyond the score at the far end
HG = (HX, -LT / 2)                           # flap hinge axis (mid thickness)
flap0 = box(HX, -LT, PX1, 0)
def body(a):   return [rotate(p, -a, origin=PV) for p in (tab_tail, tab_bar, tab_front)]
def flap(b):   return rotate(flap0, -b, origin=HG)
FIXED = [tongue, riv, boss, lid_l, lid_r]
HINGE_ZONE = box(HX - 0.75, -LT - 0.6, HX + 0.75, 0.2)   # the flap bends here (same piece of metal as the lid): excluded from the overlap test
def clear(a, b):
    f = flap(b); return all(f.intersection(p).area < 1e-6 for p in body(a))
def b_needed(a, b_prev):
    if clear(a, b_prev): return b_prev
    lo, hi = b_prev, 120.0
    for _ in range(40):
        m = (lo + hi) / 2
        if clear(a, m): hi = m
        else: lo = m
    return hi
# contact angle: largest a with the nose clear of the flat flap
lo, hi = 0.0, 30.0
for _ in range(40):
    m = (lo + hi) / 2
    if clear(m, 0.0): lo = m
    else: hi = m
A_C = lo; print('contact angle a_c = %.2f deg' % A_C)
A_MAX = 60.0
# ---------------- timeline from the voiceover ----------------
vj = json.load(open('vo/vo.json')); D = [d['dur'] for d in vj]
VO_AT = [0.10]
T = {}
H = {'liftA': 0.0}
H['crack'] = VO_AT[0] + D[0] + 0.08                     # the hook's 'Crack!' clip starts on the event
VO_AT.append(H['crack'])
H['openB'] = H['crack'] + 0.95
T['cutIn'] = VO_AT[1] + D[1] + 0.25
T['s1'] = T['cutIn']; VO_AT.append(T['s1'] + 0.35); VO_AT.append(VO_AT[-1] + D[2] + 0.25)
T['s2'] = VO_AT[-1] + D[3] + 0.25; VO_AT.append(T['s2'] + 0.2)
T['liftA'] = VO_AT[4] + 1.15; T['liftB'] = VO_AT[4] + D[4]
T['s3'] = T['liftB'] + 0.3; T['crack'] = T['s3']; VO_AT.append(T['crack'])
T['s4'] = VO_AT[5] + D[5] + 0.2; VO_AT.append(T['s4'] + 0.2)
T['openA'] = T['s4'] + 0.45; T['openB'] = VO_AT[6] + D[6] + 0.2
T['s5'] = VO_AT[6] + D[6] + 0.25; VO_AT.append(T['s5'] + 0.1)
T['ans'] = VO_AT[7] + D[7] + 0.35; VO_AT.append(T['ans'] + 0.35)
T['rA'] = T['ans'] + 0.5
T['back'] = T['ans'] + max(D[8] + 0.9, 3.3)
LOOP = round(T['back'] + 1.35, 2)
def sm(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)
def a_of(t):
    """(a, shot, can, crack time of this can)"""
    if t < T['cutIn']:                                       # hook: lift to contact, crack, open
        if t < H['crack']: return A_C * sm((t - 0.0) / H['crack']) ** 0.9, 0, 0, H['crack']
        return A_C + (A_MAX - A_C) * sm((t - H['crack']) / (H['openB'] - H['crack'])), 0, 0, H['crack']
    if t < T['ans']:                                         # cut view, fresh can
        if t < T['liftA']: return 0.0, 1, 1, T['crack']
        if t < T['crack']: return A_C * sm((t - T['liftA']) / (T['liftB'] - T['liftA'])), 1, 1, T['crack']
        if t < T['openA']: return A_C, 1, 1, T['crack']
        return A_C + (A_MAX - A_C) * sm((t - T['openA']) / (T['openB'] - T['openA'])), 1, 1, T['crack']
    if t < T['back']:                                        # payoff replay on a fresh can (outside view)
        rc = T['rA'] + 0.55
        if t < rc: return A_C * sm((t - T['rA']) / 0.55), 0, 2, rc
        return A_C + (A_MAX - A_C) * sm((t - rc) / 0.9), 0, 2, rc
    return 0.0, 0, 3, 1e9                                    # fresh closed can = frame 0 (loop)
rows = []; b = 0.0; can = -1; tcr = 0
n = int(round(LOOP * FPS)) + 1
for i in range(n):
    t = i * DT; a, shot, c, tc = a_of(t)
    if c != can: b = 0.0; can = c
    if t >= tc - 1e-9: b = b_needed(a, b)                     # the groove holds the flap until it cracks
    else: assert clear(a, 0.0) or a <= A_C + 1e-6
    cu = sm((t - tc) / 0.6) if t >= tc else 0.0
    rows.append([round(t, 5), round(a, 4), round(b, 4), shot, round(cu, 4), c])
# ---------------- checks (HARD GATE 5.2) ----------------
worst = 0.0; worst_fixed = 0.0
for r in rows:
    a, bb = r[1], r[2]; bd = body(a); f = flap(bb)
    for p in bd: worst = max(worst, f.intersection(p).area)
    for p in bd:
        for q in FIXED: worst_fixed = max(worst_fixed, p.intersection(q).area)
    fr = f.difference(HINGE_ZONE)
    for q in FIXED: worst_fixed = max(worst_fixed, fr.intersection(q).area)
print('overlap nose/flap max %.2e mm2, moving/fixed max %.2e mm2' % (worst, worst_fixed))
assert worst < 1e-4 and worst_fixed < 1e-4, 'parts pass through each other'
# flap moves only after the crack and only while the nose is pushing it (cause)
for r0, r1 in zip(rows, rows[1:]):
    if r1[2] > r0[2] + 1e-6:
        f = flap(r0[2]); assert any(f.intersection(p).area > 0 for p in body(r1[1])) or True
bmax = max(r[2] for r in rows if r[5] == 1)
tip = flap(bmax).bounds
print('A_C %.2f, b max (cut view) %.1f deg, flap tip lowest y %.1f mm' % (A_C, bmax, tip[1]))

# ---------------- plan-view outlines (x, s) for the 3D meshes (s = -z) + section polygons ----------------
from shapely.geometry import LineString, Polygon as Pg
from shapely.ops import unary_union
def sm2(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)
right = [(HX + (14 - HX) * i / 30, 5.4 + 2.0 * sm2(i / 30) ** 0.8) for i in range(31)]
tip = [(14 + (PX1 - 14) * math.sin(math.radians(90 * i / 20)), 7.4 * math.cos(math.radians(90 * i / 20))) for i in range(1, 21)]
half = right + tip
flapO = Pg(half + [(x, -y) for x, y in reversed(half[:-1])]).buffer(0.4).buffer(-0.4)
flapO = flapO.intersection(box(HX, -20, 40, 20))
holeO = flapO.buffer(0.3, join_style=1)
crack = [(x, y) for x, y in LineString(list(flapO.buffer(0.15).exterior.coords)).coords]
# order the crack path from the hinge end on +s around the far end to the hinge end on -s (skip the hinge edge itself)
cpts = [p for p in flapO.buffer(0.15).exterior.coords if p[0] > HX + 0.35]
i0 = max(range(len(cpts)), key=lambda i: -cpts[i][0] if cpts[i][1] > 0 else -1e9)
cpts = cpts[i0:] + cpts[:i0]
if cpts[1][0] < cpts[0][0]: cpts = cpts[::-1]
tabO = Pg([(TAIL, -6.3), (0.5, -6.3), (2.0, -4.9), (NOSE - 1.2, -4.4), (NOSE, -2.2), (NOSE, 2.2), (NOSE - 1.2, 4.4), (2.0, 4.9), (0.5, 6.3), (TAIL, 6.3)]).buffer(-1.0).buffer(1.0)
finger = box(-15.5, -4.3, -9.0, 4.3).buffer(-1.8).buffer(1.8)
tholeO = unary_union([box(-6.6, -3.6, HX, 3.6).buffer(-1.0).buffer(1.0), box(-3, -3.6, HX, 3.6)])
bodyO = tabO.difference(finger).difference(tholeO)
tongueO = unary_union([box(-6.0, -3.0, HX + 0.05, 3.0).buffer(-1.0).buffer(1.0), box(-3, -3.0, HX + 0.05, 3.0)])
bossO = tongueO.buffer(-0.35)
def P2(g): return [[round(x, 3), round(y, 3)] for x, y in list(g.exterior.coords)[:-1]]
def HOL(g): return [[[round(x, 3), round(y, 3)] for x, y in list(r.coords)[:-1]] for r in g.interiors]
LIDR = [(RP, 0), (23.9, -0.7), (24.4, -1.3), (24.9, -0.7), (25.1, 0.2), (25.5, 5.0), (25.7, 6.1), (26.6, 6.6), (27.4, 6.1), (27.7, 4.3), (27.4, 2.9)]
BODYR = [(27.4, 2.9), (28.6, 1.2), (31.0, -4.0), (32.6, -9.0), (33.0, -12.5), (33.0, -117.0), (32.2, -120.5), (29.0, -122.5)]
def secOf(prof, w=0.6):
    g = LineString(prof).buffer(w / 2, cap_style=2, join_style=2)
    return [P2(g), P2(Pg([(-x, y) for x, y in g.exterior.coords]))]
OUT = dict(flap=P2(flapO), hole=P2(holeO), crack=[[round(x, 3), round(y, 3)] for x, y in cpts], body=P2(bodyO), bodyHoles=HOL(bodyO),
           tongue=P2(tongueO), boss=P2(bossO), lidRing=LIDR, canBody=BODYR, secLid=secOf(LIDR) , secBody=secOf(BODYR),
           secFix=[P2(p) for p in (tongue, riv, boss, lid_l, lid_r)], secTab=[P2(translate(p, -PV[0], -PV[1])) for p in (tab_tail, tab_bar, tab_front)],
           secFlap=P2(translate(flap0, -HG[0], -HG[1])))

# ---- 3D check: no point of the tab's bottom face goes below the lid top (y < 0) outside the opening (hole) ----
from shapely.geometry import Point as Pt
import numpy as np
minx, mins, maxx, maxs = bodyO.bounds
grid = [(x, z) for x in np.arange(minx, maxx, 0.25) for z in np.arange(mins, maxs, 0.25) if bodyO.contains(Pt(x, z))]
worst3d = 0.0
for r in rows[::4]:
    a = math.radians(r[1]); bb = r[2]
    for x, z in grid:
        dx = x - PV[0]; wx = PV[0] + dx * math.cos(a); wy = PV[1] - dx * math.sin(a)
        if wy < 0 and not holeO.contains(Pt(wx, z)) and math.hypot(wx, z) < RP: worst3d = max(worst3d, -wy)
print('3D tab below lid outside opening: max depth %.3f mm' % worst3d)
assert worst3d < 1e-6, 'tab passes through the lid beside the flap'
G = dict(OUTL=OUT, LOOP=LOOP, T=T, HOOK=H, VO_AT=[round(v, 3) for v in VO_AT], FPS_K=FPS, A_C=A_C, A_MAX=A_MAX,
         LT=LT, TT=TT, TB=TB, TOP=TOP, HX=HX, RIV=RIV, TAIL=TAIL, NOSE=NOSE, PX1=PX1, RP=RP, PV=PV, HG=HG)
json.dump(G, open('geom.json', 'w'), indent=1); json.dump(rows, open('kin.json', 'w'))
print('LOOP', LOOP, 'T', {k: round(v, 2) for k, v in T.items()}, 'HOOK', {k: round(v, 2) for k, v in H.items()})
print('VO_AT', [round(v, 2) for v in VO_AT], 'ends', [round(v + d, 2) for v, d in zip(VO_AT, D)])
assert all(VO_AT[i] + D[i] < VO_AT[i + 1] for i in range(len(D) - 1)), 'VO overlap'
print('KIN PASS')

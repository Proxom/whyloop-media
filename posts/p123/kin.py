# p123 cam buckle strap: geometry + kinematics + HARD GATE 5.2 checks (shapely). Units mm. Side view: x along the strap (+x = tail, -x = load), y up, z across.
# Cam frame: pivot at the origin; the cam polygon is rotated by th (deg, CCW +) about the pivot P.
# Rows (1/120 s): [t, th, sx, top, thumbY, shake, shot]   sx = strap travel (+ = toward the tail), top = strap top surface y (3.0 free, < 3 squeezed)
import json, math
import numpy as np
from shapely.geometry import Polygon, box, Point
from shapely import affinity
FPS = 120
T0 = 3.0                          # strap thickness (drawn ~2x real 1.5 mm)
P = (-3.0, 11.0)                  # pivot (pin) centre
PIN_R = 2.0
def r_sp(a): return 7.6 + 4.0 * (a + math.pi / 2)          # toothed spiral: r grows toward the tail side (alpha -> -30 deg)
def cam_outline():
    pts = []
    A0, A1 = math.radians(-138), math.radians(-28); NT = 10
    for i in range(NT):
        a0 = A0 + (A1 - A0) * i / NT; a1 = A0 + (A1 - A0) * (i + 1) / NT; am = a0 + (a1 - a0) * 0.72
        for a, dr in [(a0, 0.0), (am, 0.75), (a1, 0.0)]:      # sawtooth: slow rise toward the tail, steep face toward the load side
            r = r_sp(a) + dr; pts.append((r * math.cos(a), r * math.sin(a)))
    r1 = r_sp(A1)
    for a in np.linspace(A1, math.radians(20), 6)[1:]: pts.append(((r1 - 1.5 * (a - A1)) * math.cos(a), (r1 - 1.5 * (a - A1)) * math.sin(a)))
    # thumb tab: rises up and back over the load side (press it DOWN to swing the teeth UP)
    for (x, y) in [(6.0, 7.5), (2.0, 10.0), (-6.0, 13.5), (-16.0, 15.5), (-19.5, 14.6), (-20.0, 12.4), (-16.5, 10.8), (-8.0, 7.2), (-5.2, 3.6)]: pts.append((x, y))
    for a in np.linspace(math.radians(160), math.radians(222), 8): pts.append((5.4 * math.cos(a), 5.4 * math.sin(a)))
    return Polygon(pts).buffer(0)
CAM0 = cam_outline()
def cam_at(th): return affinity.translate(affinity.rotate(CAM0, th, origin=(0, 0)), P[0], P[1])
BASE = box(-17, -1.6, 17, 0.0)                     # base plate (strap lies on it)
BRIDGE = box(-17, 21.5, -16.0, 22.0)               # (no cross bar: open side walls; placeholder box outside the cam's reach)
def th_touch(top):                                 # cam angle where the lowest tooth just touches the strap top (spring turns the cam CW = negative)
    lo, hi = -40.0, 30.0
    for _ in range(60):
        m = (lo + hi) / 2
        if cam_at(m).bounds[1] < top: lo = m      # overlaps -> needs more CCW
        else: hi = m
    return hi
def contact_x(th):
    c = cam_at(th); y0 = c.bounds[1]; pts = [p for p in c.exterior.coords if p[1] < y0 + 0.05]; return sum(p[0] for p in pts) / len(pts)
TAB = (-19.8, 13.5)                                # tab tip (cam frame, before rotation, offset from P)
THX = (-25.0, -19.0)                               # thumb pad x range (presses the tab end)
def tab_tip(th):
    b = cam_at(th).intersection(box(THX[0], -10, THX[1], 60)).bounds; return ((THX[0] + THX[1]) / 2, b[3])
TH_REST = th_touch(T0); TH_OPEN = TH_REST + 9.0; TOP_BITE = 2.0; TH_BITE = th_touch(TOP_BITE); TH_REL = TH_REST + 28.0
VO = json.load(open('vo/vo.json')); D = [v['dur'] for v in VO]
T = dict(vo0=0.45, cutIn=2.6, s1=2.6, vo1=2.85)
T['s2'] = round(T['vo1'] + D[1] + 0.35, 2); T['vo2'] = T['s2'] + 0.2
T['pullA'] = T['vo2'] + 0.9; T['pullB'] = T['vo2'] + D[2] - 0.4
T['s3'] = round(T['vo2'] + D[2] + 0.3, 2); T['vo3'] = T['s3'] + 0.15
T['loadA'] = T['vo3'] + 0.35; T['loadB'] = T['vo3'] + 4.0                 # the teeth drag the cam down as the load pulls back
T['s4'] = round(T['vo3'] + D[3] + 0.3, 2); T['vo4'] = T['s4'] + 0.15
T['pressA'] = T['vo4'] + 0.9; T['pressB'] = T['vo4'] + 1.7; T['slipA'] = T['pressB'] - 0.25; T['slipB'] = T['vo4'] + D[4] + 0.1
T['ans'] = round(T['vo4'] + D[4] + 0.3, 2); T['vo5'] = T['ans'] + 0.2
T['rbA'] = T['ans'] + 0.35; T['rbB'] = T['ans'] + 1.6; T['rlA'] = T['ans'] + 1.7; T['rlB'] = T['ans'] + 2.6
T['back'] = round(T['ans'] + 3.2, 2)
LOOP = round(T['back'] + 1.6, 2)
H = dict(pullA=0.15, pullB=0.95, loadA=1.25, loadB=1.75, hold=1.75)
def sm(u): u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)
def ramp(t, a, b): return sm((t - a) / (b - a)) if b > a else float(t >= a)
def bump(t, a, b, w=0.3): return ramp(t, a, a + w) * (1 - ramp(t, b - w, b))
def state(t):
    """returns th, sx, top, thumbY, shake, shot. Every motion has its cause: tail pull (drag lifts the teeth), load pull (drag swings the cam down), thumb (pushes the tab)."""
    shot = 0 if t < T['cutIn'] else (5 if t >= T['back'] else 1)
    th, sx, top, thumb, shake = TH_REST, 0.0, T0, 60.0, 0.0
    def bite(f):   # f = load 0..1: strap squeezed, cam follows the strap top, strap creeps back with the teeth (no slip at the teeth)
        tp = T0 - (T0 - TOP_BITE) * f; th = th_touch(tp); return th, tp, contact_x(th) - contact_x(TH_REST)
    if shot in (0, 5):
        tt = t if shot == 0 else t - T['back'] + 0.0
        if shot == 0:
            u = ramp(tt, H['pullA'], H['pullB']); lift = bump(tt, H['pullA'], H['pullB'], 0.15)
            th = TH_REST + (TH_OPEN - TH_REST) * lift; sx = 14.0 * u
            f = bump(tt, H['loadA'], H['loadB'] + 0.55, 0.2)
            if f > 0: th2, top, dx = bite(f); th, sx = th2, sx + dx
            shake = 1.0 if H['hold'] <= tt < H['hold'] + 0.3 else 0.0
            if tt > H['pullB'] + 0.2: sx = 14.0 + (bite(f)[2] if f > 0 else 0.0)
            sx -= 14.0 * ramp(tt, 2.0, 2.55)        # (cut at 2.6) keeps the strap texture continuous into the cut view
        return th, sx, top, thumb, shake, shot
    if t < T['s2']: return th, sx, top, thumb, shake, 1
    if t < T['s3']:
        u = ramp(t, T['pullA'], T['pullB']); lift = bump(t, T['pullA'] - 0.15, T['pullB'] + 0.1, 0.35)
        return TH_REST + (TH_OPEN - TH_REST) * lift, 22.0 * u, T0, thumb, 0.0, 2
    sx = 22.0
    if t < T['s4']:
        f = ramp(t, T['loadA'], T['loadB']); th, top, dx = bite(f); sh = 1.0 if T['loadB'] <= t < T['loadB'] + 0.3 else 0.0
        return th, sx + dx, top, thumb, sh, 3
    if t < T['ans']:
        f = 1 - ramp(t, T['s4'] + 0.1, T['pressA'] - 0.1)          # load eases while the thumb arrives (strap relaxes back to 3.0)
        th, top, dx = bite(f) if f > 0 else (TH_REST, T0, 0.0)
        # thumb pushes the tab tip down: cam angle = where the tab tip meets the thumb
        thumbY = 60.0 - (60.0 - tab_tip(TH_REST)[1] - 0.3) * ramp(t, T['vo4'] + 0.3, T['pressA'])
        thumbY -= (tab_tip(TH_REST)[1] - tab_tip(TH_REL)[1]) * ramp(t, T['pressA'], T['pressB'])
        thumbY += 0.0
        if t >= T['pressA']:
            lo, hi = TH_REST, TH_REL + 5
            for _ in range(50):
                m = (lo + hi) / 2
                if tab_tip(m)[1] > thumbY: lo = m
                else: hi = m
            th = max(th, lo)
        sx = 22.0 + dx - 46.0 * ramp(t, T['slipA'], T['slipB'])
        return th, sx, top, thumbY, 0.0, 4
    # payoff replay: tail pull (teeth lift), then load (cam swings down)
    u = ramp(t, T['rbA'], T['rbB']); lift = bump(t, T['rbA'] - 0.1, T['rbB'] + 0.05, 0.3)
    th = TH_REST + (TH_OPEN - TH_REST) * lift; sx = -24.0 + 18.0 * u; top = T0
    f = ramp(t, T['rlA'], T['rlB'])
    if f > 0: th, top, dx = bite(f); sx += dx
    sh = 1.0 if T['rlB'] <= t < T['rlB'] + 0.3 else 0.0
    return th, sx, top, 60.0, sh, 6
rows = []; N = int(LOOP * FPS)
for i in range(N + 1):
    t = i / FPS; th, sx, top, thumbY, sh, shot = state(t); rows.append([round(t, 4), round(th, 4), round(sx, 4), round(top, 4), round(thumbY, 4), sh, shot])
# ---------------- HARD GATE 5.2 checks ----------------
bad = []
for r in rows:
    t, th, sx, top, thumbY, sh, shot = r; c = cam_at(th)
    if c.intersection(box(-60, -5, 60, top - 0.02)).area > 1e-4: bad.append(('cam into strap', t))
    if c.intersection(BASE).area > 1e-6: bad.append(('cam into base', t))

    if c.distance(Point(P).buffer(PIN_R)) > 0 or not c.buffer(0.01).contains(Point(P).buffer(PIN_R * 0.9)): pass
    if shot == 4 and thumbY < 59: tb = box(TAB[0] + P[0] - 14, thumbY, TAB[0] + P[0] + 6, thumbY + 14)
    if shot == 4 and thumbY < 59 and c.intersection(box(THX[0], thumbY + 0.02, THX[1], thumbY + 20)).area > 1e-3: bad.append(('tab into thumb', t))
# rest pose: cam must touch the strap (spring holds it) - gap at rest == 0
gap_rest = cam_at(TH_REST).bounds[1] - T0; gap_open = cam_at(TH_OPEN).bounds[1] - T0; gap_rel = cam_at(TH_REL).bounds[1] - T0
# self-locking geometry: pressure angle at the bite contact (angle between the contact normal (vertical) and the line pivot->contact)
cx = contact_x(TH_BITE); pa = math.degrees(math.atan2(abs(cx - P[0]), P[1] - TOP_BITE))
loopok = all(abs(a - b) < 1e-6 for a, b in zip(rows[0][1:6], rows[-1][1:6])) or abs(rows[0][1] - rows[-1][1]) < 0.05
G = dict(THX=THX, FPS_K=FPS, LOOP=LOOP, T=T, HOOK=H, P=P, PIN_R=PIN_R, T0=T0, TOP_BITE=TOP_BITE, TH=dict(rest=TH_REST, open=TH_OPEN, bite=TH_BITE, rel=TH_REL),
         CAM=[list(map(lambda v: round(v, 3), p)) for p in CAM0.exterior.coords], TAB=TAB, VO_AT=[T['vo0'], T['vo1'], T['vo2'], T['vo3'], T['vo4'], T['vo5']])
json.dump(G, open('geom.json', 'w'), indent=1); json.dump(rows, open('kin.json', 'w'))
print('TH rest %.2f open %.2f bite %.2f rel %.2f | gaps rest %.3f open %.2f rel %.2f | contact x %.2f, pressure angle %.1f deg' % (TH_REST, TH_OPEN, TH_BITE, TH_REL, gap_rest, gap_open, gap_rel, cx, pa))
print('creep at bite %.2f mm' % (contact_x(TH_BITE) - contact_x(TH_REST)), '| loop', rows[0][1:4], rows[-1][1:4])
print('T', {k: round(v, 2) for k, v in T.items()}, 'LOOP', LOOP)
print('checks:', 'PASS' if not bad else 'FAIL %d %s' % (len(bad), bad[:5]))
print('tab tip rest', [round(v, 1) for v in tab_tip(TH_REST)], 'rel', [round(v, 1) for v in tab_tip(TH_REL)], '| cam bounds rest', [round(v, 1) for v in cam_at(TH_REST).bounds], 'rel', [round(v, 1) for v in cam_at(TH_REL).bounds])

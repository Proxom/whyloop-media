# p117 locking pliers "WHY DOES IT / STAY LOCKED?" kinematics + HARD GATE 5.2 checks. Units mm, deg, s.
# Side view, xy plane of the FIXED part (upper handle + fixed jaw), y up. Four-bar: ground A (jaw pivot) - D (screw tip),
# jaw A-B, lower handle B-C, toggle link C-D. Driven by the link angle about D (monotonic through dead centre).
# Dead centre: B, C, D in one line = BD longest = jaw tightest. Lock: C 2.0 mm past the line, the link rests on a stop pin on the handle.
import json, math
import numpy as np
from shapely.geometry import Polygon, Point, LineString
from shapely import affinity
FPS_K = 120
VO = [d['dur'] for d in json.load(open('vo/vo.json'))]
T = dict(vo0=0.15, cutIn=2.75, s1=2.85, vo1=3.0, q1A=3.5, q1B=5.3, s2=6.2, vo2=6.35, q2A=7.0, q2B=8.7, q3A=10.2, q3B=10.45,
         s3=12.5, vo3=12.65, letgo=13.0, push=13.6, tug1=17.3, tug2=18.2, ans=19.85, vo4=20.0, relA=22.3, relB=22.9, opA=22.9, opB=23.35)
LOOP = 25.6
starts = [T['vo0'], T['vo1'], T['vo2'], T['vo3'], T['vo4']]; nxt = [T['cutIn'], T['s2'], T['s3'], T['ans'], LOOP - 1.2]
for i in range(5): assert starts[i] + VO[i] < nxt[i], ('VO overlap', i, round(starts[i] + VO[i], 2), nxt[i])
A = np.array([44.0, -26.0]); D = np.array([150.0, -12.0]); B0 = np.array([62.0, -58.0])
LBC = 37.0; LBD0 = float(np.linalg.norm(D - B0)); LCD = LBD0 - LBC; LAB = float(np.linalg.norm(B0 - A))
C0 = B0 + (D - B0) / LBD0 * LBC          # dead-centre pose: C on the line B-D
a0 = math.atan2(*(C0 - D)[::-1])
def circ(P, r1, Q, r2, near):
    d = np.linalg.norm(Q - P); a = (r1 * r1 - r2 * r2 + d * d) / (2 * d); h = math.sqrt(max(0, r1 * r1 - a * a)); m = P + (Q - P) * a / d; n = np.array([-(Q - P)[1], (Q - P)[0]]) / d
    s1, s2 = m + h * n, m - h * n; return s1 if np.linalg.norm(s1 - near) < np.linalg.norm(s2 - near) else s2
def pose(da):   # da = link angle (deg) from dead centre; + = open side
    al = a0 + math.radians(da); C = D + LCD * np.array([math.cos(al), math.sin(al)]); B = circ(A, LAB, C, LBC, B0)
    th = math.degrees(math.atan2(*(B - A)[::-1]) - math.atan2(*(B0 - A)[::-1]))          # jaw rotation about A (+ = open)
    n = (D - B) / np.linalg.norm(D - B); e = n[0] * (C - B)[1] - n[1] * (C - B)[0]       # C offset from line B-D (+ = past centre, locked side)
    return B, C, th, e
def da_for_e(e_t):
    lo, hi = -6.0, 0.0
    for _ in range(60):
        m = (lo + hi) / 2; (lo, hi) = (lo, m) if pose(m)[3] < e_t else (m, hi)
    return (lo + hi) / 2
DA_OPEN = 16.0; DA_TOUCH = 5.0; DA_LOCK = da_for_e(3.5); DA_TUG = da_for_e(0.8); DA_REL = 3.0
BL, CL, THL, EL = pose(DA_LOCK)
# ---------- part outlines in their own frames (= world at the LOCK pose; the jaw frame = world at jaw angle THL) ----------
PIPE_C = (18.0, -30.0); PIPE_R = 10.0
def teeth(x0, x1, y, h, up, n):   # saw teeth on a jaw face (tips at y)
    pts = []; w = (x1 - x0) / n
    for i in range(n): pts += [(x0 + i * w, y - (h if up else -h)), (x0 + (i + 0.5) * w, y)]
    return pts + [(x1, y - (h if up else -h))]
# fixed part: jaw nose (solid) + handle channel web; teeth tips at y = -20 (top of the pipe)
UPPER_NOSE = [(-3, -13)] + teeth(1, 35, -20, 1.2, False, 7)[::-1][::-1] + [(38, -22), (50, -21), (58, -15), (84, -12.5), (84, 5), (60, 7), (22, 5), (4, 0)]
UPPER_NOSE = [(-3, -13), (1, -18.8)] + teeth(1, 35, -20, 1.2, False, 7)[1:] + [(38, -21), (50, -20), (58, -14), (84, -12.5), (84, 5), (60, 7), (22, 5), (4, 0)]
NOSE_PLATE = [(36, -21), (52, -21), (54, -36), (44, -36), (36, -30)]      # behind the jaw (z -7..-3), carries pin A
WEB = [(84, -1), (222, 1), (222, 5), (84, 5)]                               # channel top web (full width)
BACK = [(84, -12.5), (205, -14), (222, -13), (222, 5), (84, 5)]             # channel back flange (z -6..-3)
# moving jaw (closed frame at jaw angle 0, then rotated to THL so the teeth touch the pipe at lock)
JAW0 = teeth(2, 34, -40.0, 1.2, True, 7)[::-1] + [(0, -44), (6, -49), (30, -50), (46, -47), (56, -58), (60, -64), (68, -62), (66, -52), (52, -35), (47, -23.5), (41, -24), (37, -27), (37, -36)]
# find the tooth height offset so that at jaw angle THL the teeth tips just touch the pipe
def jaw_poly(th, dy=0.0): return affinity.rotate(affinity.translate(Polygon(JAW0), 0, dy), th, origin=tuple(A))
pipe = Point(*PIPE_C).buffer(PIPE_R, 128)
lo, hi = -3.0, 3.0
for _ in range(60):
    m = (lo + hi) / 2; (lo, hi) = (m, hi) if jaw_poly(THL, m).distance(pipe) > 1e-6 else (lo, m)
JAW_DY = lo; JAW0 = [(x, y + JAW_DY) for x, y in JAW0]
# lower handle (frame = world at lock): plate from B to C, then the grip to the rear; stop pin (on the handle, in front at the link layer)
def lpt(p): return tuple(p)
HANDLE = [(BL[0] - 7, BL[1] - 4), (BL[0] + 2, BL[1] - 9), (CL[0] + 20, CL[1] - 9), (228, -46), (232, -40), (226, -34), (CL[0] + 22, CL[1] + 1), (CL[0] + 2, CL[1] + 8), (CL[0] - 8, CL[1] + 6), (BL[0] - 2, BL[1] + 8)]
LINK_W = 4.0  # half width
def link_poly(C):
    return LineString([tuple(C), tuple(D)]).buffer(LINK_W, 32)
# stop pin: on the handle, touching the link's edge at lock, 22 mm from C toward D, on the side the link swings to when C goes further past centre
ul = (D - CL) / np.linalg.norm(D - CL); nl = np.array([-ul[1], ul[0]])
cands = [CL + ul * 34 + s * nl * (LINK_W + 2.5) for s in (1, -1)]
def handle_xf(B, C):   # rigid transform handle frame (lock) -> world
    ang = math.degrees(math.atan2(*(C - B)[::-1]) - math.atan2(*(CL - BL)[::-1])); return ang
def to_world(p, B, C):
    ang = math.radians(handle_xf(B, C)); r = np.array(p) - BL; return B + np.array([r[0] * math.cos(ang) - r[1] * math.sin(ang), r[0] * math.sin(ang) + r[1] * math.cos(ang)])
def gap(pt, da):
    B, C, _, _ = pose(da); return Point(*to_world(pt, B, C)).distance(link_poly(C)) - 2.5
STOP = None
for c in cands:
    if gap(c, DA_LOCK - 0.5) < -0.01 and gap(c, DA_LOCK + 0.5) > 0: STOP = c
assert STOP is not None
TAB = list(LineString([tuple(CL + np.array([16.0, -6.0])), tuple(STOP)]).buffer(4.5, 8).exterior.coords)   # handle tab that carries the stop pin
HANDLE_FULL = Polygon(HANDLE).union(Polygon(TAB))
# release lever: pivot on the handle 30 mm behind C, nose pushes the link's other edge; rest angle leaves 1.2 mm at lock
LP = CL + np.array([30.0, -6.0]); NOSE_R = 2.2
side = 1 if np.dot(STOP - CL, nl) > 0 else -1   # the lever nose sits beside the stop pin and pushes the link OFF the stop
NOSE0 = CL + ul * 12 + side * nl * (LINK_W + NOSE_R + 1.2)       # nose centre at rest (handle frame)
LEVER_TAIL = LP + np.array([34.0, -10.0])
def nose_world(lev, B, C):   # lever rotation lev (deg, about LP in the handle frame)
    a = math.radians(lev); r = NOSE0 - LP; p = LP + np.array([r[0] * math.cos(a) - r[1] * math.sin(a), r[0] * math.sin(a) + r[1] * math.cos(a)]); return to_world(p, B, C)
def nose_gap(lev, da):
    B, C, _, _ = pose(da); return Point(*nose_world(lev, B, C)).distance(link_poly(C)) - NOSE_R
sgn = 1 if nose_gap(2, DA_LOCK) < nose_gap(0, DA_LOCK) else -1      # lever direction that moves the nose toward the link
def lever_contact(da):     # smallest lever rotation from rest that touches the link at this pose
    lo, hi = 0.0, 40.0
    if nose_gap(0, da) <= 0: return 0.0
    for _ in range(50):
        m = (lo + hi) / 2; (lo, hi) = (m, hi) if nose_gap(sgn * m, da) > 0 else (lo, m)
    return sgn * hi
# ---------- timeline ----------
def ease(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)
def seg(t, a, b, v0, v1): return v0 if t <= a else (v1 if t >= b else v0 + (v1 - v0) * ease((t - a) / (b - a)))
def snapf(t, a, b, v0, v1):
    if t <= a: return v0
    if t >= b: return v1
    u = (t - a) / (b - a); return v0 + (v1 - v0) * u * u
def jolt(t, a, g=0.6): return g * math.sin((t - a) * 2 * math.pi * 12) * math.exp(-(t - a) / 0.07) if a <= t < a + 0.3 else 0.0
HOOK = dict(qA=0.15, qB=0.62, sA=0.62, sB=0.75, off=1.05, tug=1.7)
def state(t):   # -> da, shot, squeeze (finger pushes the handle up), lever (finger on the release lever), jolt
    if t < T['cutIn']:
        h = HOOK
        if t < h['sA']: return seg(t, h['qA'], h['qB'], DA_OPEN, 0.6), 0, 1, 0, 0
        if t < h['off']: return snapf(t, h['sA'], h['sB'], 0.6, DA_LOCK), 0, 1, 0, jolt(t, h['sB'], 0.3)
        return DA_LOCK, 0, 0, 0, jolt(t, h['tug'], 0.6)
    if t < T['s2']: return seg(t, T['q1A'], T['q1B'], DA_OPEN, DA_TOUCH), 1, 1 if t > T['q1A'] - 0.2 else 0, 0, 0
    if t < T['s3']:
        if t < T['q3A']: return seg(t, T['q2A'], T['q2B'], DA_TOUCH, 0.0), 2, 1, 0, 0
        return snapf(t, T['q3A'], T['q3B'], 0.0, DA_LOCK), 2, 1, 0, jolt(t, T['q3B'], 0.3)
    if t < T['ans']:
        sq = 1 if t < T['letgo'] else 0
        d = DA_LOCK
        for tg in (T['tug1'], T['tug2']):     # a pull on the handle: C moves toward the line (tighter), the pipe pushes it back onto the stop
            if tg - 0.25 <= t < tg + 0.3: d = DA_LOCK + (DA_TUG - DA_LOCK) * math.sin(math.pi * min(1, (t - tg + 0.25) / 0.45)) ** 2 if t < tg + 0.2 else DA_LOCK
        return d, 3, sq, 0, jolt(t, T['tug1'] + 0.2, 0.3) + jolt(t, T['tug2'] + 0.2, 0.3)
    if t < T['relA'] - 0.35: return DA_LOCK, 4, 0, 0, 0
    if t < T['relA']: return DA_LOCK, 4, 0, 1, 0
    if t < T['opA']: return seg(t, T['relA'], T['relB'], DA_LOCK, DA_REL), 4, 0, 1, 0
    return snapf(t, T['opA'], T['opB'], DA_REL, DA_OPEN), 4, 0, 2, 0   # 2 = lever springs back to rest, the jaw spring opens the pliers
rows = []
for i in range(int(LOOP * FPS_K) + 2):
    t = i / FPS_K; da, shot, sq, lv, j = state(t)
    B, C, th, e = pose(da)
    lev = (lever_contact(DA_REL) * (1 - ease((t - T['opA']) / 0.3))) if lv == 2 else 0.0 if not lv else (lever_contact(DA_LOCK) * ease((t - T['relA'] + 0.35) / 0.35) if t < T['relA'] else lever_contact(da))
    # pipe squeeze (elastic, ~0.1 mm max): penetration of the rigid jaw at angles tighter than the lock pose
    pen = max(0.0, PIPE_R - (jaw_poly(th).distance(Point(*PIPE_C)))) if th < THL else 0.0
    rows.append([round(t, 5), da, shot, sq, lv, j, lev, th, pen])
# ---------- HARD GATE 5.2 checks over the whole loop ----------
UPPER = Polygon(UPPER_NOSE); WEBP = Polygon(WEB); HP0 = HANDLE_FULL
mins = dict(jaw_upper=9, jaw_pipe=9, handle_upper=9, handle_pipe=9, link_web=9, stop_link=9, nose_link=9, handle_jaw=9)
maxpen = 0; lever_tail_moves = 0
SPR_J = (48.0, -40.0 + 0); SPR_U = (78.0, -14.0); mins['spring'] = 9   # jaw-opening tension spring (z -1.6..1.6, between the handle plates' layer: must clear the handle, link-free)
for r in rows[::2]:
    t, da, shot, sq, lv, j, lev, th, pen = r
    B, C, _, e = pose(da); J = jaw_poly(th)
    sq_pipe = affinity.translate(affinity.scale(pipe, 1, (PIPE_R - pen / 2) / PIPE_R, origin=PIPE_C), 0, pen / 2)
    ang = handle_xf(B, C); H = affinity.translate(affinity.rotate(HP0, ang, origin=tuple(BL)), *(B - BL))
    L = link_poly(C)
    mins['jaw_upper'] = min(mins['jaw_upper'], J.distance(UPPER) if J.intersection(UPPER).area < 1e-3 else -J.intersection(UPPER).area); mins['jaw_pipe'] = min(mins['jaw_pipe'], J.distance(sq_pipe) if J.intersection(sq_pipe).area < 1e-3 else -J.intersection(sq_pipe).area)
    mins['handle_upper'] = min(mins['handle_upper'], H.distance(UPPER), H.distance(Polygon(BACK)))
    mins['handle_pipe'] = min(mins['handle_pipe'], H.distance(pipe))
    mins['link_web'] = min(mins['link_web'], L.distance(WEBP))
    sp = Point(*to_world(STOP, B, C)).buffer(2.5, 32); mins['stop_link'] = min(mins['stop_link'], -sp.intersection(L).area if sp.intersects(L) and sp.intersection(L).area > 1e-3 else sp.distance(L))
    nz = Point(*nose_world(lev, B, C)).buffer(NOSE_R, 32); mins['nose_link'] = min(mins['nose_link'], -nz.intersection(L).area if nz.intersection(L).area > 1e-3 else nz.distance(L))
    mins['handle_jaw'] = min(mins['handle_jaw'], H.difference(Point(*B).buffer(10)).distance(J.difference(Point(*B).buffer(10))) if H.difference(Point(*B).buffer(10)).intersection(J).area < 1e-3 else -1)
    sj = affinity.rotate(Point(SPR_J[0], SPR_J[1] + JAW_DY), th, origin=tuple(A)); SL = LineString([(sj.x, sj.y), SPR_U]).buffer(1.6)
    mins['spring'] = min(mins['spring'], SL.distance(H))
    lv_r = [to_world(LP + np.array([(p - LP)[0] * math.cos(math.radians(lev)) - (p - LP)[1] * math.sin(math.radians(lev)), (p - LP)[0] * math.sin(math.radians(lev)) + (p - LP)[1] * math.cos(math.radians(lev))]), B, C) for p in (NOSE0, LP, LEVER_TAIL)]
    LB = LineString([tuple(p) for p in lv_r]).buffer(1.6).difference(Point(*lv_r[0]).buffer(NOSE_R + 0.3))
    mins['lever_link'] = min(mins.get('lever_link', 9), LB.distance(L)); mins['lever_stop'] = min(mins.get('lever_stop', 9), LB.distance(sp))
    maxpen = max(maxpen, pen)
    assert e <= 3.5 + 1e-6, ('C beyond the stop', t, e)
print('min distances (mm, negative = overlap area mm2):', {k: round(v, 3) for k, v in mins.items()})
for k in ('lever_link', 'lever_stop', 'spring', 'jaw_upper', 'handle_upper', 'handle_pipe', 'link_web', 'stop_link', 'nose_link', 'jaw_pipe'): assert mins[k] > -0.05, ('OVERLAP', k, mins[k])
# causes: the link angle decreases (closing) only while the handle is squeezed, or in the hook snap / step-3 snap (squeeze still on), or the tug return (the pipe pushes it back);
# it increases past the line only while the release lever pushes; it opens to DA_OPEN only after the lever pushed it over (the jaw spring pulls it open)
for a, c in zip(rows, rows[1:]):
    if c[2] != a[2]: continue
    if c[1] < a[1] - 1e-9 and c[1] > DA_TUG + 1e-6: assert c[3] == 1, ('closed without a squeeze', c[0])
    if c[1] > a[1] + 1e-9 and a[1] < 0 and c[1] > DA_TUG + 1e-6: assert c[4] == 1, ('crossed back over without the lever', c[0])
assert abs(rows[-1][1] - rows[0][1]) < 1e-6, 'loop not closed'
G = dict(A=A.tolist(), D=D.tolist(), LBC=LBC, LCD=LCD, LAB=LAB, B_LOCK=BL.tolist(), C_LOCK=CL.tolist(), TH_LOCK=THL, PIPE_C=PIPE_C, PIPE_R=PIPE_R,
         UPPER=UPPER_NOSE, NOSE_PLATE=NOSE_PLATE, WEB=WEB, BACK=BACK, JAW=JAW0, HANDLE=HANDLE, LINK_W=LINK_W, STOP=STOP.tolist(), LP=LP.tolist(), NOSE0=NOSE0.tolist(),
         NOSE_R=NOSE_R, TAB=[list(p) for p in TAB], SPR_J=[SPR_J[0], SPR_J[1] + JAW_DY], SPR_U=SPR_U, TAIL=LEVER_TAIL.tolist(), DA_LOCK=DA_LOCK, DA_OPEN=DA_OPEN, A0=math.degrees(a0), LOOP=LOOP, T=T, FPS_K=FPS_K, HOOK=HOOK)
json.dump(G, open('geom.json', 'w'), indent=1)
# rows for the scene: [t, da, shot, squeeze, lever, jolt, leverAngle, jawAngle, pipeSqueeze, Bx, By, Cx, Cy, handleAngle, e]
out = []
for r in rows:
    B, C, th, e = pose(r[1]); out.append([round(v, 5) for v in r + [B[0], B[1], C[0], C[1], handle_xf(B, C), e]])
json.dump(out, open('kin.json', 'w'))
print('kin PASS: lock da %.2f (e 3.5 mm, jaw %.3f deg past tightest), open jaw %.1f deg, tug e %.2f, max pipe squeeze %.3f mm, stop side %s, lever dir %d' % (DA_LOCK, THL, pose(DA_OPEN)[2], pose(DA_TUG)[3], maxpen, STOP.round(1), sgn))

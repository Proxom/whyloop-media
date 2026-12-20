# p120 trailer ball coupler kinematics + geometry + HARD GATE 5.2 checks (shapely, 1/120 s). Units mm.
# Side section: x = toward the trailer (rear), y = up, cut plane z = 0. Hitch ball centre fixed at (0,0), R = 1 in (2 in ball).
# Coupler body (socket + tongue channel) moves only vertically (dy). Ball clamp slides along d (back-up, 20 deg) by s (0 = closed).
# Lever = bellcrank on pin Q in the channel walls; its crank tip C drives a link C-K to the clamp ear pin K (slider-crank).
# Model after US 4,763,917 (ball clamp moves back and forth, closes the open rear side of the socket under the ball).
import json, math, numpy as np
from shapely.geometry import Polygon, Point, LineString, box
from shapely import affinity
from shapely.ops import unary_union
FPS_K = 120
VO = [d['dur'] for d in json.load(open('vo/vo.json'))]
T = dict(vo0=0.3, cutIn=3.0, s1=3.0, vo1=3.15, fA=3.0, fB=3.6, poA=3.5, poB=4.0, luA=4.1, luB=5.0, liA=5.5, liB=6.4, loA=6.9, loB=7.9,
         s2=8.4, vo2=8.55, ldA=9.0, ldB=10.0, eq=10.4, bars=11.4,
         s3=14.4, vo3=14.55, b1A=15.0, b1B=15.25, b1C=15.9, b1D=16.3, b2A=17.0, b2B=17.25, b2C=17.9, b2D=18.3,
         s4=19.4, vo4=19.55, piA=19.9, piB=20.8, ans=22.5, vo5=22.65, back=25.0)
LOOP = 26.6
HOOK = dict(b1A=0.5, b1B=0.72, b1C=1.1, b1D=1.4, b2A=1.7, b2B=1.92, b2C=2.3, b2D=2.6)
starts = [T[f'vo{i}'] for i in range(6)]; nxt = [T['cutIn'], T['s2'], T['s3'], T['s4'], T['ans'], LOOP - 1.25]
for i in range(6): assert starts[i] + VO[i] < nxt[i], ('VO overlap', i, round(starts[i] + VO[i], 2), nxt[i])
R = 25.4; PLAY = 3.0                       # play drawn bigger (real: adjusted snug)
RO = 34.0; YS = 10.0; YB = -18.0          # nose outer radius, split height upper dome / skirt, skirt bottom
DOME_C = 8.0; TOP = DOME_C + RO           # outer dome arc centre y, top y = 42
GAPH = 0.75                               # half-angle (rad) of the rear opening in the skirt (clamp passes here)
ANG = math.radians(20); d = np.array([math.cos(ANG), math.sin(ANG)]); n = np.array([-d[1], d[0]])
A0, A1 = -8.0, -55.0                      # clamp arc (deg, about the ball centre), all below the widest part
CW = 16.0                                 # clamp half-width (z)
def arc(r, a0, a1, cx=0.0, cy=0.0, k=24): return [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in np.linspace(a0, a1, k)]
# clamp outline (closed pose, coupler at rest dy=0): concave face = ball circle shifted down by PLAY, then a block running back along d
face = arc(R, A0, A1, 0, -PLAY)
tip, low = np.array(face[0]), np.array(face[-1])
CL_LEN = 38.0
EAR = [tuple(tip + 30 * d + 0.5 * n), tuple(tip + 30 * d + 9 * n), tuple(tip + 36 * d + 9 * n), tuple(tip + 37.5 * d + 0.5 * n)]
CLAMP_PTS = face + [tuple(low + CL_LEN * d), tuple(tip + CL_LEN * d)]
CLAMP = Polygon(CLAMP_PTS)
K0 = tip + 33 * d + 5.5 * n               # link pin on the ear (clamp side, z -16..-22)
PEG = tip + 18 * d - 7 * n                # guide peg in the wall track (z -16..-30)
# lever bellcrank
Q = np.array([74.0, 26.0]); CR = 20.0; C0 = Q + np.array([0, -CR]); LINK = float(np.linalg.norm(C0 - K0))
def crank(th): th = math.radians(th); return Q + CR * np.array([math.sin(th), -math.cos(th)])
def slide(th):   # clamp travel s for lever angle th (deg, + = lifted, CCW): |K0 + s d - C(th)| = LINK, the root near 0
    C = crank(th); lo, hi = -5.0, 30.0
    f = lambda s: np.linalg.norm(K0 + s * d - C) - LINK
    for _ in range(80):
        m = (lo + hi) / 2; (lo, hi) = (m, hi) if f(m) * f(lo) > 0 else (lo, m)
    return lo
# choose the open lever angle so the clamp clears the ball: every clamp point at x >= R + 1.5 when open (ball passes vertically)
TH_O = None
for th in np.arange(10, 80, 0.25):
    s = slide(th); P = affinity.translate(CLAMP, *(s * d))
    if min(x for x, y in P.exterior.coords) >= R + 1.5 or Polygon(P).distance(LineString([(R + 1.5, -60), (R + 1.5, 60)])) > 0 and Polygon(P).bounds[0] > R + 1.5:
        TH_O = float(th); break
assert TH_O is not None
S_O = slide(TH_O)
# lever handle (lever-local = world at th=0): stem from Q up through a slot in the top plate, then back along the top
LEV = [(70, 26), (78, 26), (82, 46), (172, 47.5), (176, 51), (172, 55), (78, 54), (71, 46)]
LEV_POLY = Polygon(LEV).union(Point(*Q).buffer(7, 32)).union(LineString([tuple(Q), tuple(C0)]).buffer(4.5, 16))
PIN_HOLE = (150.0, 51.0)                   # safety pin hole through the lever + the ears (closed)
# body section at z = 0 (cut face) and parts for the 3D build
def nose_profile():   # (r, y) closed ring for the lathe (upper part) and skirt
    up_in = [(math.sqrt(max(R * R - y * y, 0)), y) for y in np.linspace(YS, R, 18)]
    up_out = [(RO * math.cos(a), DOME_C + RO * math.sin(a)) for a in np.linspace(math.pi / 2, math.asin((YS - DOME_C) / RO), 20)]
    upper = up_in + [(0.0, R), (0.0, TOP)] + up_out
    sk_in = [(math.sqrt(max(R * R - y * y, 0)) if y > 0 else R, y) for y in np.linspace(YS, YB, 20)]
    skirt = sk_in + [(RO, YB), (RO, YS)]
    return upper, skirt
UPPER, SKIRT = nose_profile()
def mirror_section(prof, side):   # lathe profile -> section polygon at z=0 on one side (x = side * r)
    return Polygon([(side * r, y) for r, y in prof]).buffer(0)
SEC_NOSE = unary_union([mirror_section(UPPER, 1), mirror_section(UPPER, -1), mirror_section(SKIRT, -1)])   # rear skirt = opening
PLATE_X0, PLATE_X1, PLATE_Y0 = 18.0, 330.0, 36.0
SLOT = (50.0, 102.0)
SEC_PLATE = box(PLATE_X0, PLATE_Y0, SLOT[0], TOP).union(box(SLOT[1], PLATE_Y0, PLATE_X1, TOP))
SEC_BODY = SEC_NOSE.union(SEC_PLATE)
CAVITY = Point(0, 0).buffer(R, 256).union(box(-R, -80, R, 0))     # socket cavity: sphere above the widest part, straight below
WALL_Y0 = -14.0; WALL_X0 = 22.0
# ball + mount
NECK_R = 13.0; COLLAR = (-50.0, -42.0); PLATF = (-69.0, -50.0)
BALLSET = Point(0, 0).buffer(R, 256).union(box(-NECK_R, -50, NECK_R, -18)).union(box(-20, COLLAR[0], 20, COLLAR[1])).union(box(-60, PLATF[0], 45, PLATF[1]))
ball0 = Point(0, 0).buffer(R, 512)
_lo, _hi = 0.0, 20.0
for _ in range(60):
    _m = (_lo + _hi) / 2; (_lo, _hi) = (_m, _hi) if affinity.translate(CLAMP, 0, _m).distance(ball0) > 1e-7 else (_lo, _m)
JAM = _lo - 0.02                          # the coupler rises until the clamp meets the ball (jam height)
# ---------------- timeline ----------------
def ease(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)
def seg(t, a, b, v0, v1): return v0 if t <= a else (v1 if t >= b else v0 + (v1 - v0) * ease((t - a) / (b - a)))
def bump(t, a, b, c, e):   # rise to PLAY (jam) a->b, hold, settle back c->e ; returns dy and a jolt flag
    if t < a or t >= e: return 0.0
    if t < b: u = (t - a) / (b - a); return JAM * min(1.0, u * u)
    if t < c: return JAM
    return JAM * (1 - ease((t - c) / (e - c)))
def state(t):   # -> dy, th (lever deg), s (clamp), pin (0 in .. 1 out), fade (near half alpha 1 = shown), shot
    if t < T['cutIn']:
        h = HOOK; dy = bump(t, h['b1A'], h['b1B'], h['b1C'], h['b1D']) + bump(t, h['b2A'], h['b2B'], h['b2C'], h['b2D'])
        return [dy, 0.0, 0.0, 0.0, 1.0, 0]
    fade = 1 - ease((t - T['fA']) / (T['fB'] - T['fA'])) if t < T['back'] else ease((t - T['back']) / (LOOP - 0.5 - T['back']))
    if t < T['s2']:
        pin = seg(t, T['poA'], T['poB'], 0, 1); th = seg(t, T['luA'], T['luB'], 0, TH_O)
        dy = seg(t, T['liA'], T['liB'], 0, 55) if t < T['loA'] else seg(t, T['loA'], T['loB'], 55, 0)
        return [dy, th, slide(th) if th > 0 else 0.0, pin, fade, 1]
    if t < T['s3']:
        th = seg(t, T['ldA'], T['ldB'], TH_O, 0); return [0.0, th, slide(th) if th > 0 else 0.0, 1.0, fade, 2]
    if t < T['s4']:
        dy = bump(t, T['b1A'], T['b1B'], T['b1C'], T['b1D']) + bump(t, T['b2A'], T['b2B'], T['b2C'], T['b2D']); return [dy, 0.0, 0.0, 1.0, fade, 3]
    if t < T['ans']:
        return [0.0, 0.0, 0.0, seg(t, T['piA'], T['piB'], 1, 0), fade, 4]
    return [0.0, 0.0, 0.0, 0.0, fade, 5]
# fix slide(0) == 0 exactly
S0 = slide(0.0); assert abs(S0) < 1e-6, S0
# ---------------- HARD GATE 5.2 checks ----------------
ball = Point(0, 0).buffer(R, 512)
neck = box(-NECK_R, -50, NECK_R, -math.sqrt(R * R - NECK_R ** 2) + 0.01)
def body_at(dy): return affinity.translate(SEC_BODY, 0, dy)
def clamp_at(s, dy): return affinity.translate(CLAMP, *(s * d + np.array([0, dy])))
def lever_at(th, dy): return affinity.translate(affinity.rotate(LEV_POLY, th, origin=tuple(Q)), 0, dy)
rows = []; worst = dict(clamp_ball=9e9, clamp_neck=9e9, clamp_body=9e9, cav_ball=9e9, lever_plate=9e9, link=0.0, sock_top=9e9)
inner_wall = affinity.translate(Polygon([(-RO - 5, YB), (-R, YB), (-R, 0)] + arc(R, 180, 0)[1:] + [(R, -0.0), (RO + 5, YB + 0.0), (RO + 5, TOP + 5), (-RO - 5, TOP + 5)]), 0, 0)
SOCK = box(-60, -80, 60, 80).difference(CAVITY).intersection(box(-RO, YB, RO, TOP + 1)).difference(box(0, YB, RO + 1, YS))   # socket walls (rear skirt open)
N = int(round(LOOP * FPS_K))
for i in range(N + 1):
    t = i / FPS_K; dy, th, s, pin, fade, shot = state(t); rows.append([round(t, 5), round(dy, 4), round(th, 4), round(s, 4), round(pin, 4), round(fade, 4), shot])
    cl = clamp_at(s, dy); sock = affinity.translate(SOCK, 0, dy)
    worst['clamp_ball'] = min(worst['clamp_ball'], cl.distance(ball) if not cl.intersects(ball) else -cl.intersection(ball).area)
    worst['clamp_neck'] = min(worst['clamp_neck'], cl.distance(neck))
    worst['clamp_body'] = min(worst['clamp_body'], cl.distance(sock) if not cl.intersects(sock) else -cl.intersection(sock).area)
    worst['cav_ball'] = min(worst['cav_ball'], -sock.intersection(ball).area if sock.intersects(ball) and sock.intersection(ball).area > 1e-3 else sock.distance(ball))
    lv = lever_at(th, dy); plate = affinity.translate(SEC_PLATE, 0, dy)
    worst['lever_plate'] = min(worst['lever_plate'], lv.distance(plate) if not lv.intersects(plate) else -lv.intersection(plate).area)
    K = K0 + s * d; C = crank(th); worst['link'] = max(worst['link'], abs(np.linalg.norm(K - C) - LINK))
# causes: the coupler only lifts more than PLAY while the clamp is open; the clamp only moves while the lever moves; pin out whenever the lever is up
for r in rows:
    t, dy, th, s, pin = r[:5]
    if dy > PLAY + 1e-6: assert s > S_O - 0.01, ('lifted with the clamp closed', t)
    if th > 1e-6: assert pin > 0.999, ('lever up with the pin in', t)
# with the clamp closed, find how far the coupler can rise before the clamp meets the ball (must be ~PLAY)
lo, hi = 0.0, 20.0
for _ in range(60):
    m = (lo + hi) / 2; (lo, hi) = (m, hi) if clamp_at(0, m).distance(ball) > 1e-7 else (lo, m)
RISE_MAX = lo
ok = worst['clamp_ball'] >= -1e-3 and worst['clamp_neck'] > 0.5 and worst['clamp_body'] >= -1e-3 and worst['cav_ball'] >= -1e-2 and worst['lever_plate'] > 0.3 and worst['link'] < 0.05 and abs(RISE_MAX - PLAY) < 0.05
# widths for the 'way out' bars: ball diameter vs the opening at the clamp's mid-contact height (front wall to clamp face), closed + at rest
yb = -20.0; xf = -R; xc = min(x for x, y in CLAMP.intersection(LineString([(-60, yb), (80, yb)]).buffer(0.01)).exterior.coords)
G = dict(FPS_K=FPS_K, LOOP=LOOP, T=T, HOOK=HOOK, R=R, PLAY=PLAY, RO=RO, YS=YS, YB=YB, TOP=TOP, DOME_C=DOME_C, GAPH=GAPH, d=d.tolist(), n=n.tolist(),
         CLAMP=[list(p) for p in CLAMP.exterior.coords][:-1], EAR=[list(p) for p in EAR], CW=CW, K0=K0.tolist(), PEG=PEG.tolist(), Q=Q.tolist(), CR=CR, LINK=LINK, TH_O=TH_O, S_O=S_O,
         LEV=[list(p) for p in LEV], PIN_HOLE=PIN_HOLE, UPPER=[list(p) for p in UPPER], SKIRT=[list(p) for p in SKIRT],
         SEC_BODY=[[list(p) for p in g.exterior.coords][:-1] for g in (SEC_BODY.geoms if hasattr(SEC_BODY, 'geoms') else [SEC_BODY])],
         PLATE=[PLATE_X0, PLATE_X1, PLATE_Y0], SLOT=list(SLOT), WALL_Y0=WALL_Y0, WALL_X0=WALL_X0, NECK_R=NECK_R, COLLAR=list(COLLAR), PLATF=list(PLATF),
         JAM=JAM, CREF=dict(tip=tip.tolist(), low=low.tolist(), mid=list(face[12]), backT=(tip + CL_LEN * d).tolist(), backB=(low + CL_LEN * d).tolist(), body=(0.5 * (tip + low) + 18 * d).tolist()), WAY=dict(y=yb, xf=xf, xc=xc, width=xc - xf), RISE_MAX=RISE_MAX)
json.dump(G, open('geom.json', 'w')); json.dump(rows, open('kin.json', 'w'))
print('TH_O %.2f deg, S_O %.2f mm, link %.2f, rise max %.3f (play %.1f), way out %.1f mm vs ball %.1f mm' % (TH_O, S_O, LINK, RISE_MAX, PLAY, xc - xf, 2 * R))
print({k: round(v, 3) for k, v in worst.items()}); print('KIN', 'PASS' if ok else 'FAIL')

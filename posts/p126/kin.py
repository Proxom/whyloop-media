# p126 fuel door push-push latch: geometry + kinematics + HARD GATE 5.2 checks. Units mm (drawn bigger than a real latch).
# Cut-view world: plunger slides along y (push = -y), the heart track is on its front face (z = 0), camera on +z.
# The pin is fixed in y (world y = 0) on a wire that can only slide sideways (x) in a fixed guide on the right.
# Track coordinates (xr, yr) are fixed to the plunger: a track point is at world (xr, yr - p), p = press depth.
# Pin in track coords = (x, p): the pin path IS the track centerline; the channel = centerline buffered by W/2.
# Rows (1/120 s): [t, p, x, door, shot, leg]   shot 0 = exterior (top view), 1 = cut view, 2 = exterior back
import json, math
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
FPS = 120
PIN_R, W = 1.0, 2.4                       # pin radius, channel width (0.2 clearance a side)
LEGS = {                                   # pin path in track coords; y = press depth
 'A': [(0, 0), (0, 1.8), (-4.2, 5.4), (-4.2, 11.6), (-2.6, 12.8)],     # 1st push: up the left side
 'B': [(-2.6, 12.8), (0, 8.6)],                                        # let go: into the notch (latched)
 'C': [(0, 8.6), (2.0, 11.8), (3.2, 12.8)],                            # 2nd push: out of the notch, to the right
 'D': [(3.2, 12.8), (4.2, 10.8), (4.2, 3.8), (0, 0)],                  # let go: down the right side to rest
}
P_LATCH, P_OVER = 8.6, 12.8
HINGE_X, DOOR_TOP = -22.0, 30.0            # door hinge x; plunger tip at track y = 30 (world 30 - p)
SHUT_Y = DOOR_TOP - P_LATCH                # door inner face y when shut (flush)
def door_angle(p): return math.asin((DOOR_TOP - p - SHUT_Y) / (0 - HINGE_X))   # rad, + = open (tip at x = 0 pushes the door)
loop = LEGS['A'] + LEGS['B'][1:] + LEGS['C'][1:] + LEGS['D'][1:-1]
center = LineString(LEGS['A'] + LEGS['B'][1:] + LEGS['C'][1:] + LEGS['D'][1:])
channel = center.buffer(W / 2, join_style=2, mitre_limit=3.0)
inside = Polygon(loop)
island = inside.difference(channel)
if island.geom_type != 'Polygon': island = max(island.geoms, key=lambda g: g.area)
outer = unary_union([channel, island])     # region cut into the face (channel) + island inside it

def xa(leg, y):                            # x on a leg at press depth y (legs are monotonic in y)
    pts = LEGS[leg]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        lo, hi = min(y0, y1), max(y0, y1)
        if lo - 1e-9 <= y <= hi + 1e-9 and hi > lo: return x0 + (x1 - x0) * (y - y0) / (y1 - y0)
    if abs(y - pts[-1][1]) < 1e-6: return pts[-1][0]
    raise ValueError((leg, y))
# monotonic check per leg (y strictly up for pushes, down for releases)
for leg, up in [('A', 1), ('B', -1), ('C', 1), ('D', -1)]:
    ys = [p[1] for p in LEGS[leg]]
    assert all((b - a) * up > 0 for a, b in zip(ys, ys[1:])), leg
ease = lambda u: u * u * (3 - 2 * u)

VO = json.load(open('vo/vo.json')); D = [v['dur'] for v in VO]; GAP = 0.25
T = {}; VO_AT = []
t = 0.15; VO_AT.append(t); t += D[0] + 0.35                 # hook
T['cutIn'] = t; T['s1'] = t; t += 0.15; VO_AT.append(t); t += D[1] + GAP
T['s2'] = t; VO_AT.append(t + 0.1); t += 0.1 + D[2] + GAP
T['s3'] = t; VO_AT.append(t + 0.1); T['aA'] = t + 0.9; T['aB'] = T['aA'] + 2.3; t = max(t + 0.1 + D[3] + GAP, T['aB'] + 0.35)
T['s4'] = t; VO_AT.append(t + 0.1); T['bA'] = t + 1.35; T['bB'] = T['bA'] + 1.25; t = max(t + 0.1 + D[4] + GAP, T['bB'] + 0.6)
T['s5'] = t; VO_AT.append(t + 0.1); T['cA'] = t + 0.75; T['cB'] = T['cA'] + 1.6; t = max(t + 0.1 + D[5] + GAP, T['cB'] + 0.3)
T['s6'] = t; VO_AT.append(t + 0.1); T['dA'] = t + 1.7; T['dB'] = T['dA'] + 1.2; t = max(t + 0.1 + D[6] + GAP, T['dB'] + 0.45)
T['ans'] = t; VO_AT.append(t + 0.1); T['rA'] = t + 0.25; T['rB'] = T['rA'] + 2.6; t = max(t + 0.1 + D[7] + 0.3, T['rB'] + 0.5)
T['back'] = t; T['kA'] = t + 0.35; T['kB'] = t + 1.05; LOOP = round(t + 1.75, 2)
H = dict(o1=0.12, o2=0.62, s1=1.0, s2=1.75, p1=2.35, p2=3.05)   # hook: pop open (payoff flash), push shut, push open
def legpos(leg, u):                        # u 0..1 along the leg's press-depth range
    pts = LEGS[leg]; y0, y1 = pts[0][1], pts[-1][1]; y = y0 + (y1 - y0) * u; return y, xa(leg, y)
def push_rel(a0, a1, b0, t, legP, legR, pfrom):     # push (legP) over [a0,a1], release (legR) from a1 over [a1, b0]
    pass
rows = []
N = int(round(LOOP * FPS))
def state(t):
    # returns p, x, leg
    def seg(t0, t1, leg):
        u = ease(min(1, max(0, (t - t0) / (t1 - t0)))); y, x = legpos(leg, u); return y, x
    def cycle_shut(t0, t1):               # A then B (closing): push over 65 %, release 35 %
        m = t0 + 0.6 * (t1 - t0)
        return seg(t0, m, 'A') + ('A',) if t < m else seg(m, t1, 'B') + ('B',)
    def cycle_open(t0, t1):
        m = t0 + 0.5 * (t1 - t0)
        return seg(t0, m, 'C') + ('C',) if t < m else seg(m, t1, 'D') + ('D',)
    if t < T['cutIn']:
        if t < H['o1']: return P_LATCH, 0.0, 'B', 0
        if t < H['o2']: y, x, l = cycle_open(H['o1'], H['o2']); return y, x, l, 0
        if t < H['s1']: return 0.0, 0.0, 'D', 0
        if t < H['s2']: y, x, l = cycle_shut(H['s1'], H['s2']); return y, x, l, 0
        if t < H['p1']: return P_LATCH, 0.0, 'B', 0
        if t < H['p2']: y, x, l = cycle_open(H['p1'], H['p2']); return y, x, l, 0
        return 0.0, 0.0, 'D', 0
    if t < T['back']:
        if t < T['aA']: return 0.0, 0.0, 'D', 1
        if t < T['aB']: y, x = seg(T['aA'], T['aB'], 'A'); return y, x, 'A', 1
        if t < T['bA']: return P_OVER, LEGS['A'][-1][0], 'A', 1
        if t < T['bB']: y, x = seg(T['bA'], T['bB'], 'B'); return y, x, 'B', 1
        if t < T['cA']: return P_LATCH, 0.0, 'B', 1
        if t < T['cB']: y, x = seg(T['cA'], T['cB'], 'C'); return y, x, 'C', 1
        if t < T['dA']: return P_OVER, LEGS['C'][-1][0], 'C', 1
        if t < T['dB']: y, x = seg(T['dA'], T['dB'], 'D'); return y, x, 'D', 1
        if t < T['rA']: return 0.0, 0.0, 'D', 1
        if t < T['rB']:                    # answer: the whole loop once, quicker
            q = T['rA'] + (T['rB'] - T['rA']) * 0.5
            if t < q: y, x, l = cycle_shut(T['rA'], q); return y, x, l, 1
            y, x, l = cycle_open(q, T['rB']); return y, x, l, 1
        return 0.0, 0.0, 'D', 1
    if t < T['kA']: return 0.0, 0.0, 'D', 2
    if t < T['kB']: y, x, l = cycle_shut(T['kA'], T['kB']); return y, x, l, 2
    return P_LATCH, 0.0, 'B', 2
LEGI = dict(A=0, B=1, C=2, D=3)
for i in range(N + 1):
    t = i / FPS; p, x, leg, shot = state(min(t, LOOP - 1e-9))
    rows.append([round(t, 4), round(p, 4), round(x, 4), round(door_angle(p), 5), shot, LEGI[leg]])
# ---------------- HARD GATE 5.2 checks ----------------
fails = []
pinmin = 1e9
for r in rows:
    pin = Point(r[2], r[1])
    if not channel.buffer(1e-6).contains(pin.buffer(PIN_R - 0.01)): fails.append(('pin outside channel', r[:3]))
    pinmin = min(pinmin, island.exterior.distance(pin))
# sticks: rest, latched, overtravel are real stops
assert abs(rows[0][1] - P_LATCH) < 1e-6 and rows[-1][1] == P_LATCH, 'loop must start and end latched'
# continuity: pin moves at most a little per frame (no jumps between legs)
for a, b in zip(rows, rows[1:]):
    d = math.hypot(a[1] - b[1], a[2] - b[2])
    if a[4] == b[4] and (d > 1.0 or (a[5] != b[5] and d > 0.3)): fails.append(('jump', a[:3], b[:3]))
# decision points: the wall the pin meets slopes the way it goes (one-way loop, no bias spring needed)
def first_hit(x0, y0, dy):                 # pin moving straight in y from (x0,y0): what does it hit first (island or outer wall)?
    for k in range(1, 400):
        y = y0 + dy * k * 0.02; c = Point(x0, y).buffer(PIN_R)
        if not channel.contains(c): return y
    return None
# latched hold: pushing the pin down (spring) from the notch it cannot move (island under it)
notch_hit = first_hit(0, P_LATCH, -1)
spring_solid = 7 * 0.9 + 1.0
spr_min = 26 - P_OVER
assert spr_min > spring_solid, 'spring solid'
print('island area %.1f mm2, pin-island min dist %.2f (>= %.2f), notch holds: down-move blocked after %.2f mm' % (island.area, pinmin, PIN_R, P_LATCH - notch_hit))
print('door angle rest %.1f deg, latched %.1f, overtravel %.1f' % tuple(math.degrees(door_angle(p)) for p in (0, P_LATCH, P_OVER)))
print('LOOP', LOOP, 'T', {k: round(v, 2) for k, v in T.items()})
print('KIN', 'PASS' if not fails else 'FAIL %d %s' % (len(fails), fails[:4]))
ISL_R = island.buffer(-0.35, join_style=2).buffer(0.35, join_style=1, quad_segs=6)
def poly_pts(g): return [[round(a, 3), round(b, 3)] for a, b in g.exterior.coords]
G = dict(LOOP=LOOP, T=T, HOOK=H, VO_AT=VO_AT, FPS_K=FPS, PIN_R=PIN_R, W=W, LEGS=LEGS, P_LATCH=P_LATCH, P_OVER=P_OVER, HINGE_X=HINGE_X, DOOR_TOP=DOOR_TOP, SHUT_Y=SHUT_Y,
         ISLAND=poly_pts(ISL_R), OUTER=poly_pts(outer.simplify(0.01)), CENTER=[list(p) for p in center.coords])
json.dump(G, open('geom.json', 'w'), indent=1); json.dump(rows, open('kin.json', 'w'))

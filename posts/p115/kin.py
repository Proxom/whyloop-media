# p115 safety pin "WHY DOESN'T IT / POP OPEN?" kinematics + HARD GATE 5.2 checks. Units mm, s.
# Pin-local coords: the pin lies flat on fabric. x along the pin (coil at x=0, clasp hood at x 31..38.5), y = in the pin plane (pin arm above the clasp arm, "up" on screen),
# z = up off the fabric (toward the camera). The coil is a torsion spring: it always pushes the pin arm toward +y (open, rest tip y = 15).
# The hood (cross-section in y-z, constant for x 31..38.5): base plate, roof wall at +y, bottom wall around the clasp arm, a lip on top (z 1.0..1.3) over y 0.4..2.8.
# Closing: push the tip down (-y) below the lip edge, tuck it in (-z), let go: the spring pushes it up (+y) until it rests on the roof, under the lip.
# Rows: [t, yt (tip y), zt (tip z), shot, push (1 = a finger pushes the arm down / tucks / lifts), jolt]
import json, math
from shapely.geometry import Point, box
FPS_K = 120
VO = [d['dur'] for d in json.load(open('vo/vo.json'))]
T = dict(vo0=0.15, cutIn=2.2, s1=2.4, vo1=2.55, p1A=3.1, p1B=3.6, r1=4.35, s2=5.6, vo2=5.75, p2A=6.0, p2B=6.8, tkA=7.6, tkB=8.3, s3=9.0, vo3=9.15, relA=10.05, relB=10.2,
         s4=11.9, vo4=12.05, tug1=13.2, tug2=13.9, tug3=14.6, ans=16.9, vo5=17.05, oA=18.55, oB=18.95, lfA=19.05, lfB=19.45, orA=19.75, orB=20.0)
LOOP = 22.0
starts = [T['vo0'], T['vo1'], T['vo2'], T['vo3'], T['vo4'], T['vo5']]; nxt = [T['cutIn'], T['s2'], T['s3'], T['s4'], T['ans'], LOOP - 0.8]
for i in range(6): assert starts[i] + VO[i] < nxt[i], ('VO overlap', i, round(starts[i] + VO[i], 2), nxt[i])
G = dict(R=0.45, COIL_R=1.9, COIL_TURNS=1.5, L=36.2, C0=[0, 1.9, 0.45], ARM_Y=-1.9, ARM_Z=-0.45, HX=[31.0, 38.5],
         ROOF=[2.5, 2.8, -1.2, 1.3], LIP=[0.4, 2.8, 1.0, 1.3], BOT=[-2.8, -2.5, -1.2, 0.4], BASE=[-2.8, 2.8, -1.2, -0.9], END=[38.2, 38.5],
         Y_OPEN=15.0, Y_LOW=-0.6, Y_LATCH=2.05, Z_UP=2.2, Z_IN=0.1, FAB=-1.25)
R = G['R']; Y_OPEN, Y_LOW, Y_LATCH, Z_UP, Z_IN = G['Y_OPEN'], G['Y_LOW'], G['Y_LATCH'], G['Z_UP'], G['Z_IN']
def ease(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)
def seg(t, a, b, v0, v1): return v0 if t <= a else (v1 if t >= b else v0 + (v1 - v0) * ease((t - a) / (b - a)))
def snap(t, a, b, v0, v1, over=0.0):   # spring release: fast, slight overshoot then settle (only used where nothing blocks the overshoot)
    if t <= a: return v0
    u = (t - a) / (b - a)
    if u < 1: return v0 + (v1 - v0) * (u * u)          # accelerating, like a spring letting go
    return v1 + over * math.sin((t - b) * 2 * math.pi * 5) * math.exp(-(t - b) / 0.08)
def jolt(t, a, g=0.35): return g * math.sin((t - a) * 2 * math.pi * 14) * math.exp(-(t - a) / 0.08) if a <= t < a + 0.35 else 0.0
HOOK = dict(pA=0.25, pB=0.55, tA=0.6, tB=0.78, rA=0.85, rB=0.95, tug=1.45)
def state(t):
    if t < T['cutIn']:   # hook: open pin -> pushed down, tucked, released: it clicks into the hood; then a tug: held
        h = HOOK
        if t < h['tA']: y, z, p = seg(t, h['pA'], h['pB'], Y_OPEN, Y_LOW), Z_UP, (1 if h['pA'] - 0.1 <= t else 0)
        elif t < h['rA']: y, z, p = Y_LOW, seg(t, h['tA'], h['tB'], Z_UP, Z_IN), 1
        else: y, z, p = snap(t, h['rA'], h['rB'], Y_LOW, Y_LATCH), Z_IN, 0
        return y, z, 0, p, jolt(t, h['rB'], 0.25) + jolt(t, h['tug'])
    if t < T['s2']:      # step 1: the coil is a spring: push down a bit, let go, it springs back up
        if t < T['r1']: return seg(t, T['p1A'], T['p1B'], Y_OPEN, 6.0), Z_UP, 1, (1 if T['p1A'] - 0.2 <= t else 0), 0.0
        return snap(t, T['r1'], T['r1'] + 0.16, 6.0, Y_OPEN, 0.6), Z_UP, 1, 0, 0.0
    if t < T['relA']:    # step 2: push the point down below the lip edge, then tuck it in under the lip
        if t < T['tkA']: return seg(t, T['p2A'], T['p2B'], Y_OPEN, Y_LOW), Z_UP, 2, (1 if t >= T['p2A'] - 0.2 else 0), 0.0
        return Y_LOW, seg(t, T['tkA'], T['tkB'], Z_UP, Z_IN), 2, 1, 0.0
    if t < T['ans']:     # step 3/4: let go -> the spring pushes it up onto the roof (stops dead); tugs only jolt the pin
        y = snap(t, T['relA'], T['relB'], Y_LOW, Y_LATCH)
        return y, Z_IN, 2 if t < T['s4'] else 3, 0, jolt(t, T['relB'], 0.25) + jolt(t, T['tug1']) + jolt(t, T['tug2']) + jolt(t, T['tug3'])
    # answer: to open: push down first, lift it out, the spring throws it open
    if t < T['lfA']: return seg(t, T['oA'], T['oB'], Y_LATCH, Y_LOW), Z_IN, 4, (1 if t >= T['oA'] - 0.2 else 0), 0.0
    if t < T['orA']: return Y_LOW, seg(t, T['lfA'], T['lfB'], Z_IN, Z_UP), 4, 1, 0.0
    return snap(t, T['orA'], T['orB'], Y_LOW, Y_OPEN, 0.6), Z_UP, 4, 0, 0.0
rows = []
for i in range(int(LOOP * FPS_K) + 2):
    t = i / FPS_K; y, z, shot, p, j = state(t); rows.append([round(t, 5), y, z, shot, p, j])
# ---- HARD GATE 5.2 checks: the pin wire never passes through the hood walls or the clasp arm (cross-section y-z, wire sampled over x 31..tip) ----
C0 = G['C0']; L = G['L']
walls = [box(a[0], a[2], a[1], a[3]) for a in (G['ROOF'], G['LIP'], G['BOT'], G['BASE'])]
arm = Point(G['ARM_Y'], G['ARM_Z']).buffer(R)
def tipx(y, z): return math.sqrt(L * L - (y - C0[1]) ** 2 - (z - C0[2]) ** 2)
mind = 9
for t, y, z, shot, p, j in rows:
    xt = tipx(y, z); assert xt < G['END'][0] - 0.3, ('tip hits the end wall', t)
    for k in range(11):   # wire points from x = 31 to the tip
        x = G['HX'][0] + (xt - G['HX'][0]) * k / 10; u = x / xt; wy = C0[1] + (y - C0[1]) * u; wz = C0[2] + (z - C0[2]) * u
        c = Point(wy, wz).buffer(R - 1e-3)
        for w in walls + [arm]:
            assert not c.intersects(w), ('wire through the hood', t, round(x, 2), round(wy, 2), round(wz, 2))
            mind = min(mind, Point(wy, wz).distance(w) - R)
    assert z - R > G['FAB'], 'tip into the fabric'
# latched: the tip rests on the roof (contact) and the lip is directly above it (it cannot lift out), and below the lip edge it can
assert abs((Y_LATCH + R) - G['ROOF'][0]) < 1e-9 and Z_IN + R < G['LIP'][2] and Y_LATCH - R > G['LIP'][0]
assert Y_LOW + R < G['LIP'][0], 'pushed-down tip must clear the lip edge'
# nothing moves without a cause: the tip moves down (-y) or in/out (z) only while a finger pushes; it moves up (+y) only by the spring (no push)
for a, c in zip(rows, rows[1:]):
    if c[3] != a[3]: continue
    if c[1] < a[1] - 1e-9 and not (c[1] > Y_OPEN - 0.7): assert a[4] == 1 and c[4] == 1, ('moved down without a push', c[0])
    if abs(c[2] - a[2]) > 1e-9: assert a[4] == 1 and c[4] == 1, ('moved in/out without a push', c[0])
    if c[1] > a[1] + 1e-9: assert c[4] == 0 or c[0] > T['r1'], ('spring moved it up while pushed', c[0])
G.update(LOOP=LOOP, T=T, FPS_K=FPS_K, HOOK=HOOK)
json.dump(G, open('geom.json', 'w'), indent=1); json.dump([[round(v, 5) for v in r] for r in rows], open('kin.json', 'w'))
print('kin PASS: tip rest y %.1f, latched y %.2f on the roof, lip edge y %.1f, min wire clearance %.3f mm, loop end y %.1f' % (Y_OPEN, Y_LATCH, G['LIP'][0], mind, rows[-1][1]))

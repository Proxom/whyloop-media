# p121 click torque wrench: geometry + kinematics + HARD GATE 5.2 checks (shapely). Units mm, wrench plane xy.
# Head frame: head centre (bolt axis) at the origin, wrench axis +x. Tube frame = head frame rotated by +c about the pivot P.
# Rows (1/120 s): [t, psi, c, bx, by, bth, pdx, fdx, grip, fade, F, shot]
import json, math
from shapely.geometry import Polygon, LineString, box
from shapely import affinity
FPS = 120
G = dict(FPS_K=FPS, HEAD_R=22, P=[50, 0], ARM=[14, 106, 5.0], RI=10.5, RO=13.0, MOUTH=34, TUBE_END=452,
         BLK=[10.0, 9.0], PL=[9.8, 30.0], SP_R=8.0, SP_WIRE=1.7, FOL=8.0, SCREW=[6.0, 120.0], GRIP=[300, 440, 15.5], PIN_R=3.2)
VO = json.load(open('vo/vo.json')); D = [v['dur'] for v in VO]
T = dict(vo0=0.85, cutIn=2.9, s1=2.9, vo1=3.3, s2=8.2, vo2=8.4, s3=16.1, vo3=16.25)
T['fA'] = 8.7; T['fB'] = T['vo2'] + D[2] - 0.2           # force ramps during VO2
T['tipA'] = T['vo3'] + 2.16; T['hit'] = T['vo3'] + 4.85; T['click'] = T['vo3'] + 5.02
T['relA'] = T['hit'] + 1.1; T['relB'] = T['relA'] + 0.45
T['s4'] = T['relB'] + 0.2; T['vo4'] = T['s4'] + 0.2; T['twA'] = T['vo4'] + 0.2; T['twB'] = T['vo4'] + D[4] - 0.3
T['ans'] = T['vo4'] + D[4] + 0.25; T['vo5'] = T['ans'] + 0.25; T['back'] = T['ans'] + 2.7
LOOP = round(T['back'] + 1.7, 2)
H = dict(pullB=0.55, snap=0.62, relA=1.9, relB=2.25)
P = G['P']; A0, A1, AW = G['ARM']; RI = G['RI']; LB, WB = G['BLK']
arm0 = box(A0, -AW, A1, AW)                      # head frame (the arm never moves in the head frame)
def to_tube(geom, c):                            # head frame -> tube frame (tube turned +c about P => arm turned -c in the tube frame)
    return affinity.rotate(geom, -c, origin=(P[0], P[1]))
wallL = LineString([(G['MOUTH'], -RI), (300, -RI)]); wallU = LineString([(G['MOUTH'], RI), (300, RI)])
def block_pose(c):
    arm = to_tube(arm0, c)
    ax, ay = affinity.rotate(LineString([(A1, 0), (A1, 0.001)]), -c, origin=(P[0], P[1])).coords[0]
    th = math.degrees(math.asin(max(-0.99, min(0.99, -ay / LB))))
    def blk(dx):
        b = box(0, -WB / 2, LB, WB / 2); b = affinity.rotate(b, th, origin=(0, 0)); return affinity.translate(b, ax + dx - b.bounds[0] + 0.0, ay - (b.bounds[1] + b.bounds[3]) / 2 * 0 )
    # place the block so its arm-side extreme just touches the arm, centred so its plunger-side end sits on the axis
    b = box(0, -WB / 2, LB, WB / 2); b = affinity.rotate(b, th, origin=(LB, 0))   # rock about the plunger-side face centre
    b = affinity.translate(b, ax, 0)
    lo, hi = -6.0, 6.0
    for _ in range(50):
        m = (lo + hi) / 2; bb = affinity.translate(b, m, 0)
        if bb.intersection(arm).area > 1e-6 or bb.distance(arm) < 0.02: lo = m
        else: hi = m
    b = affinity.translate(b, hi, 0); cx, cy = b.centroid.coords[0]
    return b, arm, cx, cy, th, b.bounds[2]
# c_max: the arm's tail corner touches the tube wall
lo, hi = 0.0, 12.0
for _ in range(60):
    m = (lo + hi) / 2
    if to_tube(arm0, m).distance(wallL) > 0.03: lo = m
    else: hi = m
CMAX = round(lo, 3); G['CMAX'] = CMAX
_, _, BX0, BY0, _, PFACE0 = block_pose(0.0)
def ease(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)
def row(t):
    psi = 0.0; c = 0.0; F = 0.0; fdx = 0.0; grip = 0.0; fade = 1.0; shot = 0
    if t < T['cutIn']:
        psi = 11.0 * ease(t / H['pullB']) if t < H['snap'] else 11.0 * (1 - ease((t - H['relA']) / (H['relB'] - H['relA'])))
        if t >= H['snap']: c = CMAX * (1 - ease((t - H['relA']) / (H['relB'] - H['relA']))) if t > H['relA'] else CMAX * min(1, (t - H['snap']) / 0.07) ** 2
        F = 1.0 if H['pullB'] * 0.5 < t < H['relA'] else 0.0
    elif t < T['back']:
        shot = 1; fade = 1 - ease((t - T['cutIn']) / 0.7)
        if t >= T['fA']: F = 0.85 * ease((t - T['fA']) / (T['fB'] - T['fA']))
        if t >= T['s3']: F = 0.85 + 0.15 * ease((t - T['s3'] - 0.2) / (T['tipA'] - T['s3'] - 0.2))
        if T['tipA'] <= t: c = CMAX * min(1, ((t - T['tipA']) / (T['hit'] - T['tipA']))) ** 2.2
        if t >= T['relA']: c = CMAX * (1 - ease((t - T['relA']) / (T['relB'] - T['relA']))); F = 1 - ease((t - T['relA']) / (T['relB'] - T['relA']))
        if t >= T['twA']: u = ease((t - T['twA']) / (T['twB'] - T['twA'])); fdx = -14.0 * u; grip = 540 * u
    else:
        shot = 2
    b, arm, cx, cy, th, pf = block_pose(c)
    return [round(t, 4), round(psi, 4), round(c, 4), round(cx, 4), round(cy, 4), round(th, 4), round(pf - PFACE0, 4), round(fdx, 3), round(grip, 2), round(fade, 4), round(F, 4), shot]
N = int(round(LOOP * FPS)); rows = [row(i / FPS) for i in range(N + 1)]
# ---------- checks ----------
bad = []; minwall = 9; minblkwall = 9; maxpen = 0
for r in rows:
    c = r[2]; b, arm, cx, cy, th, pf = block_pose(c)
    dw = arm.distance(wallL); minwall = min(minwall, dw)
    if arm.intersects(wallL) and arm.intersection(box(0, -50, 400, -RI)).area > 0.01: bad.append(('arm in wall', r[0]))
    bw = min(b.distance(wallL), b.distance(wallU)); minblkwall = min(minblkwall, bw)
    pen = b.intersection(arm).area; maxpen = max(maxpen, pen)
    if pen > 0.02: bad.append(('block in arm', r[0], pen))
    pl = box(pf + 0.02, -G['PL'][0], pf + G['PL'][1], G['PL'][0])
    if b.intersection(pl).area > 0.02: bad.append(('block in plunger', r[0]))
# causes: the arm moves only with F >= 1 (pull beats spring) or while it springs back
for r in rows:
    if r[2] > 1e-3 and r[10] < 0.999 and not (r[0] >= T['relA'] or H['relA'] <= r[0] < T['cutIn']): bad.append(('arm moves without cause', r[0]))
assert rows[0][1:3] == rows[-1][1:3] and rows[0][7] == 0, 'loop'
print('CMAX', CMAX, 'min arm-wall', round(minwall, 3), 'min block-wall', round(minblkwall, 2), 'max block/arm overlap', round(maxpen, 4), 'plunger back max', max(r[6] for r in rows))
print('LOOP', LOOP, {k: round(v, 2) for k, v in T.items()}); print('FAIL' if bad else 'kin PASS', bad[:5])
G.update(LOOP=LOOP, T={k: round(v, 3) for k, v in T.items()}, HOOK=H, BX0=BX0, BY0=BY0, PFACE0=PFACE0, VO_AT=[T[f'vo{i}'] for i in range(6)])
json.dump(G, open('geom.json', 'w'), indent=1); json.dump(rows, open('kin.json', 'w'))

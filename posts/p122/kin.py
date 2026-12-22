# p122 railroad knuckle coupler (Janney / AAR type E, simplified): geometry + kinematics + HARD GATE 5.2 check.
# Top view 2D (x = coupler A's pulling face direction, y = sideways), mm; heights z separate. Coupler B = A turned 180 deg about (XC, 0), then shifted +u along x.
# Principle (Trains Magazine "Couplers"; Wikipedia "Janney coupler"; US 4,363,414): pushed together, the mating coupler swings the open knuckle shut on its pin;
# the lock, which rested on the knuckle's tail while the knuckle was open, drops by gravity behind the tail; under pull the knuckle tries to open but the tail hits the lock;
# the cut lever lifts the lock and the knuckle can swing open again.
import json, math
from shapely.geometry import Polygon, Point, box
from shapely.affinity import rotate, translate
from shapely.ops import unary_union

R1 = lambda g, r=6: g.buffer(-r, join_style=1).buffer(r, join_style=1)
P = (4.0, -96.0)                      # knuckle pin
XC = 47.0                              # B = A rotated 180 deg about (XC, 0)
TH_O = 48.0                            # open angle (deg, knuckle turns clockwise to open)
HUB_R = 26.0
# knuckle (closed, theta = 0): hub + body + finger (z -42..42); tail (z -42..-6)
HEEL = R1(box(-6, -80, 6, 0), 5)                    # heel: in the head when closed, swings into the throat when open (the incoming knuckle pushes it)
K_MAIN = unary_union([R1(Polygon([(-2, -110), (86, -110), (86, 34), (56, 34), (66, -40), (4, -40)])), Point(P).buffer(HUB_R, 48), HEEL])
TAIL_END = (-64.0, -64.0)
def bar(p, q, w):
    dx, dy = q[0] - p[0], q[1] - p[1]; L = math.hypot(dx, dy); nx, ny = -dy / L * w / 2, dx / L * w / 2
    return Polygon([(p[0] + nx, p[1] + ny), (q[0] + nx, q[1] + ny), (q[0] - nx, q[1] - ny), (p[0] - nx, p[1] - ny)])
K_TAIL = R1(unary_union([bar(P, TAIL_END, 30), Point(P).buffer(20, 32)]), 4)
Z = dict(head=60, wall=45, kn=42, tailTop=-6, lockH=70)
rotK = lambda g, th: rotate(g, th, origin=P)              # th in deg (negative = clockwise = opening)
def lock_fp(delta):
    c = rotate(Point(TAIL_END), -delta, origin=P); a = math.atan2(TAIL_END[1] - P[1], TAIL_END[0] - P[0]) - math.radians(delta)
    sq = box(-17, -17, 17, 17); sq = rotate(sq, math.degrees(a), origin=(0, 0)); return R1(translate(sq, c.x, c.y), 3)
# place the lock: closed tail clears it by 2.5 mm, open tail (theta = -TH_O) lies under it
delta = 0.0
while K_TAIL.distance(lock_fp(delta)) < 2.5: delta += 0.05
delta = max(delta, TH_O - 13.0)
LOCK = lock_fp(delta)
print('lock delta %.2f deg, gap closed %.2f, overlap open %.0f mm2' % (delta, K_TAIL.distance(LOCK), rotK(K_TAIL, -TH_O).intersection(LOCK).area))
# head (A): body behind the face x = 0, guard arm, lugs over the pin; walls (z -45..45) minus the knuckle cavity
HEAD_OUT = R1(unary_union([box(-210, -125, 0, 150), box(-1, 112, 40, 150), Point(P).buffer(36, 48), box(-10, -125, 22, -60)]), 8)
SWEEP = unary_union([rotK(unary_union([K_MAIN, K_TAIL]), -TH_O * i / 60) for i in range(61)]).buffer(3, join_style=1)
CAV = unary_union([SWEEP, LOCK.buffer(2.0, join_style=2)])
WALLS = HEAD_OUT.difference(CAV)
WALLS = max(WALLS.geoms, key=lambda g: g.area) if WALLS.geom_type == 'MultiPolygon' else WALLS
SHANK = box(-430, -55, -200, 55)
def toB(g, u): return translate(rotate(g, 180, origin=(XC, 0)), u, 0)
B_STATIC = lambda u: unary_union([toB(WALLS, u), toB(K_MAIN, u), toB(Point(P).buffer(36, 48), u)])   # B knuckle closed, B lock down
A_STATIC = unary_union([WALLS])
CL = 0.4
def ok(th, u): return rotK(K_MAIN, th).distance(B_STATIC(u)) >= CL
# coupling: A open, B comes in; the knuckle turns shut only as far as B pushes it (bisection, monotone)
def close_curve(u_hi, n=12800):
    rows = []; th = -TH_O
    for i in range(n + 1):
        u = u_hi * (1 - i / n)
        while not ok(th, u):
            th += 0.01
            assert th <= 0.0 + 1e-9, 'jam while closing at u=%.2f' % u
        rows.append((u, th))
    return rows
CC = close_curve(320.0)
u_touch = next(u for u, th in CC if th > -TH_O + 1e-6)
drop_th = None
for th10 in range(0, -int(TH_O * 100), -1):
    th = th10 / 100
    if rotK(K_TAIL, th).intersection(LOCK).area > 0: drop_th = th; break
u_drop = next(u for u, th in CC if th >= drop_th + 0.01)
print('B touches at u=%.1f; tail leaves the lock at theta=%.2f (u=%.2f); closed at u=0 theta=%.3f' % (u_touch, drop_th, u_drop, CC[-1][1]))
assert abs(CC[-1][1]) < 1.5, 'not closed'
th_of_u = lambda u: next(th for uu, th in reversed(CC) if uu >= u - 1e-9) if u < 320 else -TH_O
import bisect
_CU = [r[0] for r in reversed(CC)]; _CT = [r[1] for r in reversed(CC)]
def thU(u):                                         # solved angle at the nearest sampled u (du = 0.025 mm)
    if u >= 320: return -TH_O
    i = bisect.bisect_left(_CU, u); i = min(len(_CU) - 1, i)
    if i > 0 and abs(_CU[i - 1] - u) < abs(_CU[i] - u): i -= 1
    return _CT[i]
# pull (tension) and separation: B moves +x; where its finger drags A's finger, A's knuckle turns open just enough (stepping);
# with the lock down the knuckle stops when the tail meets the lock (then B stops too).
TH_C = CC[-1][1]
def drag(u0, th0, u1, lock_down, n=2000):
    rows = []; th = th0
    for i in range(n + 1):
        u = u0 + (u1 - u0) * i / n
        while not ok(th, u):
            if lock_down and rotK(K_TAIL, th - 0.01).distance(LOCK) < 0.3: return rows, True
            th -= 0.01
            assert th >= -TH_O - 1e-9, 'jam while opening at u=%.2f' % u
        rows.append((u, th))
    return rows, False
PC, blocked = drag(0.0, TH_C, 80.0, True)
assert blocked, 'pull did not reach the lock'
u_slack = next(u for u, th in PC if th < TH_C - 1e-6); u_stop, th_stop = PC[-1]
print('pull: slack u=%.2f, tail meets the lock at theta=%.2f, u=%.2f' % (u_slack, th_stop, u_stop))
def u_catch(th):                                    # u along the pull curve for a knuckle angle
    for uu, tt in PC:
        if tt <= th + 1e-9: return uu
    return u_stop
OC, _ = drag(u_stop, th_stop, 240.0, False)
th_free = OC[-1][1]; u_free = next((u for u, th in OC if abs(th - th_free) < 1e-9), u_stop)
print('separation: knuckle dragged open to %.2f deg (B free at u~%.1f)' % (th_free, u_free))
def thO(u):
    for (u0, t0), (u1, t1) in zip(OC, OC[1:]):
        if u0 <= u <= u1: return t0 + (t1 - t0) * (u - u0) / (u1 - u0 + 1e-12)
    return OC[-1][1]
# ---------------- timeline (VO from vo/vo.json) ----------------
vo = json.load(open('vo/vo.json')); D = [d['dur'] for d in vo]
T = dict(vo0=0.25, cutIn=3.6, s1=3.6, vo1=3.8)
T['s2'] = round(T['vo1'] + D[1] + 0.25, 2); T['vo2'] = T['s2'] + 0.1
T['s3'] = round(T['vo2'] + D[2] + 0.3, 2); T['vo3'] = T['s3'] + 0.1
T['s4'] = round(T['vo3'] + D[3] + 0.3, 2); T['vo4'] = T['s4'] + 0.1
T['ans'] = round(T['vo4'] + D[4] + 0.25, 2); T['vo5'] = T['ans'] + 0.15
T['back'] = round(T['vo5'] + D[4 + 1] + 0.3, 2); LOOP = round(T['back'] + 1.3, 2); T['LOOP'] = LOOP
# events
H = dict(u0=260.0, inA=0.0, hit=1.0)                 # hook: B rolls in from u0, closes and locks by 1.0 s
T.update(apA=T['s1'] + 0.35, apB=T['s1'] + 2.4, pushB=T['s2'] - 0.3)        # approach to contact, then push to just before the drop
T.update(finA=T['s2'] + 2.9, drop=None, finB=T['s2'] + 4.6)                 # last push in slow motion: the tail slides out, the lock drops
T.update(slA=T['s3'] + 0.6, slB=T['s3'] + 1.4, trA=T['s3'] + 1.7, hitP=T['s3'] + 3.1)
T.update(liA=T['s4'] + 0.5, liB=T['s4'] + 1.3, saA=T['s4'] + 1.6, saB=T['ans'] - 0.6, lwA=T['ans'] - 0.55, lwB=T['ans'] - 0.1)
T.update(reA=T['back'] - 0.1)
U_FAR = 330.0; U_NEAR = u_drop + 3.0
ez = lambda x: x * x * (3 - 2 * x)
cl = lambda x: max(0.0, min(1.0, x))
def lerp(a, b, x): return a + (b - a) * x
LOCK_DOWN, LOCK_REST, LOCK_UP = -42.0, Z['tailTop'] + 1.0, Z['tailTop'] + 30.0
def state(t):
    # returns u, thA, shot ; lock height is simulated separately (gravity)
    if t < T['cutIn']:
        x = cl(t / H['hit']); u = lerp(H['u0'], 0.0, x ** 1.15); shot = 0
        return u, thU(u), 0, 0.0
    if t < T['s2']:
        a = cl((t - T['apA']) / (T['apB'] - T['apA'])); u1 = lerp(U_FAR, u_touch + 2, ez(a))
        b = cl((t - T['apB']) / (T['pushB'] - T['apB'])); u = lerp(u1, U_NEAR, ez(b)) if t > T['apB'] else u1
        return u, thU(u), 1, 0.0
    if t < T['s3']:
        b = cl((t - T['finA']) / (T['finB'] - T['finA'])); u = lerp(U_NEAR, 0.0, b * b * (3 - 2 * b) * 0.7 + 0.3 * b)
        return u, thU(u), 2, 0.0
    if t < T['s4']:
        a = cl((t - T['slA']) / (T['slB'] - T['slA'])); u = lerp(0.0, u_slack, ez(a)); th = TH_C; pull = ez(a)
        b = cl((t - T['trA']) / (T['hitP'] - T['trA']))
        if t > T['trA']:
            th = lerp(TH_C, th_stop, b * b); u = u_catch(th) if b < 1 else u_stop
        return u, th, 3, pull
    if t < T['ans']:
        a = cl((t - T['saA']) / (T['saB'] - T['saA'])); u = lerp(u_stop, U_FAR, a ** 1.6)
        th = thO(min(u, 240.0)) if u < 240 else th_free
        th2 = lerp(th_free, -TH_O, ez(cl((u - u_free) / 40.0))) if u > u_free else th   # the knuckle thrower finishes the swing
        return u, min(th, th2) if u > u_free else th, 4, 1.0 if t > T['saA'] else 0.0
    if t < T['back']:                                   # payoff: the coupling again, seen from above (knuckle shuts, lock drops)
        a = cl((t - T['ans'] - 0.15) / 1.4); u = lerp(U_FAR, 0.0, a ** 1.15)
        return u, thU(u), 5, 0.0
    a = cl((t - T['reA']) / (LOOP - T['reA'])); u = lerp(U_FAR, H['u0'], ez(a)); return u, -TH_O, 6, 0.0
FPS = 120; N = int(round(LOOP * FPS))
rows = []; zb = LOCK_REST; vz = 0.0; drop_t = []
for i in range(N + 1):
    t = i / FPS; u, th, shot, pull = state(t)
    tail = rotK(K_TAIL, th); under = tail.intersection(LOCK).area > 0.5
    lever = 0.0
    if T['liA'] <= t < T['lwB']: lever = ez(cl((t - T['liA']) / (T['liB'] - T['liA']))) * (1 - ez(cl((t - T['lwA']) / (T['lwB'] - T['lwA']))))
    if i == 0 or (shot != rows[-1][6]):        # hard cut: state jumps (lock rests on the tail when the knuckle is open)
        zb = LOCK_REST if under else LOCK_DOWN; vz = 0.0
    floor = LOCK_REST if under else LOCK_DOWN
    target = max(floor, lerp(floor, LOCK_UP, lever) if lever > 0 else floor)
    if lever > 0: zb = max(target, floor)
    else:
        if zb > floor + 1e-6:
            slow = 0.45 if shot == 2 else 1.0                     # step 2 is slow motion
            vz -= 9810 * slow * slow / FPS; zb += vz / FPS
            if zb <= floor: zb = floor; vz = 0.0; drop_t.append(round(t, 3))
        else: zb = floor; vz = 0.0
    fade = 1.0
    if shot in (1, 2, 3, 4, 5): fade = 0.0
    if shot == 1: fade = 1 - ez(cl((t - T['s1'] - 0.05) / 0.3))
    if shot == 6: fade = ez(cl((t - T['back']) / 0.6))
    rows.append([round(t, 4), round(u, 3), round(th, 3), round(zb, 2), round(lever, 3), round(fade, 3), shot, round(pull, 3)])
T['dropTimes'] = drop_t
print('lock lands at', drop_t)
# ---------------- HARD GATE 5.2 check over the whole loop ----------------
worst = dict(kB=1e9, kWall=1e9, BwallA=1e9, lockTail=1e9)
import sys
for r in rows:
    t, u, th, zb, lever, fade, shot, pull = r
    KA = rotK(K_MAIN, th); TA = rotK(K_TAIL, th)
    dk = KA.distance(B_STATIC(u))
    if dk < CL - 0.05 and 'kBt' not in worst: worst['kBt'] = (t, u, th, shot)
    worst['kB'] = min(worst['kB'], dk)
    worst['kWall'] = min(worst['kWall'], unary_union([KA, TA]).distance(WALLS))
    worst['BwallA'] = min(worst['BwallA'], toB(K_MAIN, u).distance(WALLS))
    worst['kLock'] = min(worst.get('kLock', 1e9), KA.distance(LOCK))
    if zb < Z['tailTop'] - 0.01: worst['lockTail'] = min(worst['lockTail'], TA.distance(LOCK))       # lock down: tail must stay clear
    # causes: knuckle moves only when pushed/dragged by B, or by the thrower once the lock is up
assert worst['kB'] >= CL - 0.05 and worst['kWall'] > 0.5 and worst['BwallA'] > 0.5 and worst['lockTail'] >= 0.25 and worst['kLock'] > 0.5, worst
# cause checks
prev = rows[0]
for r in rows[1:]:
    if r[6] == prev[6] and abs(r[2] - prev[2]) > 1e-6:
        moving_open = r[2] < prev[2]
        if moving_open: assert r[3] >= Z['tailTop'] - 0.01 or r[6] == 3, ('opens with lock down', r)
    prev = r
assert rows[-1][1] == rows[0][1] or abs(rows[-1][1] - H['u0']) < 1e-6
print('KIN PASS', worst)
poly = lambda g: [list(map(lambda v: round(v, 2), c)) for c in g.exterior.coords][:-1]
holes = lambda g: [[list(map(lambda v: round(v, 2), c)) for c in h.coords][:-1] for h in g.interiors]
G = dict(LOOP=LOOP, T=T, HOOK=H, FPS_K=FPS, P=P, XC=XC, TH_O=TH_O, Z=Z, HUB_R=HUB_R, TAIL_END=TAIL_END,
         K_MAIN=poly(K_MAIN), K_TAIL=poly(K_TAIL), LOCK=poly(LOCK), HEAD_OUT=poly(HEAD_OUT), WALLS=poly(WALLS), WALL_HOLES=holes(WALLS),
         SHANK=poly(SHANK), LOCKZ=dict(down=LOCK_DOWN, rest=LOCK_REST, up=LOCK_UP), u_slack=u_slack, u_stop=u_stop, th_stop=th_stop, u_drop=u_drop, drop_th=drop_th,
         lockC=[round(LOCK.centroid.x, 2), round(LOCK.centroid.y, 2)])
json.dump(G, open('geom.json', 'w')); json.dump(rows, open('kin.json', 'w'))
print('LOOP', LOOP, 'T', {k: (round(v, 2) if isinstance(v, float) else v) for k, v in T.items() if k != 'dropTimes'})

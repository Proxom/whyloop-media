# p114 bike kickstand "WHY DOESN'T IT / FALL DOWN?" kinematics + HARD GATE 5.2 checks. Units mm, s. Side view of the bike (x to the rear wheel, y up).
# Over-center spring: one end hooked on the bracket at A (fixed), the other on a tab of the leg at B (turns with the leg about the pivot P).
# The spring is always in tension and pulls B toward A. Its torque on the leg = (B-P) x F: it turns the leg toward whichever end stop it is nearer.
# Its pull line A-B passes ABOVE the pivot when the leg is up (torque up, leg held on the up stop) and BELOW it when the leg is down (torque down,
# leg held on the down stop). Spring length is longest exactly when the line passes through the pivot (dead center).
# Rows: [t, a_deg (leg angle from +x), bikeY (bump offset), push (1 = foot pushing), slow (1 = slow-motion)]
import json, math
FPS_K = 120
VO = [d['dur'] for d in json.load(open('vo/vo.json'))]
T = dict(vo0=0.1, hkA=0.3, hkB=0.85, hkC=1.07, cutIn=2.0, s1=2.05, camA=2.0, camB=3.0, vo1=2.6, bumps=[5.6, 6.2, 6.8], s2=7.4, vo2=7.7, pushA=8.0, pushB=12.6,
         vo3=12.75, s3=14.0, vo4=14.1, nudA=14.35, nudB=14.52, snapA=14.55, snapB=15.0, vo5=15.6, ans=18.6, vo6=18.75, upA=22.6, upB=23.15, upC=23.4)
LOOP = 24.2
starts = [T[f'vo{i}'] for i in range(7)]; nxt = starts[1:] + [LOOP - 0.5]
for i in range(7): assert starts[i] + VO[i] < nxt[i], ('VO overlap', i, round(starts[i] + VO[i], 2), nxt[i])
assert abs(T['vo4'] + 0.86 - T['snapB']) < 0.12, 'Snap! word must land on the contact'
P = (95.0, -22.0); L = 290.0; FOOT_R = 9.0; LEG_HW = 7.0
A_UP, A_DN = 4.0, -75.0
BB = (0.0, 0.0); RT = 330.0; GROUND = round(P[1] + L * math.sin(math.radians(A_DN)) - FOOT_R, 2); AXLE = (410.0, GROUND + RT)
RA, TH_A = 50.0, 160.0                    # spring anchor on the bracket
RB, DELTA = 38.0, 15.5                    # spring hook on the leg tab, DELTA from the leg axis
A = (P[0] + RA * math.cos(math.radians(TH_A)), P[1] + RA * math.sin(math.radians(TH_A)))
def Bpt(a): return (P[0] + RB * math.cos(math.radians(a + DELTA)), P[1] + RB * math.sin(math.radians(a + DELTA)))
def foot(a): return (P[0] + L * math.cos(math.radians(a)), P[1] + L * math.sin(math.radians(a)))
def slen(a): B = Bpt(a); return math.hypot(A[0] - B[0], A[1] - B[1])
def torque(a):   # z-torque of the spring on the leg (k = 1 per mm of length; sign only matters): + = turns the leg up
    B = Bpt(a); l = slen(a); F = ((A[0] - B[0]) / l, (A[1] - B[1]) / l); return (B[0] - P[0]) * F[1] - (B[1] - P[1]) * F[0]
def line_off(a):  # signed distance of the pull line from the pivot (+ = above)
    B = Bpt(a); dx, dy = B[0] - A[0], B[1] - A[1]; l = math.hypot(dx, dy); return ((P[1] - A[1]) * dx - (P[0] - A[0]) * dy) / l * -1
A_MID = TH_A + 180 - DELTA - 360       # leg angle where A, P, B are in line (dead center)
sm = lambda x: x * x * (3 - 2 * x)
def lerp(a, b, u): return a + (b - a) * u
def snap(a0, a1, u):   # free snap under the spring: accelerates from dead center (ease-in), tiny bounce at the stop
    if u < 0.86: v = (u / 0.86) ** 2; return lerp(a0, a1, v)
    w = (u - 0.86) / 0.14; return a1 + (a0 - a1) * 0.025 * math.sin(math.pi * w)
def state(t):
    push = 0; slow = 0
    if t < T['hkA']: a = A_UP
    elif t < T['hkB']: a = lerp(A_UP, A_MID - 1.0, sm((t - T['hkA']) / (T['hkB'] - T['hkA']))); push = 1
    elif t < T['hkC']: a = snap(A_MID - 1.0, A_DN, (t - T['hkB']) / (T['hkC'] - T['hkB']))
    elif t < T['cutIn']: a = A_DN
    elif t < T['pushA']: a = A_UP
    elif t < T['pushB']: a = lerp(A_UP, A_MID, sm((t - T['pushA']) / (T['pushB'] - T['pushA']))); push = 1
    elif t < T['nudA']: a = A_MID; push = 1
    elif t < T['nudB']: a = lerp(A_MID, A_MID - 2.0, sm((t - T['nudA']) / (T['nudB'] - T['nudA']))); push = 1
    elif t < T['snapA']: a = A_MID - 2.0; push = 1
    elif t < T['snapB'] + 0.12: a = snap(A_MID - 2.0, A_DN, min(1, (t - T['snapA']) / (T['snapB'] - T['snapA']))); slow = 1
    elif t < T['upA']: a = A_DN
    elif t < T['upB']: a = lerp(A_DN, A_MID + 1.5, sm((t - T['upA']) / (T['upB'] - T['upA']))); push = 1
    elif t < T['upC']: a = snap(A_MID + 1.5, A_UP, (t - T['upB']) / (T['upC'] - T['upB']))
    else: a = A_UP
    by = 0.0
    for tb in T['bumps']:
        if tb <= t < tb + 0.45: by += 9.0 * math.exp(-(t - tb) * 7) * math.sin((t - tb) * 2 * math.pi * 3.2)
    return a, by, push, slow
rows = []
for i in range(int(LOOP * FPS_K) + 1):
    t = i / FPS_K; a, by, push, slow = state(t); rows.append([round(t, 4), round(a, 4), round(by, 3), push, slow])
# ---------------- HARD GATE 5.2 checks ----------------
lens = [(a, slen(a)) for a in [A_DN + k * (A_UP - A_DN) / 400 for k in range(401)]]
amax = max(lens, key=lambda r: r[1])[0]
assert abs(amax - A_MID) < 0.3, ('spring longest at dead center', amax, A_MID)
assert torque(A_UP) > 0 and torque(A_DN) < 0, 'spring must hold the leg on each stop'
assert line_off(A_UP) > 10 and line_off(A_DN) < -10, ('pull line above the pivot when up, below when down', line_off(A_UP), line_off(A_DN))
for a in [A_DN + k * (A_UP - A_DN) / 400 for k in range(401)]:
    assert (torque(a) > 0) == (a > A_MID) or abs(a - A_MID) < 0.3, ('torque turns toward the nearer stop', a)
fd = foot(A_DN); assert abs(fd[1] - FOOT_R - GROUND) < 1.0, ('foot on the ground when down', fd[1] - FOOT_R, GROUND)
# leg up: below the chainstay (chainstay centre line BB -> AXLE, tube r 9) with clearance, all along the leg
def cs_y(x): return BB[1] + (AXLE[1] - BB[1]) * (x - BB[0]) / (AXLE[0] - BB[0])
for k in range(31):
    s = k / 30 * L; x = P[0] + s * math.cos(math.radians(A_UP)); y = P[1] + s * math.sin(math.radians(A_UP))
    if x > 40: assert cs_y(x) - 9 - (y + LEG_HW) > 2.0, ('leg clears the chainstay when up', s, cs_y(x) - 9 - (y + LEG_HW))
prev = None; moving_without_cause = 0; minfoot = 1e9
for r in rows:
    t, a, by, push, slow = r; f = foot(a); minfoot = min(minfoot, f[1] - FOOT_R)
    assert A_DN - 1.5 <= a <= A_UP + 0.6, ('leg stays between its stops', t, a)
    if prev is not None:
        da = a - prev[1]
        if abs(da) > 1e-6 and not push and not (prev[3]):
            # free motion: must follow the spring torque, or be the tiny bounce at a stop, or the flash reset at the cut
            near_stop = min(abs(a - A_DN), abs(a - A_UP)) < 2.5
            if not (near_stop or abs(t - T['cutIn']) < 0.01 or (da > 0) == (torque(prev[1]) > 0)): moving_without_cause += 1
    prev = r
assert moving_without_cause == 0, ('leg moved without a push or the spring', moving_without_cause)
assert minfoot >= GROUND - 1.0, ('foot never goes into the ground', minfoot)
assert abs(rows[0][1] - rows[-1][1]) < 0.05, 'loop closes (leg up at both ends)'
G = dict(LOOP=LOOP, FPS_K=FPS_K, T=T, BB=BB, AXLE=AXLE, RT=RT, GROUND=GROUND, P=P, L=L, FOOT_R=FOOT_R, LEG_HW=LEG_HW, A_UP=A_UP, A_DN=A_DN, A_MID=A_MID,
         A=A, RA=RA, TH_A=TH_A, RB=RB, DELTA=DELTA, SLEN_UP=slen(A_UP), SLEN_MID=slen(A_MID))
json.dump(G, open('geom.json', 'w'), indent=1); json.dump(rows, open('kin.json', 'w'))
print(f'PASS A_MID {A_MID:.2f} deg; spring {slen(A_UP):.1f} (up) -> {slen(A_MID):.1f} (dead center) -> {slen(A_DN):.1f} (down) mm; pull line {line_off(A_UP):+.1f} mm (up) / {line_off(A_DN):+.1f} mm (down) from the pivot; torque up {torque(A_UP):+.1f} down {torque(A_DN):+.1f}; foot min {minfoot:.1f} vs ground {GROUND}')

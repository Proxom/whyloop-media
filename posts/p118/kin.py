# p118 car door check strap "WHY DOES IT / STOP HALFWAY?" kinematics + HARD GATE 5.2 checks. Units mm, deg, s.
# World: y up; top view (x, z): x = out of the car, z = toward the rear. Door hinge axis = vertical line through H = (0, 0).
# Door (own frame = world when closed) rotates by phi about y (three.js rotation.y = phi: (x, z) -> (x cos + z sin, -x sin + z cos)).
# Check arm: pinned to the body bracket at P, passes through a check box fixed in the door at Q (door frame); the box turns a
# little on its mount to stay in line with the arm (simplification). s = |Q(phi) - P| = where the box sits along the arm (u).
# Arm profile h(u) (half height, top and bottom alike); two spring-loaded rollers (radius R) press on it from above and below.
import json, math
import numpy as np
from shapely.geometry import Polygon, Point, LineString, box as sbox
from shapely import affinity
FPS_K = 120
VO = [d['dur'] for d in json.load(open('vo/vo.json'))]
T = dict(vo0=0.15, cutIn=2.6, s1=2.7, vo1=2.85, s2=8.1, vo2=8.25, s3=13.9, vo3=14.05, ans=21.3, vo4=21.45)
LOOP = 26.3
starts = [T['vo0'], T['vo1'], T['vo2'], T['vo3'], T['vo4']]; nxt = [T['cutIn'], T['s2'], T['s3'], T['ans'], LOOP - 1.2]
for i in range(5): assert starts[i] + VO[i] < nxt[i], ('VO overlap', i, round(starts[i] + VO[i], 2), nxt[i])
P = np.array([-75.0, -22.0]); Qd = np.array([-80.0, 120.0])
def rotp(p, phi):
    c, s = math.cos(phi), math.sin(phi); return np.array([p[0] * c + p[1] * s, -p[0] * s + p[1] * c])
def s_of(phi): return float(np.linalg.norm(rotp(Qd, phi) - P))
S0 = s_of(0.0)
DIP1, DIP2 = S0 + 41.0, S0 + 66.0; BUMP0, BUMP1 = S0 + 27.0, S0 + 53.5; RISE0 = S0 + 15.0
H0, HB, HD = 9.0, 12.0, 8.0          # base / bump / dip half heights (drawn bigger than real, see caption)
R = 5.5                               # roller radius
BOX_HL, BOX_IN, SLOT = 20.0, 45.0, 14.0   # box half length, inner half height, end-plate slot half height
STOP_U0, STOP_U1, STOP_H = DIP2 + BOX_HL + 3.0 + 0.0, DIP2 + BOX_HL + 3.0 + 14.0, 20.0   # stop block on the arm end (3 mm end plate)
ARM_U0, ARM_U1 = -12.0, STOP_U0
def cosr(u, u0, u1, a, b):   # smooth ramp from a at u0 to b at u1
    x = min(1, max(0, (u - u0) / (u1 - u0))); return a + (b - a) * (1 - math.cos(math.pi * x)) / 2
def h(u):
    if u < RISE0: return H0
    if u < BUMP0: return cosr(u, RISE0, BUMP0, H0, HB)
    if u < DIP1: return cosr(u, BUMP0, DIP1, HB, HD)
    if u < BUMP1: return cosr(u, DIP1, BUMP1, HD, HB)
    if u < DIP2: return cosr(u, BUMP1, DIP2, HB, HD)
    return cosr(u, DIP2, DIP2 + 6, HD, 9.5)
US = np.linspace(ARM_U0, ARM_U1, 1600)
def yc(s):   # roller centre height: lowest position that does not cut the arm (rollers pressed down by the springs)
    uu = np.linspace(s - R, s + R, 241); return max(h(u) + math.sqrt(max(0, R * R - (u - s) ** 2)) for u in uu)
def phi_of(s):
    lo, hi = 0.0, math.radians(80)
    for _ in range(60):
        m = (lo + hi) / 2; (lo, hi) = (m, hi) if s_of(m) < s else (lo, m)
    return (lo + hi) / 2
# ---------- schedule: (time, s, ease) ----------
C, Hh, F = S0, DIP1, DIP2
KEYS = [(0, C), (0.25, C), (0.95, Hh, 'out'), (3.4, Hh), (4.6, C), (5.2, C), (7.2, Hh, 'lin'), (8.1, Hh),
        (8.1001, C), (9.0, C), (12.3, Hh, 'lin'), (14.6, Hh), (15.6, Hh + 5.0), (16.0, Hh + 5.0), (16.6, Hh), (16.9, Hh), (17.4, Hh + 4.5), (17.9, Hh),
        (18.4, Hh), (19.6, F, 'lin'), (21.3, F), (24.9, F), (26.0, C), (LOOP, C)]
def s_at(t):
    for a, b in zip(KEYS, KEYS[1:]):
        if a[0] <= t <= b[0]:
            u = (t - a[0]) / (b[0] - a[0]); e = b[2] if len(b) > 2 else 'smooth'
            u = u if e == 'lin' else (1 - (1 - u) ** 2 if e == 'out' else u * u * (3 - 2 * u))
            return a[1] + (b[1] - a[1]) * u
    return C
SHOTS = [(0, 0), (T['s1'], 1), (T['s2'], 2), (T['s3'], 3), (T['ans'], 4)]
def shot_at(t): return [k for a, k in SHOTS if t >= a][-1]
# ---------- geometry for the scene ----------
ARM_PROFILE = [[u, h(u)] for u in US] + [[u, -h(u)] for u in US[::-1]]
PILLAR = [[0, -400], [0, -47], [-6, -35], [-164, -35], [-170, -47], [-170, -400]]
DOOR = [[0, 900], [0, 12], [-7, 5], [-143, 5], [-150, 14], [-150, 900]]
DOOR_T = 2.0                           # door shell thickness (top view hollow) for the arm check
SLOT_D = [-96.0, -24.0]               # slot in the door front face (door x)
BRACKET = [[-92, -35], [-58, -35], [-58, -14], [-92, -14]]
# ---------- checks ----------
rows = []; bad = []
dt = 1 / FPS_K; n = int(round(LOOP * FPS_K))
arm_side = Polygon(ARM_PROFILE)
stop_side = sbox(STOP_U0, -STOP_H, STOP_U1, STOP_H)
pil = Polygon(PILLAR); brk = Polygon(BRACKET)
mins = dict(roller=9, slot=9, stopgap=1e9, doorpillar=1e9, armpillar=1e9, armdoor=1e9, spring=99); dbg = {}
prev_s = None
for i in range(n + 1):
    t = i * dt; s = s_at(t); phi = phi_of(s); y = yc(s); sh = shot_at(t)
    # roller vs arm (top roller; bottom is the mirror): contact, no cut
    d = Point(s, y).buffer(R, 96).intersection(arm_side).area; dist = Point(s, y).distance(arm_side) - R
    if d > 0.05: bad.append(('roller cuts arm', t, d))
    mins['roller'] = min(mins['roller'], dist)
    # arm in the end-plate slots (both plates)
    hmax = max(h(u) for u in np.linspace(s - BOX_HL - 3, s + BOX_HL + 3, 60)); mins['slot'] = min(mins['slot'], SLOT - hmax)
    mins['stopgap'] = min(mins['stopgap'], STOP_U0 - (s + BOX_HL + 3.0))
    # spring between the roller yoke top (y + R + 5) and the box roof (BOX_IN): never solid (solid ~ 7 turns x 1.2 wire = 8.4)
    L = BOX_IN - (y + R + 5); mins['spring'] = min(mins['spring'], L)
    # top view: door vs pillar
    dp = affinity.rotate(Polygon(DOOR), -math.degrees(phi), origin=(0, 0), use_radians=False)
    # shapely rotate is CCW in (x, y) = (x, z); our map (x, z) -> (x cos + z sin, -x sin + z cos) is CW for +phi -> angle -phi
    chk = rotp(np.array([0.0, 900.0]), phi); got = np.array(dp.exterior.coords[0])
    assert np.allclose(chk, got, atol=1e-6), (chk, got)
    mins['doorpillar'] = min(mins['doorpillar'], dp.distance(pil))
    # arm top view: centre line from P toward Q(phi), half width 6
    Qw = rotp(Qd, phi); dvec = (Qw - P) / np.linalg.norm(Qw - P); nrm = np.array([-dvec[1], dvec[0]])
    a0, a1 = P + dvec * 15.0, P + dvec * (STOP_U1 + 2)            # (u < 15 sits in the bracket fork, by design)
    armtop = Polygon([a0 + nrm * 10, a1 + nrm * 10, a1 - nrm * 10, a0 - nrm * 10])   # 10 = stop half width (widest part)
    mins['armpillar'] = min(mins['armpillar'], armtop.distance(pil))
    # arm vs door shell: in door frame, arm must cross the front face inside the slot and stay inside the hollow door
    Pd = rotp(P, -phi); dd = rotp(dvec, -phi)
    lam = (5.0 - Pd[1]) / dd[1]; xs = Pd[0] + dd[0] * lam
    nd = np.array([-dd[1], dd[0]]); half_x = 6.0 / abs(dd[1])
    m_slot = min(xs - half_x - SLOT_D[0], SLOT_D[1] - (xs + half_x))
    endp = Pd + dd * (STOP_U1 + 2); m_in = min(endp[0] - (-150 + DOOR_T) - 10, (0 - DOOR_T) - endp[0] - 10)
    mins['armdoor'] = min(mins['armdoor'], m_slot, m_in); dbg.setdefault(round(math.degrees(phi)), (round(xs,1), round(half_x,1), round(endp[0],1), round(endp[1],1)))
    rows.append([round(t, 4), round(math.degrees(phi), 4), round(s, 4), sh, round(y, 4), round(math.degrees(math.atan2(-(Qw - P)[1], (Qw - P)[0])), 4)])
    # cause: arm/box move only when the door moves (s from phi); rollers move only with the profile
print(sorted(dbg.items())[::8]); print('mins', {k: round(v, 3) for k, v in mins.items()})
print('phi closed/half/full', [round(math.degrees(phi_of(x)), 1) for x in (C, Hh, F)], 'S0', round(S0, 2))
print('yc closed/bump/dip', round(yc(C), 2), round(yc(BUMP0), 2), round(yc(DIP1), 2))
assert not bad, bad[:5]
assert mins['roller'] < 0.05 and mins['roller'] > -0.05, 'rollers must touch the arm'
assert mins['slot'] > 1.0 and mins['stopgap'] > -1e-6 and mins['doorpillar'] > 2 and mins['armpillar'] > 2 and mins['armdoor'] > 1 and mins['spring'] > 10, mins
assert abs(rows[0][2] - rows[-1][2]) < 1e-6, 'loop'
print('kin PASS')
G = dict(LOOP=LOOP, T=T, FPS_K=FPS_K, P=P.tolist(), Qd=Qd.tolist(), S0=S0, DIP1=DIP1, DIP2=DIP2, BUMP0=BUMP0, BUMP1=BUMP1, R=R, BOX_HL=BOX_HL, BOX_IN=BOX_IN, SLOT=SLOT,
         STOP=[STOP_U0, STOP_U1, STOP_H], ARM=ARM_PROFILE, PILLAR=PILLAR, DOOR=DOOR, SLOT_D=SLOT_D, BRACKET=BRACKET, KEYT=[k[0] for k in KEYS])
json.dump(G, open('geom.json', 'w')); json.dump(rows, open('kin.json', 'w'))

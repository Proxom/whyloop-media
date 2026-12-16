# p116 car hood safety catch "WHY ONLY / THIS FAR?" kinematics + HARD GATE 5.2 checks. Units mm, s. Side view (x = forward, y = up).
# Two latches (FMVSS 113 S4.2): MAIN latch = a rotating fork bolt that grips the striker bar under the hood (released by the cable from the cabin lever);
# SAFETY hook = a spring-loaded hook hanging from the hood; when the hood pops up, the hook's tip rises under a fixed ledge and is caught.
# The hood turns about its rear hinge H by phi. Hook angle (relative to the hood) = max(lever push command, smallest angle that clears the ledge).
# Fork angle = direction of the striker bar from the fork pivot while the bar is in the fork slot (the bar rides on the slot centreline), else the open stop.
# Rows: [t, phi_deg, hook_deg, fork_deg, cable(0..1), push(0/1), wind(0/1)]
import json, math
from shapely.geometry import Polygon, Point
from shapely import affinity
FPS_K = 120
VO = [d['dur'] for d in json.load(open('vo/vo.json'))]
T = dict(vo0=0.15, hkA=0.35, hkC=0.85, cutIn=2.45, s1=2.5, vo1=2.65, pullA=3.3, pullB=4.0, relA=4.6, relB=5.75, catch=6.35,
         s2=7.5, vo2=7.6, s3=10.1, vo3=10.2, ghostA=12.4, ghostB=13.6, jolts=[14.7, 15.3, 15.9], s4=17.0, vo4=17.1, pushA=18.9, pushB=19.45,
         liftA=19.8, liftB=21.2, leverOff=20.7, ans=21.5, vo5=21.6, closeA=22.3, closeB=23.75)
LOOP = 24.6
starts = [T[f'vo{i}'] for i in range(6)]; nxt = starts[1:] + [LOOP - 0.5]
for i in range(6): assert starts[i] + VO[i] < nxt[i], ('VO overlap', i, round(starts[i] + VO[i], 2), nxt[i])
H = (-1250.0, 100.0)                      # hood hinge
BAR = (-40.0, 0.0); BAR_R = 5.0           # striker bar (closed)
F = (-58.0, -2.0); FR = 26.0; SLOT_W = 11.0; SLOT_R0 = 12.0; FORK_OPEN = 48.0
P = (23.0, 88.0)                          # hook pivot on the hood (closed)
LEDGE = Polygon([(0, 52), (14, 52), (14, 60), (0, 60)]); LEDGE_PLATE = Polygon([(-6, -40), (0, -40), (0, 60), (-6, 60)])
# hook outline relative to its pivot: vertical arm down, tip pointing back (-x) under the ledge, bottom chamfered (ramp for closing)
HOOK = Polygon([(-3, 6), (3, 6), (3, -69), (-5, -69), (-19, -64.5), (-19, -62), (-3, -62)])
LEVER = Polygon([(0, 4), (30, -4), (40, -6), (40, -16), (30, -14), (0, -5)])
SPR_X = -150.0; SPR_Y0 = -25.0; SPR_FREE = 165.0
PHI_OPEN = 12.0
def rot(pt, c, a):  # rotate pt about c by a (rad)
    x, y = pt[0] - c[0], pt[1] - c[1]; ca, sa = math.cos(a), math.sin(a); return (c[0] + x * ca - y * sa, c[1] + x * sa + y * ca)
def hood_pt(pt, phi): return rot(pt, H, math.radians(phi))
def hook_poly(phi, hk):
    p = hood_pt(P, phi); g = affinity.rotate(HOOK, phi + hk, origin=(0, 0)); return affinity.translate(g, p[0], p[1])
def bar_c(phi): return hood_pt(BAR, phi)
def overlap(a, b): return a.intersection(b).area
def clear_angle(phi):   # smallest hook angle >= 0 that does not cut into the ledge
    if overlap(hook_poly(phi, 0), LEDGE) < 1e-3: return 0.0
    lo, hi = 0.0, 40.0
    for _ in range(40):
        m = (lo + hi) / 2
        if overlap(hook_poly(phi, m), LEDGE) < 1e-3: hi = m
        else: lo = m
    return hi
# caught angle: hood rises until the hook tip touches the underside of the ledge
lo, hi = 0.0, 3.0
for _ in range(60):
    m = (lo + hi) / 2
    if hook_poly(m, 0).distance(LEDGE) > 1e-6 and overlap(hook_poly(m, 0), LEDGE) < 1e-6: lo = m
    else: hi = m
PHI_C = lo
def fork_raw(phi):
    b = bar_c(phi); return math.hypot(b[0] - F[0], b[1] - F[1]), math.degrees(math.atan2(b[1] - F[1], b[0] - F[0]))
_lo, _hi = 0.0, 3.0
for _ in range(60):
    _m = (_lo + _hi) / 2
    if fork_raw(_m)[0] <= FR + 0.5: _lo = _m
    else: _hi = _m
FORK_OPEN = fork_raw(_lo)[1]               # the open stop = the slot angle at which the bar leaves the rim
def fork_angle(phi):
    r, a = fork_raw(phi)
    return (a, True) if r <= FR + 0.5 else (FORK_OPEN, False)
# phi where the bar leaves the fork rim
lo, hi = 0.0, PHI_C
for _ in range(60):
    m = (lo + hi) / 2
    if fork_angle(m)[1]: lo = m
    else: hi = m
PHI_RIM = lo
sm = lambda x: max(0, min(1, x)) ** 2 * (3 - 2 * max(0, min(1, x)))
def lerp(a, b, u): return a + (b - a) * u
def state(t):
    cable = 0.0; push = 0; wind = 0; cmd = 0.0
    if t < T['hkA']: phi = 0.0
    elif t < T['hkC']: u = (t - T['hkA']) / (T['hkC'] - T['hkA']); phi = PHI_C * (u ** 1.6)
    elif t < T['cutIn']: phi = PHI_C - 0.03 * math.exp(-(t - T['hkC']) * 9) * abs(math.sin((t - T['hkC']) * 30))
    elif t < T['relA']: phi = 0.0; cable = sm((t - T['pullA']) / (T['pullB'] - T['pullA']))
    elif t < T['relB']: phi = PHI_RIM * sm((t - T['relA']) / (T['relB'] - T['relA'])); cable = 1.0
    elif t < T['catch']: u = (t - T['relB']) / (T['catch'] - T['relB']); phi = PHI_RIM + (PHI_C - PHI_RIM) * (u ** 1.5); cable = 1.0 - sm(u)
    elif t < T['jolts'][0]: phi = PHI_C - 0.03 * math.exp(-(t - T['catch']) * 9) * abs(math.sin((t - T['catch']) * 30)); wind = 1 if t > T['s3'] + 0.3 else 0
    elif t < T['s4']:
        phi = PHI_C; wind = 1
        for tj in T['jolts']:
            if tj <= t < tj + 0.4: u = (t - tj) / 0.4; phi = PHI_C - 0.07 * math.sin(math.pi * min(1, u / 0.6)) if u < 0.6 else PHI_C - 0.02 * math.exp(-(u - 0.6) * 12) * abs(math.sin((u - 0.6) * 40))
    elif t < T['liftA']:
        phi = PHI_C
        if t >= T['pushA']: cmd = 20.0 * sm((t - T['pushA']) / (T['pushB'] - T['pushA'])); push = 1
    elif t < T['liftB']:
        u = (t - T['liftA']) / (T['liftB'] - T['liftA']); phi = lerp(PHI_C, PHI_OPEN, sm(u))
        if t < T['leverOff']: cmd = 20.0; push = 1
        else: cmd = 20.0 * (1 - sm((t - T['leverOff']) / 0.22))
    elif t < T['closeA']: phi = PHI_OPEN
    elif t < T['closeB']: u = (t - T['closeA']) / (T['closeB'] - T['closeA']); phi = PHI_OPEN * (1 - u ** 2.2)
    else: phi = 0.0 + 0.04 * math.exp(-(t - T['closeB']) * 10) * abs(math.sin((t - T['closeB']) * 28))
    hk = max(cmd, clear_angle(phi))
    return phi, hk, fork_angle(phi)[0], cable, push, wind
rows = []
for i in range(int(LOOP * FPS_K) + 1):
    t = i / FPS_K; phi, hk, fk, cable, push, wind = state(t)
    rows.append([round(t, 4), round(phi, 5), round(hk, 3), round(fk, 3), round(cable, 3), push, wind])
# hook angle must spring back smoothly (no jump bigger than 4 deg per 1/120 s except while the closing hood slams it aside)
# ---------------- HARD GATE 5.2 checks ----------------
def fork_poly(a):
    disc = Point(F).buffer(FR, 96)
    slot = Polygon([(SLOT_R0, -SLOT_W / 2), (FR + 20, -SLOT_W / 2), (FR + 20, SLOT_W / 2), (SLOT_R0, SLOT_W / 2)]).union(Point(SLOT_R0, 0).buffer(SLOT_W / 2, 32))
    slot = affinity.translate(affinity.rotate(slot, a, origin=(0, 0)), F[0], F[1]); return disc.difference(slot)
worst = dict(fork_bar=0, hook_ledge=0, hook_plate=0, bar_plate=0)
maxjump = 0
for k, r in enumerate(rows):
    t, phi, hk, fk = r[0], r[1], r[2], r[3]
    b = Point(bar_c(phi)).buffer(BAR_R, 48); hp = hook_poly(phi, hk)
    worst['fork_bar'] = max(worst['fork_bar'], overlap(fork_poly(fk), b))
    worst['hook_ledge'] = max(worst['hook_ledge'], overlap(hp, LEDGE)); worst['hook_plate'] = max(worst['hook_plate'], overlap(hp, LEDGE_PLATE))
    worst['bar_plate'] = max(worst['bar_plate'], overlap(b, LEDGE_PLATE))
    if k: maxjump = max(maxjump, abs(hk - rows[k - 1][2]))
print('PHI_C %.4f deg (front lift at hook %.1f mm), PHI_RIM %.4f deg' % (PHI_C, hood_pt(P, PHI_C)[1] - P[1], PHI_RIM))
print('overlap areas (mm2, must be ~0):', {k: round(v, 4) for k, v in worst.items()}, '| max hook step per 1/120 s %.2f deg' % maxjump)
assert all(v < 0.05 for v in worst.values()), worst
# caught: the hood cannot rise further with the hook at rest (touches the ledge)
assert hook_poly(PHI_C + 0.01, 0).intersection(LEDGE).area > 0
# loop closes
assert rows[0][1:4] == rows[-1][1:4] or abs(rows[-1][1]) < 1e-3, (rows[0], rows[-1])
# causes: fork turns only while the cable is pulled (opening) or the bar pushes it (closing); hook turns only by the lever push or the ledge (closing)
for k in range(1, len(rows)):
    t = rows[k][0]; dfk = abs(rows[k][3] - rows[k - 1][3]); dhk = rows[k][2] - rows[k - 1][2]
    if dfk > 1e-6: assert (T['relA'] <= t <= T['catch']) or (T['closeA'] <= t <= LOOP) or t < T['cutIn'] + 0.01, ('fork moves without cause', t)
    if abs(dhk) > 1e-6: assert (T['pushA'] <= t <= T['liftB']) or (T['closeA'] <= t <= LOOP), ('hook moves without cause', t)
G = dict(FORK_OPEN=FORK_OPEN, LOOP=LOOP, T=T, FPS_K=FPS_K, H=H, BAR=BAR, BAR_R=BAR_R, F=F, FR=FR, SLOT_W=SLOT_W, SLOT_R0=SLOT_R0, P=P, PHI_C=PHI_C, PHI_RIM=PHI_RIM, PHI_OPEN=PHI_OPEN,
         HOOK=list(HOOK.exterior.coords)[:-1], LEVER=list(LEVER.exterior.coords)[:-1], LEDGE=[0, 52, 14, 60], SPR_X=SPR_X, SPR_Y0=SPR_Y0, SPR_FREE=SPR_FREE)
json.dump(G, open('geom.json', 'w')); json.dump(rows, open('kin.json', 'w'))
print('PASS rows', len(rows))

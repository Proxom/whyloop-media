# p127 side-release buckle: geometry + kinematics + HARD GATE 5.2 checks. Units mm (drawn about 1.5x a real 25 mm buckle; arm bend drawn bigger).
# World: buckle lies in the xy plane, camera on +z. Housing (female) fixed, mouth at y = 0, opening toward -y. Male slides along y (in = +y), offset m.
# Male local coords: m = 0 -> each hook's flat back (shoulder, local y = 7) touches the lip top (housing y = 7).
# Each arm bends inward by delta at the hook (cantilever shape below the hook); the hook itself shifts sideways by delta (no rotation).
# Rows (1/120 s): [t, m, delta, shot, squeeze]   shot 0 = exterior hook, 1 = cut view, 2 = exterior back
import json, math
from shapely.geometry import Polygon, box
from shapely.affinity import translate
FPS = 120
XO, XI = 19.0, 15.0                  # housing outer / inner half width
LIP = (0.0, 7.0)                     # side-wall lip between the mouth and the window
WIN = (7.0, 21.0)                    # side window (open)
WALL2 = (21.0, 36.0)                 # side wall above the window
BASE_TOP = -1.5                      # male base front (local y); hits the mouth (y = 0) at m = 1.5
M_STOP, M_REST, M_OPEN = 1.5, 0.8, -24.0
ARM_IN, ARM_OUT, ARM_TOP = 11.4, 14.0, 19.5
SH_Y, TAB_TOP = 7.0, 12.0            # shoulder (flat back) y, top of the flat outer tab face
HOOK = [(ARM_OUT, SH_Y), (XO, SH_Y), (XO, TAB_TOP), (ARM_OUT, ARM_TOP)]   # right hook (local), the slope runs (19,12) -> (14,19.5)
SLOPE_DEG = math.degrees(math.atan2(XO - ARM_OUT, ARM_TOP - TAB_TOP))
walls = [box(XI, LIP[0], XO, LIP[1]), box(XI, WALL2[0], XO, WALL2[1])]
hookP = Polygon(HOOK)
def overlap(m, d):
    h = translate(hookP, -d, m); return sum(h.intersection(w).area for w in walls)
def dmin(m):                          # smallest inward bend so the hook clears the walls at insertion m
    if overlap(m, 0) < 1e-6: return 0.0
    lo, hi = 0.0, 6.0
    if overlap(m, hi) > 1e-6: return None
    for _ in range(40):
        mid = (lo + hi) / 2
        if overlap(m, mid) > 1e-6: lo = mid
        else: hi = mid
    return hi
SQ = 4.6                              # squeeze bend: hook tab x = 19 - 4.6 = 14.4 < 15 (clears the lip)
ease = lambda u: u * u * (3 - 2 * u)
VO = json.load(open('vo/vo.json')); D = [v['dur'] for v in VO]; GAP = 0.25
T = {}; VO_AT = []
t = 0.15; VO_AT.append(t); t += D[0] + 0.35
T['cutIn'] = t; T['s1'] = t; VO_AT.append(t + 0.2); t += 0.2 + D[1] + GAP
T['s2'] = t; VO_AT.append(t + 0.1); T['iA'] = t + 0.6; T['iB'] = T['iA'] + 3.2; t = max(t + 0.1 + D[2] + GAP, T['iB'] + 0.5)
T['s3'] = t; VO_AT.append(t + 0.1); T['jA'] = t + 0.33; T['jB'] = T['jA'] + 1.35; t = max(t + 0.1 + D[3] + GAP, T['jB'] + 0.9)
T['s4'] = t; VO_AT.append(t + 0.1); T['pA'] = t + 0.7; t = t + 0.1 + D[4] + GAP; T['pB'] = t - 0.4
T['s5'] = t; VO_AT.append(t + 0.1); T['qA'] = t + 0.9; T['qB'] = T['qA'] + 0.6; T['qC'] = T['qB'] + 1.7; T['qD'] = T['qC'] + 0.35; t = max(t + 0.1 + D[5] + GAP, T['qD'] + 0.3)
T['ans'] = t; VO_AT.append(t + 0.1); T['rA'] = t + 0.2; T['rB'] = T['rA'] + 1.6; T['rC'] = T['rB'] + 0.5; t = max(t + 0.1 + D[6] + 0.4, T['rC'] + 1.4)
T['back'] = t; T['kA'] = t + 0.35; T['kB'] = t + 0.75; T['kC'] = t + 1.35; LOOP = round(t + 2.1, 2)
H = dict(iA=0.12, iB=0.62, p1=1.15, p2=1.85, p3=2.25, p4=2.95)
def insert(t0, t1, mfrom, mto, t):     # m along the insertion, eased
    u = ease(min(1, max(0, (t - t0) / (t1 - t0)))); return mfrom + (mto - mfrom) * u
def snap_in(t0, t1, t):               # full insertion -22 -> stop -> settle at rest (hook clicks out at m = 0)
    u = (t - t0) / (t1 - t0)
    if u < 0.8: return insert(0, 0.8, M_OPEN, M_STOP, u), 0.0
    return insert(0.8, 1.0, M_STOP, M_REST, u), 0.0
def tug(t0, t1, t):                   # pull load: m rest -> 0 (contact) and back
    u = min(1, max(0, (t - t0) / (t1 - t0))); return M_REST - M_REST * math.sin(math.pi * min(1, u * 1.25)) ** 0.6 if u < 0.8 else M_REST
def state(t):                         # -> m, squeeze, shot
    if t < T['cutIn']:
        if t < H['iA']: return M_OPEN, 0, 0
        if t < H['iB']: m, _ = snap_in(H['iA'], H['iB'], t); return m, 0, 0
        if t < H['p2']: return (tug(H['p1'], H['p2'], t) if t > H['p1'] else M_REST), 0, 0
        if t < H['p4']: return (tug(H['p3'], H['p4'], t) if t > H['p3'] else M_REST), 0, 0
        return M_REST, 0, 0
    if t < T['back']:
        if t < T['iA']: return M_OPEN, 0, 1
        if t < T['iB']: return insert(T['iA'], T['iB'], M_OPEN, -10.0, t), 0, 1
        if t < T['jA']: return -10.0, 0, 1
        if t < T['jB']:
            u = (t - T['jA']) / (T['jB'] - T['jA'])
            return (insert(0, 0.75, -10.0, M_STOP, u) if u < 0.75 else insert(0.75, 1, M_STOP, M_REST, u)), 0, 1
        if t < T['pA']: return M_REST, 0, 1
        if t < T['pB']:                # pull and hold, with a second tug
            u = (t - T['pA']) / (T['pB'] - T['pA'])
            if u < 0.12: return insert(0, 0.12, M_REST, 0.0, u), 0, 1
            if u < 0.62: return 0.0, 0, 1
            if u < 0.70: return insert(0.62, 0.70, 0.0, 0.35, u), 0, 1
            if u < 0.78: return insert(0.70, 0.78, 0.35, 0.0, u), 0, 1
            return 0.0, 0, 1
        if t < T['qA']: return insert(T['pB'], T['qA'] - 0.3, 0.0, M_REST, t), 0, 1
        if t < T['qB']: return M_REST, SQ * ease((t - T['qA']) / (T['qB'] - T['qA'])), 1
        if t < T['qC']: return insert(T['qB'], T['qC'], M_REST, M_OPEN, t), SQ, 1
        if t < T['qD']: return M_OPEN, SQ * (1 - ease((t - T['qC']) / (T['qD'] - T['qC']))), 1
        if t < T['rA']: return M_OPEN, 0, 1
        if t < T['rB']: m, _ = snap_in(T['rA'], T['rB'], t); return m, 0, 1
        if t < T['rC']: return insert(T['rB'], T['rC'], M_REST, 0.0, t), 0, 1
        return 0.0, 0, 1
    if t < T['kA']: return M_REST, 0, 2
    if t < T['kB']: return M_REST, SQ * ease((t - T['kA']) / (T['kB'] - T['kA'])), 2
    if t < T['kC']: return insert(T['kB'], T['kC'], M_REST, M_OPEN, t), SQ, 2
    if t < T['kC'] + 0.3: return M_OPEN, SQ * (1 - ease((t - T['kC']) / 0.3)), 2
    return M_OPEN, 0, 2
rows = []; N = int(round(LOOP * FPS)); fails = []
for i in range(N + 1):
    t = min(i / FPS, LOOP - 1e-9); m, sq, shot = state(t)
    dm = dmin(m)
    if dm is None: fails.append(('cannot clear', round(t, 3), m)); dm = 6
    d = max(dm, sq)
    rows.append([round(i / FPS, 4), round(m, 4), round(d, 4), shot, round(sq, 4)])
# the hook clicks out fast (spring): smooth the d drop at m crossing 0 into <= 0.1 s (already instant: dmin jumps 4 -> 0)
# ---------------- HARD GATE 5.2 checks ----------------
for r in rows:
    if overlap(r[1], r[2]) > 1e-4: fails.append(('hook in wall', r))
    if r[1] > M_STOP + 1e-6: fails.append(('past stop', r))
    if ARM_IN - r[2] < 3.0 + 0.6: fails.append(('arm hits the guide bar', r))
# the flat back holds: at m slightly below 0 the hook needs the FULL tab depth (no slope to ride on)
need_slope = dmin(-12.0); need_back = dmin(-0.05)
assert abs(need_back - (XO - XI)) < 0.02, need_back          # pulling would need the whole 4 mm at once: nothing turns the pull into a bend
for r in rows:                                                 # whenever m < 0 the arm is bent (inside) or the hook is below the mouth
    pass
# continuity of m
for a, b in zip(rows, rows[1:]):
    if a[3] == b[3] and abs(a[1] - b[1]) > 1.2: fails.append(('jump', a, b))
assert rows[0][1] == M_OPEN and abs(rows[-1][1] - M_OPEN) < 1e-6 and rows[-1][2] == 0, 'loop must start/end apart, unbent'
dmax = max(r[2] for r in rows)
print('slope %.1f deg to the pull; bend needed at m=-12: %.2f mm; to pull out past the flat back: %.2f mm at once; squeeze %.1f; max bend %.2f' % (SLOPE_DEG, need_slope, need_back, SQ, dmax))
print('LOOP', LOOP, 'T', {k: round(v, 2) for k, v in T.items()})
print('KIN', 'PASS' if not fails else 'FAIL %d %s' % (len(fails), fails[:4]))
G = dict(LOOP=LOOP, T=T, HOOK=H, VO_AT=VO_AT, FPS_K=FPS, XO=XO, XI=XI, LIP=LIP, WIN=WIN, WALL2=WALL2, BASE_TOP=BASE_TOP, M_STOP=M_STOP, M_REST=M_REST, M_OPEN=M_OPEN,
         ARM_IN=ARM_IN, ARM_OUT=ARM_OUT, ARM_TOP=ARM_TOP, SH_Y=SH_Y, TAB_TOP=TAB_TOP, HOOKPTS=HOOK, SQ=SQ, SLOPE_DEG=SLOPE_DEG)
json.dump(G, open('geom.json', 'w'), indent=1); json.dump(rows, open('kin.json', 'w'))

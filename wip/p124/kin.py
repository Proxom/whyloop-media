# p124 bike chain quick link: geometry + kinematics + HARD GATE 5.2 checks (shapely). Units mm.
# World: x along the chain, y up (plate normal), z across the chain. Chain lies flat on the bench.
# Plate A = TOP gold plate (its pin points DOWN at its left end, keyhole slot at its right end).
# Plate B = BOTTOM gold plate (pin points UP at its right end, slot at its left end). s = distance between the two quick-link pins.
# Rows (1/120 s): [t, s, yA, yC, yB, shake, shot]  yA = extra lift of plate A, yC = lift of the whole chain (explode), yB = plate B offset from the chain
import json, math
from shapely.geometry import Point, Polygon, box, LineString
from shapely.ops import unary_union
FPS = 120
P = 12.7                                   # chain pitch (1/2 inch)
D = 1.1                                    # each pin travels 2*D along its slot (drawn ~1.5x)
S_LOCK, S_OPEN = P, P - 2 * D
R_PIN, R_NECK, R_WIDE, HW_NARROW = 1.8, 1.2, 2.0, 1.3     # pin end = pin body (must pass the roller bore); groove neck; keyhole wide end; narrow slot half width
R_ROLL, R_BORE = 3.875, 1.85
LOBE, WAIST = 4.3, 3.0
# y stack
YB0, YB1 = 0.0, 0.9            # plate B
YI = [(0.9, 1.8), (4.2, 5.1)]  # inner plates
YR = (1.8, 4.2)                # roller
YA0, YA1 = 5.1, 6.0            # plate A
GAP = 0.5                      # groove height above/below the plate (how far a plate can lift before the pin end stops it)
PB = dict(body=(YB1, YA0), neck=(YA0, YA1 + GAP), end=(YA1 + GAP, YA1 + GAP + 0.8))    # pin B (on plate B, points up)
PA = dict(body=(YB1, YA0), neck=(YB0 - GAP, YB1), end=(YB0 - GAP - 0.8, YB0 - GAP))    # pin A (on plate A, points down)
BENCH = PA['end'][0] - 0.02
def plate_outline():
    c = unary_union([Point(-P / 2, 0).buffer(LOBE, 64), Point(P / 2, 0).buffer(LOBE, 64), box(-P / 2, -WAIST, P / 2, WAIST)])
    return c.buffer(-1.0, 64).buffer(1.0, 64).buffer(1.2, 64).buffer(-1.2, 64)
def slot(sign):   # keyhole in plate local coords; sign +1: slot at +x (plate A), -1: slot at -x (plate B)
    xw, xn = sign * (P / 2 - 2 * D), sign * (P / 2)
    return unary_union([Point(xw, 0).buffer(R_WIDE, 64), LineString([(xw, 0), (xn, 0)]).buffer(HW_NARROW, 32)])
PLATE = plate_outline(); SLOT_A = slot(+1); SLOT_B = slot(-1)
VO = json.load(open('vo/vo.json')); Dv = [v['dur'] for v in VO]
T = dict(vo0=0.15, cutIn=2.9, s1=2.9, vo1=3.1)
T['s2'] = round(T['vo1'] + Dv[1] + 0.3, 2); T['vo2'] = T['s2'] + 0.15
T['pullA'] = T['vo2'] + 1.4; T['pullB'] = T['vo2'] + 3.4
T['s3'] = round(T['vo2'] + Dv[2] + 0.3, 2); T['vo3'] = T['s3'] + 0.15
T['low'] = T['vo3'] + 2.2                                   # camera finished moving to the low side view
T['tugA'] = T['vo3'] + 2.7; T['tugB'] = T['vo3'] + 3.1; T['tug2A'] = T['vo3'] + 4.3; T['tug2B'] = T['vo3'] + 4.7
T['s4'] = round(T['vo3'] + Dv[3] + 0.3, 2); T['vo4'] = T['s4'] + 0.15
T['sqA'] = T['vo4'] + 0.6; T['sqB'] = T['vo4'] + 2.2; T['liftA'] = T['vo4'] + 3.4; T['liftB'] = T['vo4'] + 4.9
T['ans'] = round(T['vo4'] + Dv[4] + 0.3, 2); T['vo5'] = T['ans'] + 0.2
T['dropA'] = T['ans'] + 0.1; T['dropB'] = T['ans'] + 0.7; T['rpA'] = T['ans'] + 1.0; T['rpB'] = T['ans'] + 1.8
T['back'] = round(T['ans'] + 3.0, 2)
LOOP = round(T['back'] + 1.5, 2)
T['relA'] = LOOP - 0.75; T['relB'] = LOOP - 0.05            # loop: squeeze (arrows) + plate A starts to lift = the first frame
H = dict(dropA=0.0, dropB=0.3, pullA=0.35, pullB=0.85, tugA=1.35, tugB=1.65, hold=1.65)
HOOK_LIFT = 3.0
def sm(u): u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)
def ramp(t, a, b): return sm((t - a) / (b - a)) if b > a else float(t >= a)
def bump(t, a, b, w): return ramp(t, a, a + w) * (1 - ramp(t, b - w, b))
def state(t):
    """s, yA, yC, yB, shake, shot. Causes: pull arrows (s up), squeeze arrows (s down), the hand/arrow lifting plate A, gravity drops it."""
    sh = 0.0
    if t < T['cutIn']:                       # hook: plate A drops in (open), the chain is pulled -> locks; tug up -> blocked
        yA = HOOK_LIFT * (1 - ramp(t, H['dropA'], H['dropB']))
        s = S_OPEN + 2 * D * ramp(t, H['pullA'], H['pullB'])
        yA += GAP * bump(t, H['tugA'], H['tugB'] + 0.25, 0.15)
        if H['pullB'] <= t < H['pullB'] + 0.25 or H['hold'] <= t < H['hold'] + 0.25: sh = 1.0
        return s, yA, 0.0, 0.0, sh, 0
    if t < T['s2']:                          # step 1: exploded, then assembled at the wide ends
        e = 1 - ramp(t, T['vo1'] + 2.6, T['s2'] - 0.15)
        return S_OPEN, 12.0 * e, 10.0 * e, -10.0 * e, 0.0, 1
    if t < T['s3']:                          # step 2: pull -> pins slide to the narrow ends
        s = S_OPEN + 2 * D * ramp(t, T['pullA'], T['pullB']); sh = 1.0 if T['pullB'] <= t < T['pullB'] + 0.25 else 0.0
        return s, 0.0, 0.0, 0.0, sh, 2
    if t < T['s4']:                          # step 3: under pull, tug plate A up: it rises GAP and stops on the pin end
        yA = GAP * (bump(t, T['tugA'], T['tugB'] + 0.35, 0.15) + bump(t, T['tug2A'], T['tug2B'] + 0.35, 0.15))
        sh = 1.0 if (T['tugB'] <= t < T['tugB'] + 0.25) or (T['tug2B'] <= t < T['tug2B'] + 0.25) else 0.0
        return S_LOCK, yA, 0.0, 0.0, sh, 3
    if t < T['ans']:                         # step 4: squeeze -> wide ends, then plate A lifts off
        s = S_LOCK - 2 * D * ramp(t, T['sqA'], T['sqB'])
        return s, 14.0 * ramp(t, T['liftA'], T['liftB']), 0.0, 0.0, 0.0, 4
    if t < T['back']:                        # payoff: plate A drops back, pull -> locks
        yA = 14.0 * (1 - ramp(t, T['dropA'], T['dropB'])); s = S_OPEN + 2 * D * ramp(t, T['rpA'], T['rpB'])
        sh = 1.0 if T['rpB'] <= t < T['rpB'] + 0.25 else 0.0
        return s, yA, 0.0, 0.0, sh, 5
    s = S_LOCK - 2 * D * ramp(t, T['relA'], T['relA'] + 0.45); yA = HOOK_LIFT * ramp(t, T['relA'] + 0.4, T['relB'])
    return s, yA, 0.0, 0.0, 0.0, 6
rows = []; N = int(round(LOOP * FPS))
for i in range(N + 1):
    t = i / FPS; s, yA, yC, yB, sh, shot = state(t); rows.append([round(t, 4), round(s, 5), round(yA, 4), round(yC, 4), round(yB, 4), sh, shot])
# ---------------- HARD GATE 5.2 checks: a pin section may only cross a plate's thickness where it lies inside that plate's hole ----------------
def ov(a, b): return min(a[1], b[1]) - max(a[0], b[0]) > 1e-6
bad = []
for r in rows:
    t, s, yA, yC, yB = r[:5]
    xA, xB = -s / 2 + P / 2, s / 2 - P / 2                      # plate centres (world x)
    yPA = (YA0 + yC + yA, YA1 + yC + yA); yPB = (YB0 + yC + yB, YB1 + yC + yB)
    pinB_x = s / 2; pinA_x = -s / 2                              # pin B moves with plate B / right chain end, pin A with plate A / left chain end
    for part, (y0, y1) in PB.items():
        rr = R_NECK if part == 'neck' else R_PIN; y0 += yC + yB; y1 += yC + yB
        if ov((y0, y1), yPA) and not SLOT_A.buffer(1e-6).contains(Point(pinB_x - xA, 0).buffer(rr, 48)): bad.append(('pin B ' + part + ' in plate A', t))
        for (i0, i1) in YI:                                      # inner plates / roller of the right chain end (bore R_BORE, coaxial)
            if ov((y0, y1), (i0 + yC, i1 + yC)) and rr > R_BORE: bad.append(('pin B in bore', t))
    for part, (y0, y1) in PA.items():
        rr = R_NECK if part == 'neck' else R_PIN; y0 += yC + yA; y1 += yC + yA
        if ov((y0, y1), yPB) and not SLOT_B.buffer(1e-6).contains(Point(pinA_x - xB, 0).buffer(rr, 48)): bad.append(('pin A ' + part + ' in plate B', t))
    if yPB[0] < BENCH - 1e-6 or PA['end'][0] + yC + yA < BENCH - 1e-6: bad.append(('into bench', t))
    if not (S_OPEN - 1e-6 <= s <= S_LOCK + 1e-6): bad.append(('s range', t))
# lock test: at s = S_LOCK the pin end cannot pass plate A's slot (blocked), at S_OPEN it can
blocked = not SLOT_A.contains(Point(P / 2, 0).buffer(R_PIN)); passes = SLOT_A.contains(Point(P / 2 - 2 * D, 0).buffer(R_PIN))
loopok = all(abs(a - b) < 1e-3 for a, b in zip(rows[0][1:5], rows[-1][1:5]))
G = dict(FPS_K=FPS, LOOP=LOOP, T=T, HOOK=H, P=P, D=D, R=dict(pin=R_PIN, neck=R_NECK, wide=R_WIDE, hw=HW_NARROW, roll=R_ROLL, bore=R_BORE),
         Y=dict(B=[YB0, YB1], I=YI, R=YR, A=[YA0, YA1], PB=PB, PA=PA, bench=BENCH, gap=GAP),
         PLATE=[list(map(lambda v: round(v, 3), p)) for p in PLATE.exterior.coords],
         SLOT_A=[list(map(lambda v: round(v, 3), p)) for p in SLOT_A.exterior.coords], SLOT_B=[list(map(lambda v: round(v, 3), p)) for p in SLOT_B.exterior.coords],
         VO_AT=[T['vo0'], T['vo1'], T['vo2'], T['vo3'], T['vo4'], T['vo5']])
json.dump(G, open('geom.json', 'w'), indent=1); json.dump(rows, open('kin.json', 'w'))
print('T', {k: round(v, 2) for k, v in T.items()}, 'LOOP', LOOP)
print('pin end %.1f mm vs narrow end %.1f mm vs wide end %.1f mm | blocked at lock: %s, passes at the wide end: %s | loop closes: %s' % (2 * R_PIN, 2 * HW_NARROW, 2 * R_WIDE, blocked, passes, loopok))
print('checks:', 'PASS' if not bad and blocked and passes and loopok else 'FAIL %d %s' % (len(bad), bad[:5]))

# p125 mechanical pencil: geometry + kinematics + HARD GATE 5.2 checks. Units mm (mechanism drawn ~2-3x bigger than a real 0.5 mm pencil; the barrel is real size).
# Cutaway world: pencil axis = +x toward the tip, cut plane z = 0, camera on +z. x = 0 is the front face of the fixed seat (the ring's rest stop).
# Rows (1/120 s): [t, c, r, Lt, d, btn, Le, shake, shot]
#   c = chuck front x, r = ring rear x, Lt = lead tip x (cutaway), d = jaw opening at the jaw front (radial mm),
#   btn = button travel (exterior, mm), Le = lead tip x (exterior, local), shake 0/1, shot 0 = exterior, 1 = cutaway
import json, math
FPS = 120
G_FEED, E_OPEN = 2.0, 2.0          # ring travel to the stop (= lead fed per click, drawn bigger) and extra chuck travel that opens the jaws
R_LEAD = 0.7
JAW_L, TAPER_L, R_BODY, R_FRONT = 7.0, 4.0, 1.3, 2.0     # finger length (root at c-7), taper length, chuck body radius, taper radius at the jaw front
RING_L, RING_IN, RING_OUT = 2.2, 2.02, 3.2
RING_FRONT_OFF = 0.2              # at rest the ring front sits 0.2 behind the chuck front
SEAT = (-2.0, 0.0, 1.45, 3.6)     # x0, x1, inner r, outer r (fixed)
STOP = (4.2, 5.4, 2.6, 3.6)       # shoulder in the tip: ring stops when its front reaches 4.2
BAR_IN, BAR_OUT = 3.6, 4.6
CONE = [(5.4, 3.0), (9.2, 1.9)]   # tip bore after the shoulder (x, r), linear
RUB = (9.2, 11.0, 0.70, 1.9)      # rubber lead grip (x0, x1, inner r, outer r)
BORE2 = (11.0, 13.2, 1.1)
PIPE = (11.6, 23.2, 0.75, 1.05)   # guide pipe (x0, x1, inner, outer)
CONE_OUT = [(-1.0, 4.6), (2.0, 4.6), (13.2, 1.6)]
FLANGE = (-16.0, -14.0, 3.0)      # on the chuck, relative to c
BODY_BACK = -24.0                 # chuck body back end, relative to c (lead tube behind)
SPRING = dict(R=2.3, wire=0.5, turns=6)
C0 = RING_L + RING_FRONT_OFF      # chuck front at rest (ring rear at 0)
LC0 = 24.6                         # lead tip at the start of the cutaway (1.4 mm out of the pipe)
LE0 = 24.4                         # exterior lead tip at t = 0

def taper(xr):                     # chuck outer radius (closed) at xr = x - c
    if xr < -TAPER_L: return R_BODY
    return R_BODY + (R_FRONT - R_BODY) * (xr + TAPER_L) / TAPER_L
def allowed(rel):                  # largest jaw opening the ring allows at this ring position (outer jaw surface <= ring inner - 0.02)
    xr = -RING_FRONT_OFF - rel     # ring front relative to the chuck (max radius point inside the ring span)
    room = (RING_IN - 0.02) - taper(xr)
    return max(0.0, room * JAW_L / (xr + JAW_L))
def delta(rel):
    if rel < 0.06: return 0.0
    return max(0.0, min(0.5, allowed(rel) - 0.012))

VO = json.load(open('vo/vo.json')); D = [v['dur'] for v in VO]
T = dict(vo0=0.15); T['cutIn'] = 2.7; T['s1'] = T['cutIn']; T['vo1'] = T['s1'] + 0.15
T['s2'] = round(T['vo1'] + D[1] + 0.3, 2); T['vo2'] = T['s2'] + 0.15
T['fA'] = T['vo2'] + 0.9; T['fB'] = T['vo2'] + 2.9                      # feed: chuck + ring + lead forward until the ring hits the stop
T['s3'] = round(T['vo2'] + D[2] + 0.3, 2); T['vo3'] = T['s3'] + 0.15
T['oA'] = T['vo3'] + 0.7; T['oB'] = T['vo3'] + 2.4                      # open: chuck alone forward, jaws spring open
T['s4'] = round(T['vo3'] + D[3] + 0.3, 2); T['vo4'] = T['s4'] + 0.15
T['s5'] = round(T['vo4'] + D[4] + 0.25, 2); T['vo5'] = T['s5'] + 0.1
T['rA'] = T['vo4'] + 0.9; T['rB'] = T['vo5'] + 1.5                      # return: spring pulls chuck (+ ring) back, lead held by the rubber grip
T['ans'] = round(T['vo5'] + D[5] + 0.3, 2); T['vo6'] = T['ans'] + 0.15
T['pA'] = T['ans'] + 0.35; T['pB'] = T['ans'] + 1.0; T['qB'] = T['ans'] + 1.4; T['zA'] = T['ans'] + 1.7; T['zB'] = T['ans'] + 2.7   # replay click
T['back'] = round(T['ans'] + 3.1, 2)
LOOP = round(T['back'] + 1.6, 2)
H = dict(c1=0.45, c2=1.45)        # exterior clicks (button down 0.22 s, up 0.2 s)
VO_AT = [T['vo0'], T['vo1'], T['vo2'], T['vo3'], T['vo4'], T['vo5'], T['vo6']]

def sm(u): u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)
def ramp(t, a, b): return sm((t - a) / (b - a))
def cycle(t, fA, fB, oA, oB, zA, zB):
    """one click in the cutaway: returns (dc, dr, dLead) offsets from rest"""
    if t < fA: return 0, 0, 0
    if t < fB: u = ramp(t, fA, fB); return G_FEED * u, G_FEED * u, G_FEED * u
    if t < zA: u = ramp(t, oA, oB); return G_FEED + E_OPEN * u, G_FEED, G_FEED
    p = ramp(t, zA, zB) * (G_FEED + E_OPEN)
    return G_FEED + E_OPEN - p, max(0.0, G_FEED - p), G_FEED
def ext_click(t, a):               # exterior button travel and lead step for a click starting at a
    if t < a: return 0.0, 0.0
    dn = ramp(t, a, a + 0.22) * (G_FEED + E_OPEN); up = ramp(t, a + 0.3, a + 0.5)
    btn = (G_FEED + E_OPEN) * (1 - up) if t >= a + 0.3 else dn
    lead = min(dn, G_FEED)
    return btn, lead
def state(t):
    sh = 0
    if t < T['cutIn'] or t >= T['back']:
        if t >= T['back']: return C0, 0.0, LC0, 0.0, 0.0, LE0, 0, 0
        b1, l1 = ext_click(t, H['c1']); b2, l2 = ext_click(t, H['c2'])
        for a in (H['c1'], H['c2']):
            if a + 0.1 <= t < a + 0.3: sh = 1
        return C0, 0.0, LC0, 0.0, b1 + b2, LE0 + l1 + l2, sh, 0
    dc, dr, dl = cycle(t, T['fA'], T['fB'], T['oA'], T['oB'], T['rA'], T['rB'])
    if T['fB'] <= t < T['fB'] + 0.25: sh = 1
    if t >= T['ans']:
        dc2, dr2, dl2 = cycle(t, T['pA'], T['pB'], T['pB'] + 0.05, T['qB'], T['zA'], T['zB']); dc, dr, dl = dc2, dr2, G_FEED + dl2
        if T['pB'] <= t < T['pB'] + 0.25: sh = 1
    c, r = C0 + dc, dr; rel = c - C0 - r
    return c, r, LC0 + dl, delta(rel), 0.0, LE0, sh, 1

rows = []; N = int(round(LOOP * FPS))
for i in range(N + 1):
    t = i / FPS; s = state(min(t, LOOP - 1e-6)); rows.append([round(t, 4)] + [round(v, 4) if isinstance(v, float) else v for v in s])

# ---------------- HARD GATE 5.2 checks over the whole loop ----------------
def cone_r(x):
    (x0, r0), (x1, r1) = CONE
    if x <= x0: return STOP[2] if x >= STOP[0] else BAR_IN
    if x >= x1: return r1
    return r0 + (r1 - r0) * (x - x0) / (x1 - x0)
spring_solid = (SPRING['turns'] + 2) * SPRING['wire']
err = []; prev = None
for row in rows:
    t, c, r, Lt, d, btn, Le, sh, shot = row
    rel = c - C0 - r
    if rel < -1e-6: err.append((t, 'chuck behind its seat in the ring'))
    # 1 ring never passes through the jaws (outer jaw surface inside the ring span)
    for k in range(21):
        x = r + RING_L * k / 20; xr = x - c
        if xr > 0 or xr < -JAW_L: continue
        rj = taper(xr) + d * (xr + JAW_L) / JAW_L
        if rj > RING_IN + 1e-6: err.append((t, f'jaw through ring {rj:.3f}')); break
    # 2 ring between the seat and the stop, inside the barrel
    if r < SEAT[1] - 1e-6 or r + RING_L > STOP[0] + 1e-6: err.append((t, f'ring out of travel {r:.3f}'))
    # 3 ring cannot pass the shoulder (outer > hole) and the open jaw front clears the shoulder + cone bore
    assert RING_OUT > STOP[2] and RING_OUT < BAR_IN
    for k in range(41):
        x = c - JAW_L + JAW_L * k / 40; xr = x - c; rj = taper(xr) + d * (xr + JAW_L) / JAW_L
        if x >= STOP[0] and rj > cone_r(x) - 0.05: err.append((t, f'jaw hits the tip bore at x={x:.2f}')); break
    if c > RUB[0] - 0.3: err.append((t, 'chuck reaches the rubber grip'))
    # 4 lead: gripped (d == 0) -> moves with the chuck; open -> held by the rubber grip (does not move)
    if prev is not None:
        dLt = Lt - prev[3]; dc = c - prev[1]
        if shot == 1 and prev[8] == 1:
            if abs(rel) < 1e-6 and abs((r - prev[2]) - dc) < 1e-9 and abs(dLt - dc) > 1e-3: err.append((t, f'lead slips in closed jaws {dLt:.4f} vs {dc:.4f}'))
            if d > 0 and abs(dLt) > 1e-6: err.append((t, 'lead moves while the jaws are open'))
            if abs(dLt) > 1e-6 and not (dc > 0): err.append((t, 'lead moves without the chuck pushing'))
    # 5 spring between the seat and the flange, never shorter than solid
    L = SEAT[0] - (c + FLANGE[1])
    if L < spring_solid + 0.3: err.append((t, f'spring solid {L:.2f}'))
    # 6 lead stays inside the rubber grip + pipe (radius) and its tip is out of the pipe
    if Lt < PIPE[1] + 0.5: err.append((t, 'lead tip inside the pipe'))
    prev = row
assert R_LEAD <= RUB[2] + 1e-6 and R_LEAD < PIPE[2] and R_LEAD < SEAT[2]
assert SPRING['R'] + SPRING['wire'] / 2 < BAR_IN and SPRING['R'] - SPRING['wire'] / 2 > R_BODY and FLANGE[2] < BAR_IN
# loop closes: first and last rows equal (exterior, lead at LE0, button up)
first, last = rows[0], rows[-1]
if any(abs(a - b) > 1e-3 for a, b in zip(first[1:], last[1:])): err.append(('loop', first, last))
print('LOOP', LOOP, 'T', {k: round(v, 2) for k, v in T.items()})
print('max jaw opening', max(r[4] for r in rows), 'spring min', round(min(SEAT[0] - (r[1] + FLANGE[1]) for r in rows), 2), 'solid', spring_solid)
print('CHECKS', 'PASS' if not err else f'FAIL {len(err)}: {err[:6]}')
json.dump(rows, open('kin.json', 'w'))
json.dump(dict(LOOP=LOOP, T=T, HOOK=H, VO_AT=VO_AT, FPS_K=FPS, G=G_FEED, E=E_OPEN, RL=R_LEAD, JAW_L=JAW_L, TAPER_L=TAPER_L, RB=R_BODY, RF=R_FRONT,
               RING=[RING_L, RING_IN, RING_OUT], SEAT=SEAT, STOP=STOP, BAR=[BAR_IN, BAR_OUT], CONE=CONE, RUB=RUB, BORE2=BORE2, PIPE=PIPE, CONE_OUT=CONE_OUT,
               FLANGE=FLANGE, BODY_BACK=BODY_BACK, SPRING=SPRING, C0=C0, LC0=LC0, LE0=LE0), open('geom.json', 'w'), indent=1)

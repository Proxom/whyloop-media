# p108 carabiner "CAN THE ROPE / GET OUT?" kinematics + HARD GATE 5.2 checks. Units mm, s. 2D in the carabiner plane (local xy);
# the rope runs along local z, so in the plane it is a circle. Local frame: gate hinge pivot H=(20,-34), gate closed = straight up to the nose.
# The scene rotates the whole carabiner 180 deg about z (hinge at the top, nose + rope basket at the bottom).
# Gate = capsule from H along u(theta) = (-sin, cos), radius RG, tip centre at GL. theta > 0 = swings IN (toward the spine).
# The spring (plunger inside the gate, offset E from the axis, pressing on the seat bar A below the pivot) always pushes theta -> 0.
# Rows: [t, theta_deg, rope_x, rope_y, plunger_ext, cut]
import json, math
FPS_K = 120
VO = [d['dur'] for d in json.load(open('vo/vo.json'))]
T = dict(vo0=0.15, hkA=0.25, hkB=1.55, cutIn=2.2, vo1=2.45, s1=2.3, cutA=2.5, cutB=3.3, pushA=3.6, pushB=8.1, s2=8.2, vo2=8.4, slowA=8.2, slowB=12.2,
         s3=12.9, vo3=13.1, pullA=14.0, pullB=15.0, tugA=15.2, tugB=17.0, ans=18.3, vo4=18.5, uncA=18.3, uncB=19.1)
LOOP = 22.5
starts = [T['vo0'], T['vo1'], T['vo2'], T['vo3'], T['vo4']]; nxt = [T['cutIn'], T['s2'], T['s3'], T['ans'], LOOP - 0.6]
for i in range(5): assert starts[i] + VO[i] < nxt[i], ('VO overlap', i, round(starts[i] + VO[i], 2), nxt[i])
G = dict(H=[20.0, -34.0], GL=65.5, RG=4.5, RF=5.5, RR=5.0, E=-3.8, A=5.0, PL_R=0.55,
         NOSE=[14.5, 36.2, 31.5, 47.0], LIP=[27.3, 29.4, 31.5, 36.2], SEAT=[13.0, -41.5, 27.0, -39.0])
# frame centreline (open D, from the nose end round the spine to the hinge end)
CP = [(20, 42), (20, 47), (18, 54), (10, 61), (0, 63.5), (-12, 62), (-21, 55), (-25.5, 44), (-26.5, 30), (-26.5, 0), (-26, -25), (-24, -40), (-17, -50), (-6, -55), (6, -54.5), (15, -49), (19.5, -42), (20, -38)]
def catmull(P, n=14):
    out = []; Q = [P[0]] + P + [P[-1]]
    for i in range(1, len(Q) - 2):
        p0, p1, p2, p3 = Q[i - 1], Q[i], Q[i + 1], Q[i + 2]
        for k in range(n):
            s = k / n; s2, s3 = s * s, s * s * s
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * s + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * s2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * s3) for j in range(2)))
    out.append(P[-1]); return out
FR = catmull(CP)
H = G['H']
def u(th): return (-math.sin(th), math.cos(th))
def seg_dist(p, a, b):
    ax, ay = a; bx, by = b; px, py = p; dx, dy = bx - ax, by - ay; L2 = dx * dx + dy * dy
    s = max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / L2)); return math.hypot(px - ax - s * dx, py - ay - s * dy)
def gate_seg(th): uu = u(th); return (H, (H[0] + G['GL'] * uu[0], H[1] + G['GL'] * uu[1]))
def rope_gate(c, th): a, b = gate_seg(th); return seg_dist(c, a, b) - G['RG'] - G['RR']
def rect_dist(c, R):
    x0, y0, x1, y1 = R; dx = max(x0 - c[0], 0, c[0] - x1); dy = max(y0 - c[1], 0, c[1] - y1); return math.hypot(dx, dy)
def frame_dist(c): return min(seg_dist(c, FR[i], FR[i + 1]) for i in range(len(FR) - 1))
# rope path (outside -> pushes the gate in -> slips past the tip under the nose -> rests inside -> pulled back out against the gate)
P_IN = [(44, 10), (28, 22.5), (17, 28.2), (9, 31.0), (3, 32.6), (-2, 35.0), (-6, 38.5)]
def path_pt(P, s):
    L = [math.dist(P[i], P[i + 1]) for i in range(len(P) - 1)]; tot = sum(L); d = s * tot
    for i, l in enumerate(L):
        if d <= l or i == len(L) - 1: f = min(1, d / l); return (P[i][0] + (P[i + 1][0] - P[i][0]) * f, P[i][1] + (P[i + 1][1] - P[i][1]) * f)
        d -= l
def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
REST = P_IN[-1]; PULL = (20 - G['RG'] - G['RR'] - 0.05, 18.0)
PD = ((PULL[0]-REST[0]), (PULL[1]-REST[1])); _l = math.hypot(*PD); PD = (PD[0]/_l, PD[1]/_l)
def tug(t):   # two tugs in step 3: the rope eases 3.5 mm back off the gate and slams into it again
    if not (T['tugA'] <= t < T['tugB']): return 0.0
    x = (t - T['tugA']) / (T['tugB'] - T['tugA']) * 2; x -= math.floor(x); return 3.5 * math.sin(math.pi * x) ** 2
def rope(t):
    if t < T['cutIn']: return path_pt(P_IN, ease((t - T['hkA']) / (T['hkB'] - T['hkA'])))
    if t < T['pullA']: return path_pt(P_IN, ease((t - T['pushA']) / (T['pushB'] + 0.9 - T['pushA'])))
    if t < T['ans'] + 0.6:
        f = ease((t - T['pullA']) / (T['pullB'] - T['pullA'])); b = tug(t); return (REST[0] + (PULL[0] - REST[0]) * f - PD[0] * b, REST[1] + (PULL[1] - REST[1]) * f - PD[1] * b)
    f = ease((t - T['ans'] - 0.6) / 1.6); return (PULL[0] + (REST[0] - PULL[0]) * f, PULL[1] + (REST[1] - PULL[1]) * f)
def rate(t):   # spring closing speed limit (deg/s): fast snap in the hook, slow motion in step 2
    return 260.0 if t < T['cutIn'] else (32.0 if T['slowA'] - 0.6 <= t < T['slowB'] else 200.0)
def clear(c, th): return rope_gate(c, th) >= 0.04
TH_MIN = -math.asin((G['LIP'][0] - G['RG'] - H[0]) / G['GL'])   # gate swung out until the tip touches the lip (negative = outward)
_y = 18.0; PULL = (H[0] + (_y - H[1]) * math.tan(-TH_MIN) - G['RG'] - G['RR'] - 0.06, _y)   # rope ends pressed on the gate when it rests on the lip
PD = ((PULL[0]-REST[0]), (PULL[1]-REST[1])); _l = math.hypot(*PD); PD = (PD[0]/_l, PD[1]/_l)
rows = []; th = 0.0; dt = 1 / FPS_K / 8; t = 0.0; n = int(LOOP * FPS_K) + 2; out_i = 0
while out_i < n:
    tt = out_i / FPS_K
    while t < tt - 1e-12:
        t = min(tt, t + dt); c = rope(t)
        if t < T['cutIn'] + 1e-9 and t + dt > T['cutIn'] and False: pass
        # rope pushes: open just enough (gate in contact)
        inside = (c[0] - H[0]) * math.cos(th) + (c[1] - H[1]) * math.sin(th) < 0   # rope on the spine side of the gate axis
        if not clear(c, th) and inside:   # rope pushes from inside: gate swings OUT until the lip stops it
            lo, hi = th, TH_MIN
            assert clear(c, hi), ('lip cannot stop it / rope in gate', t)
            for _ in range(40):
                mid = (lo + hi) / 2
                if clear(c, mid): hi = mid
                else: lo = mid
            th = hi
        elif not clear(c, th):
            lo, hi = th, 60.0 * math.pi / 180
            assert clear(c, hi), ('rope cannot pass', t)
            for _ in range(40):
                mid = (lo + hi) / 2
                if clear(c, mid): hi = mid
                else: lo = mid
            th = hi
        else:  # spring closes, limited by rate and blocked by the rope (no sweeping through it)
            tgt = max(0.0, th - rate(t) * math.pi / 180 * dt) if th >= 0 else min(0.0, th + rate(t) * math.pi / 180 * dt)
            if clear(c, tgt): th = tgt
            else:
                lo, hi = tgt, th
                for _ in range(40):
                    mid = (lo + hi) / 2
                    if clear(c, mid): hi = mid
                    else: lo = mid
                th = hi
    if abs(tt - T['cutIn']) < 1e-9: th = 0.0   # flash cut: reset to the start pose (rope outside, gate shut)
    c = rope(tt)
    s = (G['A'] + G['E'] * math.sin(th)) / math.cos(th)   # plunger tip distance below the pivot along the gate axis
    cut = 0.0 if tt < T['cutA'] else (ease((tt - T['cutA']) / (T['cutB'] - T['cutA'])) if tt < T['uncA'] else 1 - ease((tt - T['uncA']) / (T['uncB'] - T['uncA'])))
    rows.append([round(tt, 5), th * 180 / math.pi, c[0], c[1], s, cut]); out_i += 1
# ---- HARD GATE 5.2 checks over the whole loop ----
mx = max(r[1] for r in rows)
for r in rows:
    tt, thd, x, y, s, _ = r; th = thd * math.pi / 180; c = (x, y)
    assert thd >= TH_MIN * 180 / math.pi - 1e-9 and thd < 40, ('gate angle', tt, thd)
    assert rope_gate(c, th) >= 0.0, ('rope in gate', tt)
    assert frame_dist(c) >= G['RR'] + G['RF'] + 0.1, ('rope in frame', tt, c)
    for R in (G['NOSE'], G['LIP'], G['SEAT']): assert rect_dist(c, R) >= G['RR'] + 0.1, ('rope in nose/lip/seat', tt, c, R)
    a, b = gate_seg(th)
    for i in range(len(FR) - 1):   # gate vs frame tube, away from the hinge fork
        if math.dist(FR[i], H) < 13: continue
        assert seg_dist(FR[i], a, b) >= G['RG'] + G['RF'] - 1e-6 or math.dist(FR[i], b) < 11.5, ('gate in frame', tt, FR[i])
    tip_top = b[1] + G['RG']; assert tip_top <= G['NOSE'][1] + 1e-6, ('tip in nose', tt)
    assert rect_dist(b, G['LIP']) >= G['RG'] - 0.02, ('tip in lip', tt, rect_dist(b, G['LIP']))
    assert rect_dist(b, G['NOSE']) >= G['RG'] + 0.15 - 1e-6 or tip_top <= G['NOSE'][1], ('tip in nose block', tt)
    assert G['SEAT'][3] <= H[1] - G['A'] + 1e-9 and H[1] - G['RG'] > G['SEAT'][3]   # rounded gate end clears the seat bar
    assert s > 0 and s <= G['A'] + 0.2   # plunger pushed in when open; at most 0.2 mm past rest in the (drawn-bigger) outward play
# the nose blocks outward motion: closed gate's outer face is 0.3 mm from the lip, tip top 0.2 mm under the nose
assert abs(H[1] + G['GL'] + G['RG'] - G['NOSE'][1]) < 0.21 and G['LIP'][1] < H[1] + G['GL']   # lip overlaps the outside of the tip
# nothing moves without a cause: the gate opens only while the rope touches it
for a, b in zip(rows, rows[1:]):
    if abs(b[1]) > abs(a[1]) + 1e-6: assert rope_gate((b[2], b[3]), b[1] * math.pi / 180) < 0.1, ('gate opened without the rope', b[0])
# the rope ends inside (gate shut) before step 2 is over, and step 3 pull leaves the gate shut
assert max(r[1] for r in rows if T['slowB'] - 1 <= r[0] < LOOP) < 1e-6
comp = G['A'] - min(r[4] for r in rows)
G.update(TH_MIN=TH_MIN * 180 / math.pi, LOOP=LOOP, T=T, FPS_K=FPS_K, FR=FR, PULL=PULL, REST=REST, P0=P_IN[0])
json.dump(G, open('geom.json', 'w'), indent=1); json.dump(rows, open('kin.json', 'w'))
closeT = [r[0] for a, r in zip(rows, rows[1:]) if a[1] > 0.5 and r[1] <= 0.5]
print('kin PASS: max gate %.1f deg, plunger travel %.2f mm, gate shut at %s, rows %d' % (mx, comp, [round(x, 2) for x in closeT], len(rows)))

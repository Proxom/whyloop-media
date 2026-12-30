# p130 truck spring brake: geometry + kinematics + HARD GATE 5.2 checks. Units mm. Simplified, drawn bigger.
# Front view, xy plane, camera on +z. Drum centre (0,0). S-cam at C=(0,150) turns CCW (+theta) when the rod pushes the lever tip left.
# Lever (slack adjuster) from C pointing up, length LA. Rod horizontal: plate (in the chamber) at x = tip.x + LR. Spring between plate and the chamber's rear wall.
# Air in the pocket between the chamber's front wall and the plate pushes the plate right (holds the spring); below ~60 psi the spring wins.
# Shoes pivot on anchor pins at the bottom; return spring pulls them onto the cam; rollers on the shoe tips ride the cam; linings stop on the drum.
# Rows (1/120 s): [t, theta, uR, uL, drum(deg), psi, shot, contact]   shot 0 = outside view, 1 = cut view
import json, math
from shapely.geometry import Polygon, Point
from shapely.affinity import rotate, scale
from shapely.ops import unary_union
FPS = 120; DT = 1 / FPS
RD, RO = 200.0, 222.0                  # drum inner / outer radius
RL, LT = 194.0, 16.0                   # lining outer radius (6 mm gap, drawn bigger), lining thickness
RW0, RW1 = 150.0, RL - LT              # shoe web radii
C = (0.0, 150.0); LA = 155.0; LR = 175.0
AR = (32.0, -160.0)                    # right anchor pin (left = mirror)
ROL = (36.0, 150.0); RR = 11.0         # right roller centre, radius
XF, XFI, XRI, XRO, YC, RCH = 95.0, 103.0, 340.0, 348.0, 305.0, 96.0   # chamber: front wall outer/inner, rear wall inner/outer, axis y, outer radius
PT = 10.0                              # plate thickness
def P(c, r, a0, a1, n=60): return [(c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), c[1] + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
def sector(r0, r1, a0, a1, n=80): return Polygon(P((0, 0), r1, a0, a1, n) + P((0, 0), r0, a1, a0, n))
lining0 = sector(RL - LT, RL, -60, 64)
web0 = unary_union([sector(RW0, RW1 + 0.5, -70, 72),
                    Polygon([(RW0 * math.cos(math.radians(72)), RW0 * math.sin(math.radians(72))), (RW1 * math.cos(math.radians(72)), RW1 * math.sin(math.radians(72))), (ROL[0] + 4, ROL[1] + 13), (ROL[0] - 6, ROL[1] + 9), (ROL[0] - 6, ROL[1] - 9), (ROL[0] + 6, ROL[1] - 10)]),
                    Polygon([(RW0 * math.cos(math.radians(-70)), RW0 * math.sin(math.radians(-70))), (RW1 * math.cos(math.radians(-70)), RW1 * math.sin(math.radians(-70))), (AR[0] + 6, AR[1] - 15), (AR[0] - 14, AR[1] - 6), (AR[0] - 10, AR[1] + 12)]),
                    Point(*AR).buffer(16, 48)]).buffer(0.5).buffer(-0.5).difference(Point(*AR).buffer(9.4, 48))
pin = Point(*AR).buffer(9, 48)
roller0 = Point(*ROL).buffer(RR, 48)
drum = Point(0, 0).buffer(RO, 256).difference(Point(0, 0).buffer(RD, 256))
# S-cam profile (one lobe per 180 deg, the cam turns CCW): radius seen in world direction psi = f(phi), phi = psi - theta; rollers sit at psi ~ 0 and 180.
def lobe(ph):                           # ph = (20 - phi) mod 180: rises as theta grows
    if ph < 10: u = ph / 10; return 18 + (24 - 0.42 * 10 - 18) * u * u * (3 - 2 * u)
    if ph < 55: return 24 + 0.42 * (ph - 20)
    if ph < 85: u = (ph - 55) / 30; e = u * u * (3 - 2 * u); return 24 + 0.42 * 35 + (18 - 24 - 0.42 * 35) * e
    return 18.0
cam_pts = []
for i in range(720):
    phi = i * 0.5; r = lobe((20 - phi) % 180); cam_pts.append((C[0] + r * math.cos(math.radians(phi)), C[1] + r * math.sin(math.radians(phi))))
cam0 = Polygon(cam_pts).buffer(1.2).buffer(-1.2)
def cam(th): return rotate(cam0, th, origin=C)
def shoeR(u): return rotate(web0, -u, origin=AR), rotate(lining0, -u, origin=AR), rotate(roller0, -u, origin=AR)
def mir(g): return scale(g, -1, 1, origin=(0, 0))
web0L, lining0L, roller0L, ARL = mir(web0), mir(lining0), mir(roller0), (-AR[0], AR[1])
def shoeL(u): return rotate(web0L, u, origin=ARL), rotate(lining0L, u, origin=ARL), rotate(roller0L, u, origin=ARL)
def u_needed(th, side):                 # smallest outward shoe angle with the roller clear of the cam (return spring pulls it onto the cam)
    cm = cam(th); f = shoeR if side == 'R' else shoeL
    lo, hi = -4.0, 8.0
    if f(lo)[2].intersection(cm).area < 1e-5: return lo
    for _ in range(34):
        mid = (lo + hi) / 2
        if f(mid)[2].intersection(cm).area < 1e-5: hi = mid
        else: lo = mid
    return hi
def u_drum(side):                       # outward angle where the lining just touches the drum
    f = shoeR if side == 'R' else shoeL; lo, hi = 0.0, 6.0
    for _ in range(34):
        mid = (lo + hi) / 2
        if f(mid)[1].intersection(drum).area < 1e-5: lo = mid
        else: hi = mid
    return lo
UDR, UDL = u_drum('R'), u_drum('L')
def th_contact():                       # cam angle where the first lining touches the drum
    lo, hi = 0.0, 40.0
    for _ in range(34):
        mid = (lo + hi) / 2
        if u_needed(mid, 'R') <= UDR and u_needed(mid, 'L') <= UDL: lo = mid
        else: hi = mid
    return lo
THC = th_contact(); TH_FREE = THC + 9.0           # the spring would go further if the drum weren't there
U_REST = (u_needed(0, 'R'), u_needed(0, 'L'))
print('drum contact u', round(UDR, 3), round(UDL, 3), 'theta contact', round(THC, 2), 'rest u', [round(x, 3) for x in U_REST])
def tip(th): a = math.radians(90 + th); return (C[0] + LA * math.cos(a), C[1] + LA * math.sin(a))
def plate_x(th): return tip(th)[0] + LR
ease = lambda u: u * u * (3 - 2 * u)
def lerp(t, t0, t1, a, b): u = ease(min(1, max(0, (t - t0) / (t1 - t0)))); return a + (b - a) * u
def th_of_p(p): return TH_FREE * min(1, max(0, (60 - p) / 40))    # spring vs air: starts winning below 60 psi, full stroke by 20 psi
def p_for_th(th): return 60 - 40 * th / TH_FREE
# ---------- timeline from the voiceover ----------
VO = json.load(open('vo/vo.json')); D = [v['dur'] for v in VO]; GAP = 0.3
T = {}; H = {}; VO_AT = [0.12]
H['pA'] = 1.07; H['pB'] = H['pA'] + 0.9                              # hook: air dumps fast, the spring slams the brake on
H['thud'] = None                                                     # set from the rows (first contact)
t = VO_AT[0] + D[0] + 0.05; VO_AT.append(t)                          # "Thud!" moved onto the real contact below
t += D[1] + 0.35
T['cutIn'] = t; T['s1'] = t; VO_AT.append(t + 0.3); t += 0.3 + D[2] + GAP
T['s2'] = t; VO_AT.append(t + 0.1); t += 0.1 + D[3] + GAP
T['s3'] = t; VO_AT.append(t + 0.1); t += 0.1 + D[4] + GAP
T['s4'] = t; VO_AT.append(t + 0.1); T['leakA'] = t + 0.3; T['leakB'] = t + 0.1 + D[5] - 0.5; t += 0.1 + D[5] + GAP
T['s5'] = t; VO_AT.append(t + 0.1); T['pushA'] = t + 0.35; T['thud'] = t + 0.1 + D[6] + 0.25; VO_AT.append(T['thud'])
t = T['thud'] + D[7] + GAP
T['ans'] = t; VO_AT.append(t + 0.1); T['fillA'] = t + 0.15; T['fillB'] = t + 1.0; T['dumpA'] = t + 1.9; T['dumpB'] = t + 2.6; t = t + 0.1 + D[8] + 0.6
T['back'] = t; T['refA'] = t + 0.2; T['refB'] = t + 1.1; LOOP = round(t + 2.2, 2)
def psi(t):                              # air pressure in the spring chamber
    if t < T['cutIn']: return lerp(t, H['pA'], H['pB'], 120, 0)
    if t < T['s4']: return 120.0
    if t < T['s5']: return lerp(t, T['leakA'], T['leakB'], 120, 61)
    if t < T['ans']:
        pc = p_for_th(THC); u = min(1, max(0, (t - T['pushA']) / (T['thud'] - T['pushA'])))
        if t <= T['thud']: return 61 + (pc - 61) * u ** 1.15
        return max(0, pc - 30 * (t - T['thud']))
    if t < T['back']:
        if t < T['dumpA']: return lerp(t, T['fillA'], T['fillB'], max(0, p_for_th(THC) - 30 * (T['ans'] - T['thud'])), 120)
        return lerp(t, T['dumpA'], T['dumpB'], 120, 0)
    return lerp(t, T['refA'], T['refB'], 0, 120)
OMEGA = 150.0                            # deg/s, wheel rolling slowly
rows = []; th = 0.0; drum_a = 0.0; w = OMEGA; prev = None
n = int(LOOP * FPS) + 1
for i in range(n):
    t = i * DT; p = psi(t); shot = 1 if T['cutIn'] <= t < T['back'] else 0
    tgt = th_of_p(p)
    th = min(tgt, THC) if tgt > th else tgt
    uR = max(u_needed(th, 'R'), -4); uL = max(u_needed(th, 'L'), -4)
    contact = 1 if th >= THC - 1e-6 else 0
    if contact: w = max(0.0, w - 1400 * DT)                       # lining friction stops the wheel
    elif th < 0.5: w = min(OMEGA, w + 260 * DT)                   # brakes off: rolls again
    drum_a += w * DT
    rows.append([round(t, 4), round(th, 4), round(uR, 4), round(uL, 4), round(drum_a, 3), round(p, 2), shot, contact])
# close the loop: the last segment's wheel angle must land on the start angle (mod 9 deg tread period)
end = rows[-1][4]; target = math.ceil(end / 36) * 36; k0 = int(T['refA'] * FPS)
span = rows[-1][4] - rows[k0][4]; fac = (target - rows[k0][4]) / span if span > 1 else 1
for r in rows[k0:]: r[4] = round(rows[k0][4] + (r[4] - rows[k0][4]) * fac, 3)
# ---------- HARD GATE 5.2 checks ----------
bad = 0; mingap = 9e9
for r in rows[::2]:
    th, uR, uL = r[1], r[2], r[3]; cm = cam(th)
    for (wb, ln, ro), A in ((shoeR(uR), AR), (shoeL(uL), ARL)):
        if ro.intersection(cm).area > 1e-3: bad += 1; print('roller-cam', r)
        if ln.intersection(drum).area > 1e-3: bad += 1; print('lining-drum', r)
        if wb.intersection(cm).area > 1e-3: bad += 1; print('web-cam', r)
        mingap = min(mingap, ln.distance(drum))
    wR, lR, _ = shoeR(uR); wL, lL, _ = shoeL(uL)
    if unary_union([wR, lR]).intersection(unary_union([wL, lL])).area > 1e-3: bad += 1; print('shoe-shoe', r)
    if wR.intersection(Point(*ARL).buffer(9)).area > 1e-3 or wL.intersection(Point(*AR).buffer(9)).area > 1e-3: bad += 1
    xp = plate_x(th)
    if xp < XFI + 0.5 or xp + PT > XRI - 120: bad += 1; print('plate travel', r, xp)
# chamber vs drum (static), lever tip vs drum, rod clear of the drum
chamber = Polygon([(XF, YC - RCH), (XRO, YC - RCH), (XRO, YC + RCH), (XF, YC + RCH)])
if chamber.intersection(Point(0, 0).buffer(RO)).area > 1e-3: bad += 1; print('chamber hits drum')
for r in rows[::10]:
    tp = tip(r[1])
    if Point(*tp).buffer(16).intersection(Point(0, 0).buffer(RO)).area > 1e-3: bad += 1; print('lever tip hits drum', r)
thuds = [b[0] for a, b in zip(rows, rows[1:]) if a[7] == 0 and b[7] == 1]
print('contact events', thuds, 'target', round(T['thud'], 2))
H['thud'] = thuds[0]; T['thud_real'] = thuds[1]; T['thud2'] = thuds[2]
VO_AT[1] = round(thuds[0] - 0.03, 3); VO_AT[7] = round(thuds[1] - 0.03, 3)
assert abs(thuds[1] - T['thud']) < 0.2, 'contact not on the Thud clip'
def at(t): return rows[min(len(rows) - 1, int(round(t * FPS)))]
print('LOOP', LOOP, 'T', {k: round(v, 2) for k, v in T.items()}, 'H', {k: round(v, 2) for k, v in H.items()})
print('rest: theta', at(T['s3'])[1], 'u', at(T['s3'])[2:4], 'plate', round(plate_x(at(T['s3'])[1]), 1), '| applied: theta', at(T['thud'] + 0.5)[1], 'u', at(T['thud'] + 0.5)[2:4], 'plate', round(plate_x(at(T['thud'] + 0.5)[1]), 1))
print('stroke mm', round(plate_x(0) - plate_x(THC), 1), 'wheel speeds: start', rows[1][4] - rows[0][4], 'end', rows[-1][4] - rows[-2][4], 'end angle', rows[-1][4], 'mod 36', rows[-1][4] % 36)
print('psi at leakB', at(T['leakB'])[5], 'at thud', at(T['thud'])[5], 'min lining gap', round(mingap, 3))
print('collisions', bad); assert bad == 0
print('KIN PASS')
json.dump(rows, open('kin.json', 'w'))
def ring(g): return [[round(x, 3), round(y, 3)] for x, y in g.exterior.coords]
def holes(g): return [[[round(x, 3), round(y, 3)] for x, y in h.coords] for h in g.interiors]
json.dump({'LOOP': LOOP, 'T': T, 'HOOK': H, 'VO_AT': VO_AT, 'FPS_K': FPS, 'RD': RD, 'RO': RO, 'RL': RL, 'LT': LT, 'C': C, 'LA': LA, 'LR': LR, 'AR': AR, 'ROL': ROL, 'RR': RR,
           'XF': XF, 'XFI': XFI, 'XRI': XRI, 'XRO': XRO, 'YC': YC, 'RCH': RCH, 'PT': PT, 'THC': THC,
           'web': ring(web0), 'webHoles': holes(web0), 'lining': ring(lining0), 'cam': ring(cam0)}, open('geom.json', 'w'), indent=0)

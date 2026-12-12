# p109 desk hole punch "HOW DOES IT CUT / A PERFECT CIRCLE?" kinematics + HARD GATE 5.2 checks. Units mm, s.
# Side section: x forward (toward the handle grip), y up, pin axis = x 0. Rows: [t, yb (pin bottom), phi_deg (lever), chad_y (chad bottom), housing_alpha]
import json, math
FPS_K = 120
VO = [d['dur'] for d in json.load(open('vo/vo.json'))]
T = dict(vo0=0.12, hpA=0.3, hpB=0.9, hfA=0.95, hfB=1.3, hrA=1.4, hrB=1.95, cutIn=2.4, s1=2.5, vo1=2.65, fadeA=3.9, fadeB=4.6, pressA=3.6, pressB=6.2,
         s2=6.4, vo2=6.55, shearA=8.55, shearB=12.4, fallA=12.55, fallB=13.4, s3=14.0, vo3=14.15, relA=14.6, relB=15.8, ans=17.9, vo4=18.05, unA=17.9, unB=18.7)
LOOP = 22.0
starts = [T['vo0'], T['vo1'], T['vo2'], T['vo3'], T['vo4']]; nxt = [T['cutIn'], T['s2'], T['s3'], T['ans'], LOOP - 0.6]
for i in range(5): assert starts[i] + VO[i] < nxt[i], ('VO overlap', i, round(starts[i] + VO[i], 2), nxt[i])
G = dict(RP=3.0, RD=3.9, RGH=3.4, RB=3.2, DIE=[-70.0, 9.8, 30.0, 12.8], GUIDE=[-45.0, 16.0, 20.0, 19.0], BUSH=[-70.0, 36.0, 9.0, 40.0],
         PAPER_Y=[12.8, 14.0], PAPER_X=[-42.0, 62.0], YB_REST=16.5, YB_DOWN=9.0, PIN_L=34.0, HEAD_T=2.0, HEAD_R=4.6, COLLAR=18.0, COLLAR_T=1.5, COLLAR_R=4.8,
         PIV=[-45.0, 55.5], LEV_T=6.0, LEV_X=[-52.0, 50.0], POST=[-49.0, -41.0, 38.0, 50.0], HOUSE_TOP=38.0, TOWER=[-9.0, 9.0, 41.0], FLOOR=1.0, TRAY=[-60.0, 0.0, 25.0, 10.0],
         SPR_WIRE=0.6, SPR_TURNS=6, SPR_R=4.4)
def ease(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)
def lin(t, a, b, v0, v1): return v0 + (v1 - v0) * ease((t - a) / (b - a)) if a < t < b else (v0 if t <= a else v1)
R, D = G['YB_REST'], G['YB_DOWN']; TOUCH = G['PAPER_Y'][1]; CT = G['PAPER_Y'][1] - G['PAPER_Y'][0]
def yb(t):
    if t < T['cutIn']: return lin(t, T['hpA'], T['hpB'], R, D) if t < T['hrA'] else lin(t, T['hrA'], T['hrB'], D, R)
    if t < T['shearA']: return lin(t, T['pressA'], T['pressB'], R, TOUCH)
    if t < T['relA']: return lin(t, T['shearA'], T['shearB'], TOUCH, D)
    return lin(t, T['relA'], T['relB'], D, R)
def chad(t, y):   # chad bottom y: sits in the paper until the pin face pushes it, falls once its top is below the die bottom
    p0 = G['PAPER_Y'][0]
    if t < T['cutIn']:
        if t < T['hfA']: return min(p0, y - CT)
        return lin(t, T['hfA'], T['hfB'], D - CT, G['FLOOR'])
    if t < T['fallA']: return min(p0, y - CT)
    return lin(t, T['fallA'], T['fallB'], D - CT, G['FLOOR'])
def phi(y):   # lever rests on the pin head top (yb + PIN_L + HEAD_T) at x = 0: 62 sin + 3 cos = PIV_y - head
    h = y + G['PIN_L'] + G['HEAD_T']; rhs = G['PIV'][1] - h; lo, hi = -0.3, 0.5
    f = lambda a: -G['PIV'][0] * math.sin(a) + G['LEV_T'] / 2 * math.cos(a) - rhs
    for _ in range(60):
        m = (lo + hi) / 2
        if f(m) > 0: hi = m
        else: lo = m
    return (lo + hi) / 2
rows = []
for i in range(int(LOOP * FPS_K) + 2):
    t = i / FPS_K; y = yb(t); c = chad(t, y); ph = phi(y)
    ha = 1.0 if t < T['fadeA'] else (1 - ease((t - T['fadeA']) / (T['fadeB'] - T['fadeA'])) if t < T['unA'] else ease((t - T['unA']) / (T['unB'] - T['unA'])))
    rows.append([round(t, 5), y, ph * 180 / math.pi, c, ha])
# ---- HARD GATE 5.2 checks ----
assert G['RP'] < G['RGH'] and G['RP'] < G['RD'] and G['RP'] < G['RB'], 'pin fits every hole'
assert G['RD'] - G['RP'] < G['PAPER_Y'][1] - G['PAPER_Y'][0], 'clearance smaller than the paper stack (Punching: clearance < thickness)'
solid = G['SPR_WIRE'] * (G['SPR_TURNS'] + 1)
lever_x = [G['LEV_X'][0] + k * (G['LEV_X'][1] - G['LEV_X'][0]) / 200 for k in range(201)]
for t, y, phd, c, ha in rows:
    ph = phd * math.pi / 180
    collar_bot = y + G['COLLAR']; collar_top = collar_bot + G['COLLAR_T']; head_bot = y + G['PIN_L']
    assert collar_top <= G['BUSH'][1] + 1e-9, ('collar into the bushing', t)          # top stop = collar on the bushing (rest)
    assert head_bot >= G['TOWER'][2] + 1.0, ('head into the tower', t)
    spr = collar_bot - G['GUIDE'][3]; assert spr >= solid + 0.5, ('spring solid', t, spr)
    assert y >= D - 1e-9 and y <= R + 1e-9
    # lever underside never inside the housing / tower and touches the head at x = 0
    for x in lever_x:
        uy = G['PIV'][1] + (x - G['PIV'][0]) * math.sin(-ph) - G['LEV_T'] / 2 * math.cos(ph)
        if -70 <= x <= 26: assert uy >= G['HOUSE_TOP'] + 0.5, ('lever hits housing', t, x, uy)
        if G['POST'][0] <= x <= G['POST'][1] and abs(x - G['PIV'][0]) > 2.3: assert uy >= G['POST'][3] + 0.5, ('lever hits post', t, x, uy)
        if G['TOWER'][0] - 1 <= x <= G['TOWER'][1] + 1: assert uy >= G['TOWER'][2] + 0.5, ('lever hits tower', t, x)
    u0 = G['PIV'][1] + (0 - G['PIV'][0]) * math.sin(-ph) - G['LEV_T'] / 2 * math.cos(ph); assert abs(u0 - (y + G['PIN_L'] + G['HEAD_T'])) < 0.02, ('lever off the head', t)
    # chad: below the pin face, never in the die wall (r 3.0 < 3.9), lands on the floor
    if c < G['PAPER_Y'][0] - 1e-6 and c > D - CT + 1e-6: assert c + CT <= y + 1e-6, ('chad above the pin face', t)
    assert c >= G['FLOOR'] - 1e-9
# nothing moves without a cause: the pin moves only while the lever is pressed (falling) or the spring lifts it (rising, after release)
for a, b in zip(rows, rows[1:]):
    if b[1] < a[1] - 1e-9: assert (T['hpA'] <= b[0] <= T['hpB'] + 0.01) or (T['pressA'] <= b[0] <= T['shearB'] + 0.01), ('pin down without the press', b[0])
    if b[1] > a[1] + 1e-9: assert (T['hrA'] <= b[0] <= T['hrB'] + 0.01) or (T['relA'] <= b[0] <= T['relB'] + 0.01), ('pin up without release', b[0])
snip = next(r[0] for r in rows if r[0] > T['shearA'] and r[1] <= G['PAPER_Y'][0] + 1e-6)
snipH = next(r[0] for r in rows if r[1] <= G['PAPER_Y'][0] + 1e-6)
T['snip'] = round(snip, 3); T['snipH'] = round(snipH, 3)
G.update(LOOP=LOOP, T=T, FPS_K=FPS_K)
json.dump(G, open('geom.json', 'w'), indent=1); json.dump(rows, open('kin.json', 'w'))
print('kin PASS: lever max %.1f deg, pin stroke %.1f mm, spring %.1f..%.1f mm (solid %.1f), snip at %.2f s (hook %.2f s), rows %d' % (
    max(r[2] for r in rows), R - D, D + G['COLLAR'] - G['GUIDE'][3], R + G['COLLAR'] - G['GUIDE'][3], solid, snip, snipH, len(rows)))

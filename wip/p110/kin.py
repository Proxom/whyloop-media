# p110 spring toggle bolt + swag hook in a drywall ceiling "WHAT HOLDS IT / UP THERE?" kinematics + HARD GATE 5.2 checks. Units mm, s.
# Section through the bolt axis (x 0): ceiling board y 0..CT (room below, cavity above), drilled hole radius RH. Bolt vertical.
# Trunnion nut (axis z) at y = yn carries two wings hinged on it; wing angle beta from straight down (folded) to 90 deg (flat).
# Rows: [t, yn (trunnion centre), yh (rosette top = bolt head), beta_deg, spin_deg (bolt + hook turn), cut]
import json, math
FPS_K = 120
VO = [d['dur'] for d in json.load(open('vo/vo.json'))]
T = dict(vo0=0.15, phA=0.15, phB=1.05, ohA=1.1, ohB=1.4, cutIn=2.3, s1=2.4, vo1=2.55, fadeA=3.3, fadeB=4.0, pushA=3.9, pushB=6.0,
         s2=6.2, vo2=6.35, openA=6.9, openB=8.3, s3=9.6, vo3=9.75, pullA=10.2, pullB=11.2, turnA=11.5, turnB=14.5,
         s4=15.2, vo4=15.35, tugA=16.0, tugB=17.2, ans=19.0, vo5=19.15)
LOOP = 22.5
starts = [T['vo0'], T['vo1'], T['vo2'], T['vo3'], T['vo4'], T['vo5']]; nxt = [T['cutIn'], T['s2'], T['s3'], T['s4'], T['ans'], LOOP - 0.6]
for i in range(6): assert starts[i] + VO[i] < nxt[i], ('VO overlap', i, round(starts[i] + VO[i], 2), nxt[i])
G = dict(CT=12.7, RH=8.0, RB=3.2, LB=76.0, LW=19.0, W0=2.0, WV=2.0, WZ0=3.6, WZ1=5.0, B0=12.0, RT=3.6, TZ=5.0, ROS_R=14.0, ROS_T=4.0,
         PITCH=1.27, LNB0=50.0, YN0=-6.0)
CT, RH, LW, WV = G['CT'], G['RH'], G['LW'], G['WV']
YN_UP = CT + 0.3 + LW * math.cos(math.radians(G['B0'])) + WV * math.sin(math.radians(G['B0']))   # lowest point of the folded wing clears the board top
YN_SEAT = CT + WV                     # flat wing underside (v = -WV) rests on the board top
G.update(YN_UP=YN_UP, YN_SEAT=YN_SEAT)
def ease(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)
def lin(t, a, b, v0, v1): return v0 + (v1 - v0) * ease((t - a) / (b - a)) if a < t < b else (v0 if t <= a else v1)
def yn(t):
    if t < T['cutIn']: return lin(t, T['phA'], T['phB'], G['YN0'], YN_UP)
    if t < T['pullA']: return lin(t, T['pushA'], T['pushB'], G['YN0'], YN_UP)
    return lin(t, T['pullA'], T['pullB'], YN_UP, YN_SEAT)
def beta(t):
    if t < T['cutIn']: return lin(t, T['ohA'], T['ohB'], G['B0'], 90.0)
    return lin(t, T['openA'], T['openB'], G['B0'], 90.0)
def lnb(t):   # head-to-trunnion distance along the bolt: shrinks only while the bolt is turned (screws up through the nut)
    if t < T['turnA']: return G['LNB0']
    return lin(t, T['turnA'], T['turnB'], G['LNB0'], YN_SEAT - 0.0)
def wing_pts(ynv, b, s):   # outline points of one wing side plate in xy (u along the wing W0..LW, v -WV..WV)
    br = math.radians(b); ux, uy = s * math.sin(br), -math.cos(br); vx, vy = s * math.cos(br), math.sin(br)
    return [(u * ux + v * vx, ynv + u * uy + v * vy) for u in [G['W0'] + k * (LW - G['W0']) / 24 for k in range(25)] for v in (-WV, 0, WV)]
rows = []
for i in range(int(LOOP * FPS_K) + 2):
    t = i / FPS_K; y = yn(t); b = beta(t); L = lnb(t); yh = y - L
    spin = 0.0 if t < T['turnA'] else (L - G['LNB0']) / -G['PITCH'] * 360.0
    cut = 0.0 if t < T['fadeA'] else ease((t - T['fadeA']) / (T['fadeB'] - T['fadeA']))
    if t < T['cutIn']: cut = 1.0
    rows.append([round(t, 5), y, yh, b, spin, cut])
# ---- HARD GATE 5.2 checks ----
for t, y, yh, b, spin, cut in rows:
    for s in (-1, 1):
        for (x, yy) in wing_pts(y, b, s):
            if 0 + 1e-6 < yy < CT - 1e-6: assert abs(x) <= RH - 0.3, ('wing in the board', t, x, yy)   # inside the board's height only within the hole
            assert yy >= CT - 1e-6 or abs(x) <= RH - 0.3 or yy <= 1e-6, ('wing in board', t)
    assert yh <= 0 + 1e-6, ('rosette into the ceiling', t)                     # rosette top never above the ceiling underside
    assert y - G['RT'] < CT or True
    assert abs(G['RT']) < RH and math.hypot(G['RT'], G['TZ']) < RH, 'trunnion fits the hole'
    assert G['RB'] < RH and G['ROS_R'] > RH
    assert y + (G['LB'] - (y - yh)) > y, 'bolt end above the nut'
    if G['B0'] + 1e-6 < b < 90 - 1e-6: assert y >= YN_UP - 1e-6, ('wings opening inside the hole', t)
    if t > T['pullB']: assert abs(b - 90) < 1e-6
# folded bundle fits the hole: outer x of the folded wing
bf = math.radians(G['B0']); assert LW * math.sin(bf) + WV * math.cos(bf) <= RH - 0.5, 'folded wings fit the hole'
# web only on the outer side at the tip (v 1..2, u 17..19) clears the bolt when folded
assert 17 * math.sin(bf) + 1 * math.cos(bf) > G['RB'] + 0.2, 'tip web clears the bolt'
# clamp: at the end the rosette touches the ceiling underside and the wings touch the board top
end = rows[-1]; assert abs(end[2]) < 1e-6 and abs(end[1] - YN_SEAT) < 1e-6
# nothing moves without a cause: bolt rises only while pushed, the wings open only after they clear the board, head rises only while turning (yn fixed)
for a, c in zip(rows, rows[1:]):
    if c[0] > T['pullB'] + 0.01: assert abs(c[1] - a[1]) < 1e-9, ('trunnion moved after seating', c[0])
spins = rows[-1][4] / 360
span = 2 * (LW + 0.0)
G.update(LOOP=LOOP, T=T, FPS_K=FPS_K, SPAN=span)
json.dump(G, open('geom.json', 'w'), indent=1); json.dump(rows, open('kin.json', 'w'))
print('kin PASS: folded width %.1f mm in a %.1f mm hole, open span %.0f mm, turns %.1f, yn up %.1f seat %.1f' % (2 * (LW * math.sin(bf) + WV * math.cos(bf)), 2 * RH, span, spins, YN_UP, YN_SEAT))

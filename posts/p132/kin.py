# p132 rear derailleur "CLICK THE SHIFTER. / WHY MUST YOU PEDAL?" (group V, track A): timeline + chain offset + derailleur position.
# Units mm, s. Side view: x forward, y up, z outboard (drive side). Cogs on one freehub, all turn together.
# Rows (120 Hz): [t, off (chain travel, mm), gz (guide wheel z, mm), theta (cassette angle, rad, cw negative), epoch]
# The chain only moves onto a new cog while it moves (off increases): a switch is recorded at the chain offset where the guide wheel
# sits under another cog AND the chain is moving. Links that pass the cog entry after that offset land on the new cog (chain.js).
import json, math
FPS = 120; DT = 1 / FPS
P = 12.7
TEETH = [12, 15, 18, 21, 24]; ZC = [19.2, 9.6, 0.0, -9.6, -19.2]
REFF = [P * z / (2 * math.pi) for z in TEETH]           # chordal 'effective' radius: rollers land exactly one tooth apart
vj = json.load(open('vo/vo.json')); D = [d['dur'] for d in vj]
def sm(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)
T = {}; VO_AT = [0.10]
T['cutIn'] = VO_AT[0] + D[0] + 0.3
T['s1'] = T['cutIn']; VO_AT.append(T['s1'] + 0.3); VO_AT.append(VO_AT[1] + D[1] + 0.25)
T['s2'] = VO_AT[2] + D[2] + 0.25; VO_AT.append(T['s2'] + 0.1)
T['click'] = T['s2'] + 0.45; T['clickB'] = T['click'] + 0.85            # guide wheel moves under the bigger cog (chain still)
VO_AT.append(VO_AT[3] + D[3] + 0.2)
T['s3'] = VO_AT[4] + D[4] + 0.25; VO_AT.append(T['s3'] + 0.1)
T['go'] = T['s3'] + 0.95                                                   # after "Now pedal."
VO_AT.append(VO_AT[5] + D[5] + 0.15)
T['ans'] = VO_AT[6] + D[6] + 0.35; VO_AT.append(T['ans'] + 0.35)
T['back'] = T['ans'] + max(D[7] + 0.9, 3.6)
LOOP0 = T['back'] + 1.35
# ---- velocity profile (chain speed, mm/s) ----
V_HOOK, V_S1, V_S3, V_REP = 55.0, 45.0, 24.0, 60.0
def ramp(t, a, b, v0, v1): return v0 + (v1 - v0) * sm((t - a) / (b - a))
def vel(t, vrep, loop):
    if t < T['cutIn']: return ramp(t, 0.12, 0.55, 0, V_HOOK)
    if t < T['s2']: return ramp(t, T['s2'] - 0.7, T['s2'] - 0.1, V_S1, 0)
    if t < T['go']: return 0.0
    if t < T['ans']: return ramp(t, T['go'], T['go'] + 0.5, 0, V_S3)
    if t < loop - 1.0: return ramp(t, T['ans'], T['ans'] + 0.4, V_S3, vrep)
    return ramp(t, loop - 1.0, loop - 0.75, vrep, 0)
def gz_of(t, tdrop, loop):
    if t < T['cutIn']: return ZC[2]                                          # frame 0: already clicked, chain still on cog 1
    if t < T['click']: return ZC[1]
    if t < tdrop - 0.2: return ZC[1] + (ZC[2] - ZC[1]) * sm((t - T['click']) / (T['clickB'] - T['click']))
    if t < loop - 0.7: return ZC[2] + (ZC[1] - ZC[2]) * sm((t - (tdrop - 0.2)) / 0.4)   # release: spring pulls it back (chain moving)
    return ZC[1] + (ZC[2] - ZC[1]) * sm((t - (loop - 0.7)) / 0.45)           # click again (chain still) = frame 0
def snap(z): return min(range(5), key=lambda i: abs(ZC[i] - z))
SWEEP = json.load(open('sweeps.json'))                                  # cog arc angle entry -> exit, per cog (chain.js paths)
def simulate(vrep, tdrop, loop):
    # v = chain speed at the top run (pulled by the chainring). The cassette turns at v / Reff(cog at the EXIT).
    # Links on the cassette turn rigidly with it; the entry side is fed at omega * Reff(cog at the ENTRY): off = that feed (mm).
    # During a shift the two differ; the cage/bottom run takes up the difference (off screen).
    rows = []; off = 0.0; th = 0.0; E = 1; X = 1; epoch = 0; sw = []; pend = None
    n = int(round(loop * FPS)) + 1
    for i in range(n):
        t = i * DT; ep = 0 if t < T['cutIn'] else 1
        if ep != epoch:                                                      # cut: chain shown back on cog 1, guide wheel under cog 1
            epoch = ep; E = 1; X = 1; pend = None; th = -off / REFF[1]
        gz = gz_of(t, tdrop, loop); v = vel(t, vrep, loop)
        if v > 1e-6 and snap(gz) != E: sw.append(dict(epoch=epoch, o=round(off, 4), t=round(t, 4), a=E, b=snap(gz))); E = snap(gz); pend = (th, E)
        if pend and pend[0] - th >= SWEEP[pend[1]]: X = pend[1]; pend = None
        rows.append([round(t, 5), round(off, 5), round(gz, 5), round(th, 7), epoch])
        w = v / REFF[X]; th -= w * DT; off += w * REFF[E] * DT
    return rows, sw
# 1) find the up-shift offset (s3), 2) place the release so the travel on the bigger cog is a multiple of 6 links
#    (then cog 1's teeth line up with the chain again after the drop), 3) scale the replay speed so the loop closes:
#    total travel = a multiple of 5 links -> chain, guide wheels and every cog (12..24 teeth, all multiples of 3) look the same at frame 0.
rows, sw = simulate(V_REP, T['ans'] + 0.8, LOOP0)
o_up = [s for s in sw if s['epoch'] == 1 and s['b'] == 2][0]['o']
def off_at(rows, t): return rows[min(len(rows) - 1, int(round(t / DT)))][1]
tdrop = None
for k in range(1, 40):
    target = o_up + 6 * P * k
    for r in rows:
        if r[0] > T['ans'] + 0.55 and r[1] >= target: tdrop = r[0]; break
    if tdrop and off_at(rows, tdrop) >= target: break
# the switch happens at gz midpoint = tdrop (gz_of release starts at tdrop-0.2, midpoint at tdrop): refine vrep then re-place tdrop
LOOP = round(LOOP0, 3)
for it in range(6):
    rows, sw = simulate(V_REP, tdrop, LOOP)
    o_up = [s for s in sw if s['epoch'] == 1 and s['b'] == 2][0]['o']
    # choose vrep so final offset is a multiple of 5 links
    def final(vr): return simulate(vr, tdrop, LOOP)[0][-1][1]
    f0 = final(V_REP); tgt = math.ceil(f0 / (5 * P)) * 5 * P
    lo, hi = V_REP * 0.8, V_REP * 1.6
    for _ in range(40):
        m = (lo + hi) / 2
        if final(m) < tgt: lo = m
        else: hi = m
    VR = (lo + hi) / 2; rows, sw = simulate(VR, tdrop, LOOP)
    # re-place tdrop so the drop switch lands at o_up + 6kP
    d = [s for s in sw if s['epoch'] == 1 and s['b'] == 1][0]
    k = round((d['o'] - o_up) / (6 * P)); target = o_up + 6 * P * k
    # time at which off == target
    tn = next(r[0] for r in rows if r[1] >= target)
    if abs(tn - tdrop) < 0.5 * DT: break
    tdrop = tn
rows, sw = simulate(VR, tdrop, LOOP)
d = [s for s in sw if s['epoch'] == 1 and s['b'] == 1][0]; u = [s for s in sw if s['epoch'] == 1 and s['b'] == 2][0]
print('switches', sw)
print('travel on cog 2 = %.3f links (want multiple of 6), final off = %.3f links (want multiple of 5), v_rep %.1f' % ((d['o'] - u['o']) / P, rows[-1][1] / P, VR))
assert abs(((d['o'] - u['o']) / P) / 6 - round(((d['o'] - u['o']) / P) / 6)) < 0.08
assert abs(rows[-1][1] / P / 5 - round(rows[-1][1] / P / 5)) < 0.01
assert abs(rows[-1][2] - rows[0][2]) < 1e-6 and vel(LOOP, VR, LOOP) == 0 and vel(0, VR, LOOP) == 0
T['drop'] = tdrop; T['stop'] = LOOP - 0.75; T['reclick'] = LOOP - 0.7
# events for audio: link catches during s3 (every link for the first 6), clicks
catch = [u['t'] + 0.15 + i * P / V_S3 for i in range(6)]
G = dict(LOOP=LOOP, T={k: round(v, 3) for k, v in T.items()}, VO_AT=[round(v, 3) for v in VO_AT], FPS_K=FPS, P=P, TEETH=TEETH, ZC=ZC,
         SW=sw, V=dict(hook=V_HOOK, s1=V_S1, s3=V_S3, rep=round(VR, 3)), CATCH=[round(c, 3) for c in catch])
json.dump(G, open('geom.json', 'w'), indent=1); json.dump(rows, open('kin.json', 'w'))
print('LOOP', LOOP, 'T', G['T']); print('VO_AT', G['VO_AT'], 'ends', [round(v + dd, 2) for v, dd in zip(VO_AT, D)])
assert all(VO_AT[i] + D[i] < VO_AT[i + 1] for i in range(len(D) - 1)), 'VO overlap'
assert VO_AT[-1] + D[-1] < LOOP - 1.3
print('KIN TIMELINE OK')

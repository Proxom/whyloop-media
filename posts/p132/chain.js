// p132 chain + derailleur geometry (pure JS, no THREE): used by scene.html and check.mjs (HARD GATE 5.2). Units mm.
// Side view: x forward, y up, z outboard. Chain travel: bottom run (from the chainring) -> tension wheel (cw) -> guide wheel (ccw)
// -> cog (cw, with the wheel) -> top run (to the chainring). On arcs, links are spaced by angle 2*pi/z (chordal), so rollers sit in valleys.
export const P = 12.7, ROLLER = 3.9, RV = 4.0, TIPH = 3.4, COGW = 1.8;
export const TEETH = [12, 15, 18, 21, 24], ZC = [19.2, 9.6, 0.0, -9.6, -19.2];   // cogs drawn twice as far apart as real (4.8 mm) so the sideways move reads
export const RC = TEETH.map(z => P / (2 * Math.sin(Math.PI / z)));
export const REFF = TEETH.map(z => P * z / (2 * Math.PI));
export const TIP = RC.map(r => r + TIPH);
export const PT = 11, RP = P / (2 * Math.sin(Math.PI / PT)), REFFP = P * PT / (2 * Math.PI);
export const GC = [-34, -80], TC = [-14, -150], PB = [520, -160], PTOP = [520, 12], ZRING = 0.0;
export const WIN = 7;             // links a shift takes to cross over
export const LIFT = 10;         // a climbing link rides over the tooth tips (plates clear them)
export const CHW = 3.0;            // chain half width (outer plate outer face)
export const PLH = 4.6;            // plate half height near the rollers
// parallelogram: B pins fixed on the B-knuckle, P pins on the P-knuckle (carries the cage). Links along -x, swing about y.
export const LINK = 30, BX = -8, BY = -50, BZO = 18, BZI = 10, POFF = 14;
export function para(gz) { const zo = gz + POFF; const s = (zo - BZO) / LINK; const a = Math.asin(s); const px = BX - LINK * Math.cos(a);
  return { a, px, pzo: zo, pzi: zo - (BZO - BZI) }; }
// ---------- tooth profile (polar), valley circle RV centred on the pitch circle ----------
export function toothR(c, phi) {            // phi relative to a valley centre, any value
  const z = TEETH[c], R = RC[c], ang = 2 * Math.PI / z; let d = ((phi % ang) + ang * 1.5) % ang - ang / 2;   // -ang/2..ang/2
  const u = R * Math.sin(d), edge = RV * 0.92;
  if (Math.abs(u) < edge) return R * Math.cos(d) - Math.sqrt(RV * RV - u * u);
  const r0 = R * Math.cos(d) - Math.sqrt(RV * RV - edge * edge); return Math.min(R + TIPH, r0 + (Math.abs(u) - edge) * 2.2);
}
export function pulleyR(phi) {              // guide/tension wheel: narrow pointed teeth
  const ang = 2 * Math.PI / PT; let d = ((phi % ang) + ang * 1.5) % ang - ang / 2; const u = RP * Math.sin(d), edge = RV * 0.95;
  if (Math.abs(u) < edge) return RP * Math.cos(d) - Math.sqrt(RV * RV - u * u);
  const r0 = RP * Math.cos(d) - Math.sqrt(RV * RV - edge * edge); return Math.min(RP + 3.0, r0 + (Math.abs(u) - edge) * 2.6);
}
// ---------- belt tangents between oriented circles: rho > 0 ccw travel, < 0 cw travel, 0 = point ----------
function tangent(c1, r1, c2, r2) { const D = [c2[0] - c1[0], c2[1] - c1[1]], d = Math.hypot(...D), psi = Math.atan2(D[1], D[0]);
  const phi = psi + Math.acos((r2 - r1) / d); const n = [Math.cos(phi), Math.sin(phi)];
  return [[c1[0] - r1 * n[0], c1[1] - r1 * n[1]], [c2[0] - r2 * n[0], c2[1] - r2 * n[1]]]; }
const mod2 = (a) => ((a % (2 * Math.PI)) + 2 * Math.PI) % (2 * Math.PI);
function buildPath(c) {
  const rT = -RP, rG = RP, rC = -RC[c];
  const [, tIn] = tangent(PB, 0, TC, rT); const [tOut, gIn] = tangent(TC, rT, GC, rG); const [gOut, cIn] = tangent(GC, rG, [0, 0], rC); const [cOut] = tangent([0, 0], rC, PTOP, 0);
  const seg = []; const line = (a, b, kind) => seg.push({ type: 'L', a, b, len: Math.hypot(b[0] - a[0], b[1] - a[1]), kind });
  const arc = (C, R, Reff, dir, pIn, pOut, kind) => { const a0 = Math.atan2(pIn[1] - C[1], pIn[0] - C[0]), a1 = Math.atan2(pOut[1] - C[1], pOut[0] - C[0]);
    const sw = dir > 0 ? mod2(a1 - a0) : mod2(a0 - a1); seg.push({ type: 'A', C, R, Reff, dir, a0, sw, len: sw * Reff, kind }); };
  line(PB, tIn, 'bottom'); arc(TC, RP, REFFP, -1, tIn, tOut, 'T'); line(tOut, gIn, 'TG'); arc(GC, RP, REFFP, +1, gIn, gOut, 'G');
  line(gOut, cIn, 'GC'); arc([0, 0], RC[c], REFF[c], -1, cIn, cOut, 'cog'); line(cOut, PTOP, 'top');
  let s = 0; for (const q of seg) { q.s0 = s; s += q.len; }
  return { seg, L: s, sE: seg[5].s0, sX: seg[6].s0 };
}
export const PATHS = TEETH.map((_, c) => buildPath(c));
// xy + region at path position s on cog c's path
export function xyAt(c, s) { const pa = PATHS[c]; let q = pa.seg[pa.seg.length - 1];
  for (const g of pa.seg) if (s < g.s0 + g.len) { q = g; break; }
  const u = s - q.s0;
  if (q.type === 'L') { const f = q.len > 0 ? u / q.len : 0; return { x: q.a[0] + (q.b[0] - q.a[0]) * f, y: q.a[1] + (q.b[1] - q.a[1]) * f, kind: q.kind, f }; }
  const ang = q.a0 + q.dir * u / q.Reff; return { x: q.C[0] + q.R * Math.cos(ang), y: q.C[1] + q.R * Math.sin(ang), kind: q.kind, f: u / q.len, ang };
}
// z on cog c's path (guide wheel at gz); the straight run from the guide wheel to the cog never enters another cog's teeth:
// where it is within a cog's tooth ring it keeps at least 4.2 mm from that cog's mid-plane (it rests against its side).
const CLR = CHW + COGW / 2 + 0.3;
export function zAt(c, s, gz, p) {
  if (p.kind === 'bottom') return ZRING + (gz - ZRING) * Math.min(1, Math.max(0, p.f));
  if (p.kind === 'T' || p.kind === 'TG' || p.kind === 'G') return gz;
  if (p.kind === 'cog') return ZC[c];
  if (p.kind === 'top') { const q = PATHS[c].seg[6]; let f0 = 0; for (let i = 0; i <= 80; i++) { const u = i / 80, x = q.a[0] + (q.b[0] - q.a[0]) * u, y = q.a[1] + (q.b[1] - q.a[1]) * u; if (Math.hypot(x, y) - PLH - 0.6 > TIP[c]) { f0 = u; break; } }
    return ZC[c] + (ZRING - ZC[c]) * Math.min(1, Math.max(0, (p.f - f0) * 1.5)); }
  // the chain is already lined up with its cog before its plates reach the tooth ring (lateral flex of the chain)
  const q = PATHS[c].seg[4]; let fe = 1; for (let i = 0; i <= 50; i++) { const u = i / 50, x = q.a[0] + (q.b[0] - q.a[0]) * u, y = q.a[1] + (q.b[1] - q.a[1]) * u; if (Math.hypot(x, y) - PLH - 2.5 <= TIP[c]) { fe = Math.max(0.05, u); break; } }
  let z = gz + (ZC[c] - gz) * Math.min(1, p.f / fe); const r = Math.hypot(p.x, p.y);
  for (let k = 0; k < 5; k++) { if (k === c) continue; if (r - PLH - 2.5 < TIP[k] && Math.abs(z - ZC[k]) < CLR) z = ZC[k] + Math.sign(ZC[c] - ZC[k]) * CLR; }
  return z;
}
const sm = (u) => { u = Math.min(1, Math.max(0, u)); return u * u * (3 - 2 * u); };
// ---------- timeline helpers ----------
export function makeTL(G, KN) {
  const DT = 1 / G.FPS_K;
  function row(t) { t = Math.max(0, Math.min(G.LOOP - 1e-6, t)); const i = Math.min(KN.length - 2, Math.floor(t / DT)), u = (t - KN[i][0]) / DT; const a = KN[i], b = KN[i + 1];
    if (a[4] !== b[4]) return a.slice(); return a.map((v, j) => j === 4 ? v : v + (b[j] - v) * u); }
  return { row };
}
// cog value (float) for a link that passed the cog entry at chain offset o, in this epoch, plus the active switch for ordering
function cogBlend(G, epoch, o) { let c = 1; const parts = [];
  for (const w of G.SW) { if (w.epoch !== epoch) continue; const u = Math.min(1, Math.max(0, (o - w.o) / (WIN * P))); if (u > 0) parts.push({ w, u }); c += (w.b - w.a) * u; }
  return { c, parts }; }
// inverse of the feed: cassette angle when the feed 'off' reached o (per epoch; before the epoch start: steady on cog 1)
export function makeInv(KN) { const E = {}; for (const r of KN) { (E[r[4]] = E[r[4]] || []).push(r); }
  return (ep, o) => { const A = E[ep]; if (o <= A[0][1]) return A[0][3] + (A[0][1] - o) / REFF[1];
    let lo = 0, hi = A.length - 1; if (o >= A[hi][1]) return A[hi][3];
    while (hi - lo > 1) { const m = (lo + hi) >> 1; if (A[m][1] < o) lo = m; else hi = m; }
    const u = (o - A[lo][1]) / Math.max(1e-9, A[hi][1] - A[lo][1]); return A[lo][3] + (A[hi][3] - A[lo][3]) * u; }; }
// position of link (entry-side coordinate s) on cog c's path: entry side by s; past the entry it turns rigidly with the cassette
function posOn(c, s, r, inv, gz) { const pa = PATHS[c]; let q;
  if (s <= pa.sE) q = xyAt(c, s); else { const oc = r[1] - (s - pa.sE); const d = (inv(r[4], oc) - r[3]) * REFF[c]; q = xyAt(c, pa.sE + Math.max(0, d)); q.sp = pa.sE + d; }
  q.z = zAt(c, q.sp ?? s, gz, q); return q; }
// all roller centres for the frame: [{x,y,z,g (global link index), c (cog value), on (engaged cog or -1)}]
export function rollers(G, r, inv) {
  const [t, off, gz, th, epoch] = r; const out = []; const k0 = Math.floor(off / P); const fr = off - k0 * P;
  const sE = PATHS[1].sE;
  for (let k = 0; k < 400; k++) {
    const s = k * P + fr; const o = off - Math.max(0, s - sE); const { c, parts } = cogBlend(G, epoch, o);
    const lo = Math.max(0, Math.min(4, Math.floor(c + 1e-9))), hi = Math.min(4, lo + 1), f = c - lo;
    const pA = posOn(lo, s, r, inv, gz); if ((pA.sp ?? s) > PATHS[lo].L) break;
    let x = pA.x, y = pA.y, z = pA.z, kind = pA.kind;
    if (f > 1e-6) {                                      // between two cogs: lift over the teeth, slide across, drop into the valley
      const pB = posOn(hi, s, r, inv, gz);
      const w = parts.length ? parts[parts.length - 1] : null; const down = w && w.w.b < w.w.a; const u = down ? 1 - f : f;
      const from = down ? pB : pA, to = down ? pA : pB;
      // 4 phases: lift clear of the teeth (plates above the tips), then up-shift: turn, slide across, drop; down-shift: slide across, turn, drop
      const q1 = sm(4 * u), q2 = sm(4 * u - 1), q3 = sm(4 * u - 2), q4 = sm(4 * u - 3);
      const pAng = down ? q3 : q2, pZ = down ? q2 : q3;
      const rf = Math.hypot(from.x, from.y), rt = Math.hypot(to.x, to.y); const onW = (k) => k === 'T' || k === 'TG' || k === 'G' || k === 'bottom'; const nearG = Math.min(Math.hypot(from.x - GC[0], from.y - GC[1]), Math.hypot(to.x - GC[0], to.y - GC[1])) < RP + 9; const near = (onW(from.kind) || onW(to.kind) || nearG) ? 0 : Math.min(1, Math.max(0, (TIP[4] + 12 - Math.min(rf, rt)) / 8)) * Math.min(1, Math.max(0, (Math.min(Math.hypot(from.x - GC[0], from.y - GC[1]), Math.hypot(to.x - GC[0], to.y - GC[1])) - RP - 4 - LIFT) / 8));
      const Rh = Math.max(rf, rt) + LIFT * near; const rr = rf + (Rh - rf) * q1 + (rt - Rh) * q4;
      const dx = from.x + (to.x - from.x) * pAng, dy = from.y + (to.y - from.y) * pAng, dl = Math.hypot(dx, dy) || 1;
      if (near > 1e-3) { x = dx / dl * rr; y = dy / dl * rr; }
      else {                                              // by the guide wheel: blend in polar form about its centre (never cuts inside the wheel)
        const af = Math.atan2(from.y - GC[1], from.x - GC[0]), at = Math.atan2(to.y - GC[1], to.x - GC[0]); let da = at - af; da = Math.atan2(Math.sin(da), Math.cos(da));
        const rho = Math.hypot(from.x - GC[0], from.y - GC[1]) * (1 - pAng) + Math.hypot(to.x - GC[0], to.y - GC[1]) * pAng, aa = af + da * pAng;
        x = GC[0] + rho * Math.cos(aa); y = GC[1] + rho * Math.sin(aa); }
      z = from.z + (to.z - from.z) * pZ;
      kind = u < 0.5 ? from.kind : to.kind;
    }
    const on = f < 1e-6 && pA.kind === 'cog' ? lo : -1;
    out.push({ x, y, z, g: k0 + k, c, on, s, kind, f });
  }
  return out;
}
// cassette angle for cog c at this frame: theta (from kin) + a per-cog phase so valleys sit under the engaged rollers.
export function cogPhases(G, KN) {
  // for every cog: phase from the first frame where it is fully engaged at the entry, searched from each epoch start; store per (epoch, cog)
  const inv = makeInv(KN); const ph = {};
  for (const ep of [0, 1]) for (let c = 0; c < 5; c++) {
    let best = null;
    for (const r of KN) { if (r[4] !== ep) continue; const R = rollers(G, r, inv); const hit = R.find(q => q.on === c && q.kind === 'cog');
      if (hit) { const a = Math.atan2(hit.y, hit.x); const ang = 2 * Math.PI / TEETH[c]; best = (((a - r[3]) % ang) + ang) % ang; break; } }
    ph[ep + ':' + c] = best === null ? 0 : best;
  }
  return ph;
}

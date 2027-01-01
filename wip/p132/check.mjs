// HARD GATE 5.2 for p132: rollers never cut into cog or guide/tension wheel teeth, side plates never cut into a cog, derailleur clears the cassette.
import fs from 'fs';
import * as C from './chain.js';
const G = JSON.parse(fs.readFileSync('geom.json')); const KN = JSON.parse(fs.readFileSync('kin.json'));
const PH = C.cogPhases(G, KN); const inv = C.makeInv(KN); fs.writeFileSync('phases.json', JSON.stringify(PH));
console.log('phases', PH);
let wq = null; let worstRoll = 0, worstPlate = 0, worstPul = 0, wr = null, wp = null; let n = 0;
for (let i = 0; i < KN.length; i += 4) {
  const r = KN[i]; const [t, off, gz, th, ep] = r; const R = C.rollers(G, r, inv); n++;
  for (let j = 0; j < R.length; j++) { const q = R[j]; const rr = Math.hypot(q.x, q.y);
    for (let c = 0; c < 5; c++) { const dz = Math.abs(q.z - C.ZC[c]);
      if (dz < C.COGW / 2 + 1.2 && rr - C.ROLLER < C.TIP[c]) {              // roller inside this cog's tooth slab: 2D roller circle vs tooth profile
        const rot = th + PH[ep + ':' + c]; let minD = 1e9, inside = false;
        const a0 = Math.atan2(q.y, q.x);
        for (let k = -60; k <= 60; k++) { const a = a0 + k * 0.004; const rp = C.toothR(c, a - rot); const px = rp * Math.cos(a), py = rp * Math.sin(a); minD = Math.min(minD, Math.hypot(px - q.x, py - q.y)); }
        if (rr < C.toothR(c, a0 - rot)) inside = true;
        const pen = inside ? C.ROLLER + minD : Math.max(0, C.ROLLER - minD);
        if (pen > worstRoll) { worstRoll = pen; wr = { t, c, j, pen, kind: q.kind, z: q.z, rr, cv: q.c }; } }
      if (dz > 0.3 && dz < C.CHW + C.COGW / 2 && j + 1 < R.length) {          // side plates overlap the cog slab: link must stay outside the tooth tips
        const q2 = R[j + 1]; let pen = 0;
        for (let u = 0; u <= 1.0001; u += 0.1) { const x = q.x + (q2.x - q.x) * u, y = q.y + (q2.y - q.y) * u, zm = q.z + (q2.z - q.z) * u, rr2 = Math.hypot(x, y);
          const rad = C.TIP[c] - (rr2 - C.PLH); if (rad <= 0) continue; const zc = C.ZC[c]; let lat = 0;
          for (const [a, b] of [[zm - C.CHW, zm - 1.2], [zm + 1.2, zm + C.CHW]]) lat = Math.max(lat, Math.min(b, zc + C.COGW / 2) - Math.max(a, zc - C.COGW / 2));
          if (Math.abs(zm - zc) < 0.3) lat = 0; pen = Math.max(pen, Math.min(lat, rad)); }
        if (pen > worstPlate) { worstPlate = pen; wp = { t, c, j, pen, kind: q.kind, z: q.z, cv: q.c }; } } }
    // guide / tension wheel: rollers on those arcs sit in valleys by construction; check distance to the wheel centre >= valley
    for (const W of [C.GC, C.TC]) { const d = Math.hypot(q.x - W[0], q.y - W[1]); if (d < C.RP - 0.05 && Math.abs(q.z - gz) < 2) { if (C.RP - d > worstPul) { worstPul = C.RP - d; wq = { t, j, kind: q.kind, cv: q.c, f: q.f }; } } }
  }
}
// static clearances: wheels and knuckles vs the biggest cog tips
const gDist = Math.hypot(...C.GC) - (C.RP + 3.0) - C.TIP[4];
const pts = []; for (const gz of [0, 4.8, 9.6]) { const pa = C.para(gz); for (const y of [-44, -56]) for (let u = 0; u <= 1; u += 0.1) { const x = C.BX + (pa.px - C.BX) * u; pts.push([x, y, C.BZI + (pa.pzi - C.BZI) * u]); } }
let linkClear = 1e9; for (const [x, y, z] of pts) for (let c = 0; c < 5; c++) if (Math.abs(z - C.ZC[c]) < 3) linkClear = Math.min(linkClear, Math.hypot(x, y) - C.TIP[c]);
console.log(`frames ${n}: roller/tooth max ${worstRoll.toFixed(3)} mm`, wr, `| plate/tip max ${worstPlate.toFixed(3)} mm`, wp, `| roller/wheel ${worstPul.toFixed(3)}`, wq);
console.log(`guide wheel tip to 24T tip gap ${gDist.toFixed(1)} mm, parallelogram link to nearest cog tip ${linkClear.toFixed(1)} mm`);
if (worstRoll > 0.25 || worstPlate > 0.25 || worstPul > 0.1 || gDist < 3 || linkClear < 3) { console.log('CHECK FAIL'); process.exit(1); }
console.log('CHECK PASS');

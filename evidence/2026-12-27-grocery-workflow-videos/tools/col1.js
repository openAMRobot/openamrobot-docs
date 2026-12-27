// collision check on every frame, grouped by pair with frame runs: shot.js "grocery=A" col1.js <outdir>
const r = window.__grocery.collisions(1), by = {};
r.hits.forEach(h => { const k = h.arm + ' ' + h.part + ' / ' + h.obstacle; (by[k] = by[k] || {n: 0, max: 0, frames: []}); by[k].n++; by[k].max = Math.max(by[k].max, h.depth_mm); by[k].frames.push(h.frame); });
Object.keys(by).forEach(k => { const f = by[k].frames, runs = []; let a = f[0], p = f[0]; for (let i = 1; i <= f.length; i++) { if (f[i] !== p + 1) { runs.push(a + '-' + p); a = f[i]; } p = f[i]; } by[k].frames = runs.join(' '); });
return JSON.stringify({frames_checked: r.frames, hits: r.hits.length, groups: by}, null, 1);

const r = window.__grocery.collisions(10), by = {};
r.hits.forEach(h => { const k = h.arm + ' ' + h.part + ' / ' + h.obstacle; (by[k] = by[k] || {n: 0, max: 0, f0: h.frame, f1: h.frame, t0: h.t}); by[k].n++; by[k].max = Math.max(by[k].max, h.depth_mm); by[k].f1 = h.frame; });
return JSON.stringify({scene: window.__store.scene, frames_checked: r.frames, every: r.every, hits: r.hits.length, groups: by, list: r.hits}, null, 1);

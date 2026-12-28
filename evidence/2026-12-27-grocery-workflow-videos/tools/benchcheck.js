const K = window.__groceryKit, T = K.T;
const add = (name, x0, x1, y0, y1, z0, z1) => K.colliders.push({name: name, box: new T.Box3(new T.Vector3(x0, y0, z0), new T.Vector3(x1, y1, z1))});
[[7.35, .25], [9.85, .25], [7.35, .85], [9.85, .85]].forEach((c, i) => add('bench leg ' + i, c[0] - .025, c[0] + .025, c[1] - .025, c[1] + .025, 0, .82));
add('bench lower shelf', 7.35, 9.85, .25, .85, .2375, .2625);
add('bench cardboard stack', 7.75, 8.25, .39, .75, .285, .345);
const r = window.__grocery.collisions(1), by = {};
r.hits.filter(h => /bench/.test(h.obstacle)).forEach(h => { const k = h.arm + ' ' + h.part + ' / ' + h.obstacle; (by[k] = by[k] || {n: 0, max: 0, f0: h.frame, f1: h.frame}); by[k].n++; by[k].max = Math.max(by[k].max, h.depth_mm); by[k].f1 = h.frame; });
const m = K.marks, p = K.baseAt(m.atBench);
return JSON.stringify({frames_checked: r.frames, bench_hits: by, base_at_bench: [p.x, p.y, p.yaw], all_hits: r.hits.length});

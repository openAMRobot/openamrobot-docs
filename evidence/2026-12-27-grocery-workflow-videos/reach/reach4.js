const K = window.__groceryKit, an = K.an, out = [];
const hand = (pitch, yaw, s) => { const a = pitch * Math.PI / 180, y = yaw * Math.PI / 180; return {a: [Math.cos(a) * Math.cos(y), Math.cos(a) * Math.sin(y), -Math.sin(a)], c: [-s * Math.sin(y), s * Math.cos(y), 0]}; };
const ok = (side, p, h, sh) => { const s = side === 'L' ? 'left' : 'right'; let r = an.solve(s, {p, a: h.a, c: h.c, strict: true}, sh, .06); if (!r.ok) { let q = null; for (let hh = sh + .12; hh >= sh - 1e-6; hh -= .02) { const k = an.solve(s, {p, a: h.a, c: h.c, strict: true}, Math.max(sh, hh), .06, q ? [q] : undefined); q = k.ok ? k.q : null; r = k; } } return r.ok ? 'O' : '.'; };
const yaws = [0, 45, 90, 135, 180, -135, -90, -45];
const T = (label, side, pts, pitch, sh) => { let s = label + ' pitch ' + pitch + ' sh ' + sh + '\n'; for (const sg of [1, -1]) for (const y of yaws) { let row = '   roll ' + (sg > 0 ? '+' : '-') + ' yaw ' + String(y).padStart(4) + ': '; let any = false; for (const p of pts) { const o = ok(side, p, hand(pitch, y, sg), sh); row += o; if (o === 'O') any = true; } if (any) s += row + '\n'; } out.push(s); };
// TCP positions for symmetric grasp point (item centre) so that yaw does not move it: cans / bottles; cartons use the centre top too
T('L tote slots TCP [front-out .31,.222 | front-in .31,.122 | rear .19,.172] z=.535, then z=.50, then over z=.78', 'L', [[.31, .222, .535], [.31, .122, .535], [.19, .172, .535], [.31, .222, .50], [.31, .122, .50], [.19, .172, .50], [.31, .222, .78], [.31, .122, .78], [.19, .172, .78]], 45, .99);
T('L tote slots, same', 'L', [[.31, .222, .535], [.31, .122, .535], [.19, .172, .535], [.31, .222, .50], [.31, .122, .50], [.19, .172, .50], [.31, .222, .78], [.31, .122, .78], [.19, .172, .78]], 60, .99);
T('L shelf [S1 .60 | S1 .635 | S2 .94 | S2 .975 | S2 1.02] x=.66 y=.16', 'L', [[.66, .16, .60], [.66, .16, .635], [.66, .16, .94], [.66, .16, .975], [.66, .16, 1.02]], 45, .99);
T('L shelf same', 'L', [[.66, .16, .60], [.66, .16, .635], [.66, .16, .94], [.66, .16, .975], [.66, .16, 1.02]], 60, .99);
T('L handover [.60,0,.915 | .60,.06,.915 | .55,.0,.95 | .60,0,.99]', 'L', [[.60, 0, .915], [.60, .06, .915], [.55, 0, .95], [.60, 0, .99]], 60, .99);
T('L handover same', 'L', [[.60, 0, .915], [.60, .06, .915], [.55, 0, .95], [.60, 0, .99]], 45, .99);
return out.join('\n');

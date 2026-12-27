// storyboard: IK log, marks, one still per shot (55 % of the shot, cards at 60 %), plus extra video times in window.__sbExtra
const G = window.__grocery, K = window.__groceryKit, st = window.__store, sc = (st.scene || 'a').toLowerCase(), out = [];
out.push({name: 'grocery_ik_' + sc + '.bin', url: G.ikLog()});
out.push({n: G.errors.length, errors: G.errors.slice(0, 40), ik: st.ik, frames: st.frames, T: st.T, marks: Object.fromEntries(Object.entries(K.marks).map(([k, v]) => [k, +v.toFixed(1)])), shots: st.shots.map(s => [s.name.slice(0, 30), +s.v0.toFixed(2), s.dur, s.t0 === undefined ? null : +s.t0.toFixed(1), s.speed])});
const qs = new URLSearchParams(location.search), sel = qs.get('sb') ? qs.get('sb').split(',').map(Number) : null; window.__sbExtra = qs.get('sbx') ? qs.get('sbx').split(',').map(v => ['t' + v, +v]) : [];
st.shots.forEach((s, i) => { if (sel && sel.indexOf(i) < 0) return; out.push({name: 'shot_' + String(i).padStart(2, '0') + '.png', url: window.__renderAt(s.v0 + s.dur * (s.card ? .6 : .55))}); });
for (const [name, tv] of (window.__sbExtra || [])) out.push({name: 'x_' + name + '.png', url: window.__renderAt(tv)});
return out;

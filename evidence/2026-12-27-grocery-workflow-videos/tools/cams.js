// free-camera stills: URL parameter cams = JSON [[name, time or "mark+dt", [px,py,pz,tx,ty,tz,fov]], ...]
const G = window.__grocery, K = window.__groceryKit, qs = new URLSearchParams(location.search), list = JSON.parse(qs.get('cams')), out = [];
const tm = v => typeof v === 'number' ? v : (m => K.marks[m[1]] + (m[2] ? +m[2] : 0))(/^([A-Za-z0-9_]+)([+-][\d.]+)?$/.exec(v));
out.push({n: G.errors.length, errors: G.errors.slice(0, 20), marks: Object.fromEntries(Object.entries(K.marks).map(([k, v]) => [k, +v.toFixed(1)]))});
for (const [name, t, cam] of list) out.push({name: 'c_' + name + '.png', url: G.still(tm(t), cam)});
return out;

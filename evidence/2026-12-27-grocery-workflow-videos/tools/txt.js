// on-screen texts that are shown for under 3 s (review check): shot.js "grocery=A" txt.js <outdir>
var st = window.__store, K = window.__groceryKit, out = [];
var TX = K.texts;
TX.forEach(function (e) { var d = e.b - e.a; if (d < 2.995 && !/status chip/.test(e.kind)) out.push(e.kind.slice(0, 16) + ' | ' + e.a.toFixed(2) + ' to ' + e.b.toFixed(2) + ' (' + d.toFixed(2) + ' s) | ' + e.text); });
out.push('texts ' + TX.length + ', under 3 s: ' + out.length + ', frames ' + st.frames + ', T ' + st.T + ', errors ' + (window.__grocery && window.__grocery.errors ? window.__grocery.errors.length : '?'));
return out;

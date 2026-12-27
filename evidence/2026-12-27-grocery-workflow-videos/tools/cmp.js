// compare: render given frames now and return them (URL parameter fr = comma list of frame numbers)
const qs = new URLSearchParams(location.search), out = [];
for (const f of qs.get('fr').split(',').map(Number)) out.push({name: 'f_' + String(f).padStart(5, '0') + '.png', url: window.__renderFrame(f)});
return out;

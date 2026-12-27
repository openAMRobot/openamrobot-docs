// shot list of a scene as markdown: shot, time, duration, speed, camera, robot action (the shot name), on-screen texts
const K = window.__groceryKit, st = window.__store, out = [], f = v => (Math.round(v * 100) / 100).toFixed(2), g = v => Math.round(v * 100) / 100;
const cards = {'title card': 'title card (dark background, orange accent)', 'roadmap card': 'roadmap card: "Next on the roadmap, in design" with two lines and the small line'};
out.push('| # | Shot and robot action | Video time (s) | Duration (s) | Speed | Camera | On-screen text |', '|---|---|---|---|---|---|---|');
K.shots.forEach((s, i) => {
  let cam;
  if (s.card) cam = 'card, no scene';
  else { const a = s.cam(0, s.t0, 0), b = s.cam(1, s.t1, s.dur);
    cam = a === 'head' ? 'head camera frame, full screen (90 degrees horizontal)' : `from (${g(a[0])}, ${g(a[1])}, ${g(a[2])}) to (${g(b[0])}, ${g(b[1])}, ${g(b[2])}) m, looking at (${g(b[3])}, ${g(b[4])}, ${g(b[5])}) m, ${g(b[6])} degrees` + (s.inset ? '; head camera inset' : ''); }
  const tx = K.texts.filter(t => Math.min(t.b, s.v0 + s.dur) - Math.max(t.a, s.v0) > .08).map(t => `${t.kind}: "${t.text}" (${f(Math.max(t.a, s.v0))} to ${f(Math.min(t.b, s.v0 + s.dur))})`);
  if (s.card && s.cardText) tx.unshift('card: "' + s.cardText + '"');
  out.push(`| ${i + 1} | ${s.name} | ${f(s.v0)} to ${f(s.v0 + s.dur)} | ${f(s.dur)} | ${s.card ? '1x' : (Math.round(s.speed * 10) / 10) + 'x'} | ${cam} | ${tx.join('<br>') || ' '} |`);
});
out.push('', `Frames: ${st.frames} at ${st.fps || 24} fps, ${f(st.T)} s. Corner caption on every frame: "OpenAMRobot 2.0, simulation visualization, Nx speed" with the speed of the shot.`);
return out.join('\n');

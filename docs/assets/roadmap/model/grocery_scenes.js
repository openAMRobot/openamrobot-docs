/* SPDX-License-Identifier: MIT
 * OpenAMRobot 2.0 roadmap: sites, robot tasks, camera shots and on-screen texts of the grocery workflow videos
 * (robot.html?render=1&grocery=A|B|C|X|M, engine: model/grocery.js). Simulation visualization.
 *  A  compact fulfilment hub: replenishment, then order picking
 *  B  discount store before opening: shelf-ready case exchange (the case carrier is a concept, not part of rev 4.6 issue 6)
 *  C  supermarket: morning readiness, item by item
 *  X  cards of the combined video (opening, roadmap, end)
 *  M  model check: the STEP-based robot alone (stills against the package renders)
 * Generic sites: no retailer, no product brand, invented plain labels, staff as simple neutral figures.
 */
(function () {
  'use strict';
  var S = (window.__groceryScenes = {});
  var K, T, PI = Math.PI, D2R = PI / 180;
  var COVER = .296, RISER = .12, TOTE = {L: .38, W: .228, H: .2, A: .004, X: .19, Y: .172}, TOTE_FLOOR = COVER + RISER + TOTE.A;

  // ================================================================= site kit
  function lights(o) {
    var sc = K.scene;
    sc.children.forEach(function (c) { if (c.isHemisphereLight) { c.intensity = o.hemi; if (o.sky) c.color.set(o.sky); if (o.ground) c.groundColor.set(o.ground); } });
    var key = K.sim.key, c = key.shadow.camera;
    key.intensity = o.key;
    key.color.set(o.keyColor || '#ffffff');
    key.position.set(o.cx + (o.dx === undefined ? 2.2 : o.dx), o.cy + (o.dy === undefined ? -3 : o.dy), 11);
    key.target.position.set(o.cx, o.cy, 0); key.target.updateMatrixWorld();
    c.left = -o.r; c.right = o.r; c.top = o.r; c.bottom = -o.r; c.near = 1; c.far = 30; c.updateProjectionMatrix();
    (o.fills || []).forEach(function (f) {
      var l = new T.DirectionalLight(f[4] || '#ffffff', f[3]);
      l.position.set(o.cx + f[0], o.cy + f[1], f[2]); l.target.position.set(o.cx, o.cy, 1);
      sc.add(l); sc.add(l.target); l.target.updateMatrixWorld();
    });
    if (o.area !== undefined) sc.traverse(function (c) { if (c.isRectAreaLight) { c.intensity *= o.area; if (o.areaColor) c.color.set(o.areaColor); } });  // the page's ceiling panels
    K.renderer.toneMappingExposure = o.exposure || 1.05;
    sc.background = new T.Color(o.bg || '#1b2026');
  }
  function room(o) {  // floor with joints, walls, ceiling and ceiling light panels
    var nb = new K.Batch(), w = o.x1 - o.x0, d = o.y1 - o.y0, cx = (o.x0 + o.x1) / 2, cy = (o.y0 + o.y1) / 2, h = o.h || 3.2;
    var ft = K.ctex(512, 512, function (x) {
      x.fillStyle = o.floor; x.fillRect(0, 0, 512, 512);
      for (var i = 0; i < 900; i++) { x.fillStyle = 'rgba(' + (i % 2 ? '255,255,255' : '0,0,0') + ',' + (.012 + (i * 7 % 13) * .002) + ')'; x.fillRect((i * 193) % 512, (i * 331) % 512, 3 + i % 5, 3 + (i * 3) % 5); }
      x.strokeStyle = o.joint; x.lineWidth = 4; x.strokeRect(0, 0, 512, 512);
    });
    ft.wrapS = ft.wrapT = T.RepeatWrapping; ft.repeat.set(w / o.tile, d / o.tile);
    var floor = new T.Mesh(new T.PlaneGeometry(w, d), new T.MeshStandardMaterial({map: ft, roughness: o.floorRough || .5, metalness: 0}));
    floor.position.set(cx, cy, 0); floor.receiveShadow = true; K.world.add(floor);
    var wall = K.mat(o.wall, .9), skirt = K.mat(o.skirt || '#6b7178', .8), ceil = K.mat(o.ceil || '#d8dbde', .95);
    nb.box(wall, cx, o.y0 - .05, h / 2, w + .2, .1, h).box(wall, cx, o.y1 + .05, h / 2, w + .2, .1, h).box(wall, o.x0 - .05, cy, h / 2, .1, d, h).box(wall, o.x1 + .05, cy, h / 2, .1, d, h);
    nb.box(skirt, cx, o.y0 + .006, .05, w, .012, .1).box(skirt, cx, o.y1 - .006, .05, w, .012, .1).box(skirt, o.x0 + .006, cy, .05, .012, d, .1).box(skirt, o.x1 - .006, cy, .05, .012, d, .1);
    nb.box(ceil, cx, cy, h + .03, w + .2, d + .2, .06);
    var on = new T.MeshStandardMaterial({color: '#ffffff', emissive: o.lamp || '#ffffff', emissiveIntensity: o.lampOn === undefined ? 1.6 : o.lampOn, roughness: .6}),
      off = new T.MeshStandardMaterial({color: '#aeb4ba', emissive: '#ffffff', emissiveIntensity: .05, roughness: .6}), frame = K.mat('#8d949b', .6, .3);
    (o.lampRows || []).forEach(function (r, ri) {  // r: [x, y0, y1] rows of panels along y, or ['x', y, x0, x1]
      var along = r[0] === 'x', a0 = along ? r[2] : r[1], a1 = along ? r[3] : r[2], n = Math.floor((a1 - a0) / 1.6);
      for (var i = 0; i <= n; i++) {
        var a = a0 + (a1 - a0) * (n ? i / n : .5), lit = !o.lampSkip || !o.lampSkip(ri, i), px = along ? a : r[0], py = along ? r[1] : a;
        nb.box(lit ? on : off, px, py, h - .035, along ? 1.2 : .28, along ? .28 : 1.2, .03);
        nb.box(frame, px, py, h - .012, along ? 1.26 : .34, along ? .34 : 1.26, .024);
      }
    });
    nb.build(K.world, {cast: false});
    [[o.x0 - .1, o.y0 - .2, o.x1 + .1, o.y0], [o.x0 - .1, o.y1, o.x1 + .1, o.y1 + .2], [o.x0 - .2, o.y0, o.x0, o.y1], [o.x1, o.y0, o.x1 + .2, o.y1]].forEach(function (b, i) {
      K.colliders.push({name: 'wall ' + i, box: new T.Box3(new T.Vector3(b[0], b[1], 0), new T.Vector3(b[2], b[3], h))});
    });
  }
  function marks(list, color, h) {  // painted floor lines: [x0, y0, x1, y1, width]
    var b = new K.Batch(), m = K.mat(color || '#e8c21f', .7);
    list.forEach(function (l) { var dx = l[2] - l[0], dy = l[3] - l[1], len = Math.hypot(dx, dy); b.push((l[0] + l[2]) / 2, (l[1] + l[3]) / 2, 0, Math.atan2(dy, dx)).box(m, 0, 0, (h || .0015), len, l[4] || .06, .002).pop(); });
    b.build(K.world, {cast: false});
  }
  // gondola shelf: local frame x into the shelf from its front edge (x = 0), y along the shelf, z up
  function shelf(b, o) {
    var D = o.depth || .4, L = o.len, zs = o.levels, top = o.top || 1.95, frame = K.mat(o.frame || '#5b6168', .6, .3), board = K.mat(o.board || '#e3e5e7', .55, .1),
      back = K.mat(o.back || '#d3d6da', .75), rail = K.mat('#f4f5f6', .5), lab = K.mat(o.label || '#fff1b8', .6), ink = K.mat('#454b52', .6), i, y;
    b.push(o.x, o.y, 0, o.yaw);
    b.cbox(o.name + ' back panel', back, D + .012, 0, top / 2, .024, L, top);
    b.cbox(o.name + ' plinth', frame, D / 2 + .03, 0, (zs[0] - .03) / 2, D - .06, L, zs[0] - .03);
    var bays = Math.max(1, Math.round(L / 1.25));
    for (i = 0; i <= bays; i++) b.box(frame, D - .025, -L / 2 + i * L / bays, top / 2, .05, .03, top);
    zs.forEach(function (z) {
      b.cbox(o.name + ' shelf at ' + z.toFixed(2), board, D / 2, 0, z - .0125, D, L, .025);
      b.box(rail, -.003, 0, z - .021, .006, L, .042);
      for (y = -L / 2 + .07; y < L / 2 - .05; y += .154) {  // shelf labels: bars only, no readable prices
        b.box(lab, -.0066, y, z - .021, .0012, .056, .03);
        b.box(ink, -.0074, y - .01, z - .026, .0006, .026, .005).box(ink, -.0074, y + .012, z - .015, .0006, .014, .004);
      }
    });
    if (o.sign) b.box(K.mat(o.sign, .6), D / 2, 0, top + .09, D * .6, L * .96, .16);
    b.pop();
    var c = Math.cos(o.yaw), s = Math.sin(o.yaw);
    return {x: o.x, y: o.y, yaw: o.yaw, D: D, L: L, zs: zs, name: o.name, W: function (lx, ly, lz) { return [o.x + c * lx - s * ly, o.y + s * lx + c * ly, lz]; }};
  }
  // facings of one product between y0 and y1 (shelf frame) on the level z; 17 mm between facings, 35 mm (o.gap) where the
  // arms work, so that the fingers pass between the products; o.free: the place behind a product that an arm takes stays empty
  function fill(sh, z, y0, y1, name, o) {
    o = o || {};
    var p = K.PT[K.VAR[name].type], gap = o.gap === undefined ? .017 : o.gap, pitch = p.w + gap, rows = o.rows || Math.max(1, Math.floor((sh.D - .03) / (p.d + .006))),
      n = Math.floor((y1 - y0 + gap + 1e-6) / pitch), off = (y1 - y0 - (n * pitch - gap)) / 2, out = [];
    var dynI = (o.dyn || []).map(function (ly) { return Math.max(0, Math.min(n - 1, Math.round((ly - y0 - off - p.w / 2) / pitch))); });  // lanes whose front product is a moving item
    for (var i = 0; i < n; i++) for (var r = 0; r < rows; r++) {
      var ly = y0 + off + p.w / 2 + i * pitch, lx = .012 + p.d / 2 + r * (p.d + .006), w = sh.W(lx, ly, z), e = {i: i, r: r, l: [lx, ly, z], w: w, yaw: sh.yaw, name: name};
      if (r === 0 && dynI.indexOf(i) >= 0) e.dyn = true; else if ((o.free && r === 1 && dynI.indexOf(i) >= 0) || (o.skip && o.skip(i, r))) e.empty = true; else K.stockAt(name, w[0], w[1], w[2], sh.yaw);
      out.push(e);
    }
    return out;
  }
  function fillRow(sh, z, list, gap) {  // list: [y0, y1, product] along the shelf
    list.forEach(function (l) { fill(sh, z, l[0], l[1], l[2], {gap: gap}); });
  }
  var PEOPLE = ['pasta', 'soup', 'tea', 'peas', 'cocoa', 'apple', 'muesli', 'corn', 'rice', 'beans', 'water', 'oats'];
  function fillPeople(sh, z, seed, gap) {  // a full level outside the robot's tasks
    var y = -sh.L / 2 + .05, i = seed || 0;
    while (y < sh.L / 2 - .3) { var len = .42 + ((i * 7) % 3) * .12; if (y + len > sh.L / 2 - .05) len = sh.L / 2 - .05 - y; fill(sh, z, y, y + len, PEOPLE[i % PEOPLE.length], {gap: gap === undefined ? .006 : gap}); y += len + .03; i++; }
  }
  function faceLabel(parent, tex, w, h, pos, normal) {
    var m = new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshStandardMaterial({map: tex, roughness: .6})), n = new T.Vector3().fromArray(normal), up = new T.Vector3(0, 0, 1);
    m.quaternion.setFromRotationMatrix(new T.Matrix4().makeBasis(new T.Vector3().crossVectors(up, n), up, n));
    m.position.fromArray(pos);
    parent.add(m);
    return m;
  }
  function textTex(text, w, h, bg, ink, px) {
    return K.ctex(w, h, function (x) { x.fillStyle = bg; x.fillRect(0, 0, w, h); x.fillStyle = ink; x.font = '700 ' + (px || h * .56) + 'px "Barlow Semi Condensed", sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(text, w / 2, h / 2 + 2); });
  }
  function tote(color, text) {  // the tote of the robot page (380 x 228 x 200 mm), origin bottom centre
    var g = new T.Group(), b = new K.Batch(), L = TOTE.L, Wd = TOTE.W, Hh = TOTE.H, a = TOTE.A, m = K.mat(color, .6), blk = K.mat('#16181a', .6);
    b.box(m, 0, 0, a / 2, L, Wd, a).box(m, 0, Wd / 2 - a / 2, Hh / 2, L, a, Hh).box(m, 0, -Wd / 2 + a / 2, Hh / 2, L, a, Hh).box(m, L / 2 - a / 2, 0, Hh / 2, a, Wd, Hh).box(m, -L / 2 + a / 2, 0, Hh / 2, a, Wd, Hh);
    b.box(m, 0, Wd / 2 + .002, Hh - .004, L + .012, .012, .008).box(m, 0, -Wd / 2 - .002, Hh - .004, L + .012, .012, .008).box(m, L / 2 + .002, 0, Hh - .004, .012, Wd, .008).box(m, -L / 2 - .002, 0, Hh - .004, .012, Wd, .008);
    b.box(blk, L / 2 + .0005, 0, Hh - .035, .004, .09, .03).box(blk, -L / 2 - .0005, 0, Hh - .035, .004, .09, .03);
    b.build(g);
    if (text) {
      var tx = textTex(text, 384, 128, '#ffffff', '#111417');
      faceLabel(g, tx, .12, .04, [L / 2 + .003, 0, Hh - .09], [1, 0, 0]);
      faceLabel(g, tx, .15, .05, [0, Wd / 2 + .0085, Hh - .075], [0, 1, 0]);
      faceLabel(g, tx, .15, .05, [0, -Wd / 2 - .0085, Hh - .075], [0, -1, 0]);
    }
    return g;
  }
  function toteItem(color, text) { var it = new K.Item(tote(color, text), {kind: 'tote', name: text || 'tote'}); it.size = [TOTE.L, TOTE.W, TOTE.H]; return it; }
  function risers(sides) {  // 120 mm tote risers on the cover, beside the lift
    // The top frame carries the whole tote. The four legs stand on the flat part of the cover (up to 0.22 m from the
    // centre line and 0.32 m ahead of the base origin, measured on the STEP mesh); the outer and the front part of the
    // frame reach over the bevelled edge of the cover.
    var alu = K.M.classMaterial(T, 'satin_aluminium', 0xC9CDD2), L = TOTE.L, Wd = TOTE.W, LX = [-L / 2 + .01, .30 - TOTE.X], LY = [-(Wd / 2 - .01), .205 - TOTE.Y];
    (sides || [1, -1]).forEach(function (s) {
      var g = new T.Group(), b = new K.Batch();
      [-1, 1].forEach(function (c) { b.box(alu, 0, c * (Wd / 2 - .01), RISER - .01, L, .02, .02).box(alu, c * (L / 2 - .01), 0, RISER - .01, .02, Wd - .04, .02); });
      b.box(alu, 0, s * LY[1], RISER - .01, L - .04, .02, .02);
      LX.forEach(function (x) { b.box(alu, x, s * (LY[0] + LY[1]) / 2, RISER - .01, .02, LY[1] - LY[0] - .02, .02); LY.forEach(function (y) { b.box(alu, x, s * y, (RISER - .02) / 2, .02, .02, RISER - .02); }); });
      b.build(g);
      g.position.set(TOTE.X, s * TOTE.Y, COVER);
      K.robot.g.add(g);
    });
  }
  function hidePageTotes() { K.robot.totes.left.visible = K.robot.totes.right.visible = false; }
  // simple neutral staff figure, no face; arms follow two hand targets (hanging, or forward to carry)
  function figure(o) {
    o = o || {};
    var g = new T.Group(), top = K.mat(o.top || '#5f6f80', .85), legs = K.mat(o.legs || '#333b45', .9), head = K.mat('#c3c8ce', .75), vest = K.mat(o.vest || '#e4e7ea', .8);
    var mk = function (geo, m) { var me = new T.Mesh(geo, m); me.castShadow = me.receiveShadow = true; g.add(me); return me; };
    var torso = new T.CapsuleGeometry(.165, .36, 6, 14); torso.rotateX(PI / 2);
    mk(torso, top).position.set(0, 0, 1.2);
    var vg = new T.CylinderGeometry(.172, .18, .3, 14); vg.rotateX(PI / 2);
    mk(vg, vest).position.set(0, 0, 1.2);
    mk(new T.SphereGeometry(.105, 18, 14), head).position.set(0, 0, 1.63);
    var lg = new T.CylinderGeometry(.07, .06, .9, 10); lg.rotateX(PI / 2); lg.translate(0, 0, -.45);
    var l1 = mk(lg, legs), l2 = mk(lg, legs);
    l1.position.set(0, .09, .92); l2.position.set(0, -.09, .92);
    var ag = new T.CylinderGeometry(.045, .04, 1, 8); ag.rotateX(PI / 2); ag.translate(0, 0, .5);
    var a1 = mk(ag, top), a2 = mk(ag, top), hand = new T.Object3D();
    g.add(hand);
    var act = new K.Actor(g, o.x, o.y, o.yaw || 0), z = new T.Vector3(0, 0, 1), v = new T.Vector3();
    act.hand = hand;
    act.update = function (t) {
      var p = act.pose.at(t), p0 = act.pose.at(t - .1), ph = (p[0] + p[1]) * 4.2, sw = Math.sin(ph) * .26 * Math.min(1, Math.hypot(p[0] - p0[0], p[1] - p0[1]) / .05), c = act.k.carry ? act.k.carry.at(t) : 0, hz = act.k.hz ? act.k.hz.at(t) : 1.02, hx = act.k.hx ? act.k.hx.at(t) : .36;
      l1.rotation.y = sw; l2.rotation.y = -sw;
      [[a1, 1], [a2, -1]].forEach(function (a) {
        var sx = 0, sy = a[1] * .225, sz = 1.42, hxx = K.lerp(.02 - a[1] * sw * .25, hx, c), hy = K.lerp(a[1] * .25, a[1] * .15, c), hzz = K.lerp(.84, hz, c);
        v.set(hxx - sx, hy - sy, hzz - sz);
        a[0].position.set(sx, sy, sz); a[0].scale.set(1, 1, Math.min(.66, v.length()));
        a[0].quaternion.setFromUnitVectors(z, v.normalize());
      });
      hand.position.set(hx, 0, hz - .02);
    };
    return act;
  }
  function rollCage(b, x, y, yaw, o) {  // wire roll cage 720 x 800, 1.7 m (o.w, o.d: another footprint)
    o = o || {};
    var m = K.mat('#8e959c', .45, .6), base = K.mat('#4a5057', .6, .3), w = o.w || .72, d = o.d || .8, h = 1.7, i;
    b.push(x, y, 0, yaw || 0);
    b.cbox('roll cage', base, 0, 0, .17, w, d, .04);
    [[-1, -1], [1, -1], [-1, 1], [1, 1]].forEach(function (c) { b.cyl(K.mat('#22262a', .7), c[0] * (w / 2 - .07), c[1] * (d / 2 - .07), .075, .06, .04, 'y', 12); });
    var sides = o.open === 'front' ? [[0, d / 2, w, 0], [-w / 2, 0, 0, d], [w / 2, 0, 0, d]] : [[0, d / 2, w, 0], [0, -d / 2, w, 0], [-w / 2, 0, 0, d], [w / 2, 0, 0, d]];
    sides.forEach(function (s) {
      var n = 6, len = s[2] || s[3];
      for (i = 0; i <= n; i++) b.box(m, s[0] + (s[2] ? (i / n - .5) * len : 0), s[1] + (s[3] ? (i / n - .5) * len : 0), .19 + (h - .19) / 2, .012, .012, h - .19);
      [.5, 1.0, 1.4, h].forEach(function (z) { b.box(m, s[0], s[1], z, s[2] ? len : .012, s[3] ? len : .012, .012); });
    });
    b.pop();
  }
  function pallet(b, x, y, yaw) {
    var m = K.mat('#b08a5a', .85), i;
    b.push(x, y, 0, yaw || 0);
    for (i = 0; i < 5; i++) b.box(m, 0, -.4 + i * .2, .133, 1.2, .1, .022);
    for (i = 0; i < 3; i++) { b.box(m, -.55 + i * .55, 0, .111, .1, .8, .022); [-.35, 0, .35].forEach(function (yy) { b.box(m, -.55 + i * .55, yy, .061, .1, .1, .078); }); b.box(m, -.55 + i * .55, 0, .011, .1, .8, .022); }
    K.colliders.push({name: 'pallet', box: new T.Box3(new T.Vector3(x - .62, y - .62, 0), new T.Vector3(x + .62, y + .62, .15))});
    b.pop();
  }
  function bench(b, x, y, yaw, len) {  // packing and consolidation bench
    var top = K.mat('#c9a36a', .6), leg = K.mat('#5b6168', .5, .4), d = .7, h = .86, pad = K.mat('#2f3740', .8), roll = K.mat('#b9895a', .8), pk = K.mat('#b99a6b', .85);
    b.push(x, y, 0, yaw || 0);
    b.cbox('packing bench', top, 0, 0, h - .02, len, d, .04);
    [[-1, -1], [1, -1], [-1, 1], [1, 1]].forEach(function (c) { b.box(leg, c[0] * (len / 2 - .05), c[1] * (d / 2 - .05), (h - .04) / 2, .05, .05, h - .04); });
    b.box(leg, 0, 0, .25, len - .1, d - .1, .025);
    b.box(leg, 0, d / 2 - .03, h + .35, len, .03, .7).box(K.mat('#e9ecef', .7), 0, d / 2 - .05, h + .45, len - .2, .012, .4);
    b.box(pad, -len / 2 + .35, -.05, h + .003, .5, .4, .006);
    b.cyl(roll, len / 2 - .3, .18, h + .06, .06, .12, 'y', 16).cyl(roll, len / 2 - .5, .2, h + .05, .05, .1, 'y', 16);
    for (var i = 0; i < 5; i++) b.box(pk, len / 2 - .7 - i * .004, -.02, .29 + i * .012, .5, .36, .01);
    b.pop();
  }
  function dock(b, x, y, yaw) {  // charging dock with power: cabinet, status light, contact block, cable to the wall
    var body = K.mat('#e7eaed', .5), dark = K.mat('#2a2f35', .6), led = new T.MeshStandardMaterial({color: '#59e08a', emissive: '#35d06f', emissiveIntensity: 1.4}), cab = K.mat('#1b1e21', .7);
    b.push(x, y, 0, yaw || 0);
    b.cbox('charging dock', body, 0, 0, .4, .5, .22, .8).box(dark, 0, -.115, .22, .3, .012, .1).box(led, 0, -.114, .66, .26, .01, .025);
    b.box(K.mat('#f1c232', .6), .17, -.113, .52, .06, .008, .06).box(dark, .17, -.118, .52, .03, .004, .03);
    b.box(cab, -.28, .06, .012, .08, .02, .02).box(cab, -.31, .08, .2, .02, .02, .4).box(K.mat('#dfe2e5', .6), -.31, .1, .42, .09, .02, .09);
    b.pop();
  }
  function crateStack(b, x, y, n, color) { var m = K.mat(color || '#3a6ea5', .6); for (var i = 0; i < n; i++) { b.box(m, x, y, .012 + i * .21, .6, .4, .008).box(m, x, y - .196, .11 + i * .21, .6, .008, .2).box(m, x, y + .196, .11 + i * .21, .6, .008, .2).box(m, x - .296, y, .11 + i * .21, .008, .4, .2).box(m, x + .296, y, .11 + i * .21, .008, .4, .2); } }
  function cartonBox(b, x, y, z, sx, sy, sz, yaw, col) { b.push(x, y, z, yaw || 0).box(K.mat(col || '#b99a6b', .85), 0, 0, sz / 2, sx, sy, sz).box(K.mat('#d8c7a4', .7), 0, 0, sz + .0005, sx * .12, sy, .001).pop(); }
  function trolley(color) {  // the picker's trolley with a tote
    var g = new T.Group(), b = new K.Batch(), m = K.mat('#8e959c', .45, .6), blk = K.mat('#22262a', .7);
    b.box(m, 0, 0, .2, .7, .46, .03).box(m, 0, 0, .62, .7, .46, .02);
    [[-1, -1], [1, -1], [-1, 1], [1, 1]].forEach(function (c) { b.box(m, c[0] * .33, c[1] * .21, .5, .025, .025, 1.0); b.cyl(blk, c[0] * .3, c[1] * .2, .06, .06, .035, 'y', 12); });
    b.box(m, -.37, 0, 1.0, .025, .46, .025);
    b.build(g);
    var t = tote(color || '#7a8794', null); t.position.set(.02, 0, .63); g.add(t);
    return g;
  }
  function bag(col) { var g = new T.Group(), b = new K.Batch(); b.box(K.mat(col || '#c7a878', .85), 0, 0, .09, .13, .09, .18).box(K.mat('#b3925f', .85), 0, 0, .185, .12, .012, .012); b.build(g); return g; }

  // ================================================================= robot skills (goals in the robot frame)
  function gTop(it, p, pitch, gx) { var a = (pitch || 45) * D2R, m = it.meta; return {p: [p[0] - m.d / 2 + (gx === undefined ? m.gx : gx), p[1], p[2] + m.h - m.gz], a: [Math.cos(a), 0, -Math.sin(a)], c: [0, 1, 0]}; }
  function gRear(it, p) { var m = it.meta; return {p: [p[0] - m.d / 2 + Math.min(.04, m.d / 2), p[1], p[2] + Math.min(.05, m.h * .4)], a: [1, 0, 0], c: [0, 1, 0]}; }
  function off(g, dx, dy, dz) { return {p: [g.p[0] + dx, g.p[1] + dy, g.p[2] + dz], a: g.a, c: g.c}; }
  function back(g, d) { return {p: g.p.map(function (v, k) { return v - g.a[k] * d; }), a: g.a, c: g.c}; }
  function restR(it) { return it.rest.frame === 'world' ? K.toRobot(it.rest.p) : it.rest.p; }
  // grasp point of a product: on its vertical centre line, below the top (the yaw of the hand does not move it)
  function tcp(it, p) { return [p[0], p[1], p[2] + it.meta.h - it.meta.gz]; }
  var YAWS_SHELF = {L: [0, -45, 45, -90], R: [0, 45, -45, 90]}, YAWS_ANY = {L: [0, -45, 45, -90, 90, 180, -135, 135], R: [0, 45, -45, 90, -90, 180, 135, -135]};
  function cyl(it) { return it.meta.type !== 'carton'; }
  function yawR(it) { return it.rest.frame === 'world' ? it.rest.yaw - K.basePose().yaw : it.rest.yaw; }
  function opened(side, w) { return function () { K.grip(side, Math.min(.088, w + .018), .3, K.tl.c[side] - .5); }; }
  // Grasp rules found with the page kinematics (lift down, 0.99): the hand always points 45 degrees down. At a shelf it
  // points into the shelf (cartons) or up to 45 degrees inwards (cans, bottles); in a tote it comes over the outer long
  // wall (yaw -90 left, +90 right). Only the yaw changes on the way, so a carried product stays level.
  var PITCH = 45, TY = {L: -90, R: 90}, RIM = COVER + RISER + TOTE.H, DZ = RIM + .02 - TOTE_FLOOR, HANDP = [.5, 0, .8];
  function sgn(side) { return side === 'L' ? 1 : -1; }
  function hold(it, p, iy, hy, roll, gx, gz) { var m = it.meta, c = Math.cos(iy * D2R), s = Math.sin(iy * D2R); return K.hand([p[0] + (gx || 0) * c, p[1] + (gx || 0) * s, p[2] + m.h - (gz === undefined ? m.gz : gz)], PITCH, hy, roll); }
  // one arm: product from a shelf into its tote
  function pickPlace(side, it, slot, o) {
    o = o || {};
    var ty = TY[side], ps = tcp(it, restR(it)), pt = tcp(it, slot), w = it.meta.w, y0 = yawR(it), nm = it.meta.name;
    var pl = K.plan(side, [{ps: [ps], pitch: PITCH, yaws: cyl(it) ? YAWS_SHELF[side] : [0]}, {ps: [pt, [pt[0], pt[1], pt[2] + DZ]], pitch: PITCH, yaws: [ty]}], 'pick ' + nm);
    var g = K.hand(ps, PITCH, pl.yaw[0], pl.roll), gt = K.hand(pt, PITCH, ty, pl.roll);
    var cands = [[-.03, 0, .06], [0, 0, .06], [-.06, 0, .03], [-.05, sgn(side) * .02, .04], g.a.map(function (v) { return -v * .08; })];
    // the hand first comes to a point in front of the shelf, at the height of its approach, and goes in from the aisle;
    // a direct joint move from the stowed pose or from the tote would swing it through the shelf front
    K.armInto(side, g, cands, {q: pl.q[0][0], label: 'grasp ' + nm, min: .03, planOnly: true});
    var sh = K.tl.lift.end(), qs = K.tl.last[side][0], Gs = K.fkGoal(side, qs, sh), gp = null, qp = null;
    [.16, .12, .08].forEach(function (dx) { if (qp) return; gp = {p: [Gs.p[0] - dx, Gs.p[1], Gs.p[2]], a: Gs.a, c: Gs.c}; qp = K.ikNear(side, gp, sh, qs, 1.4); });
    if (qp) { var F0 = K.fkPose(side, K.tl.q[side].end(), sh); K.armInto(side, gp, [F0.p[0] - gp.p[0], F0.p[1] - gp.p[1], F0.p[2] - gp.p[2]], {q: qp, label: 'to the shelf front ' + nm, min: 0, v: .3}); }
    K.armInto(side, g, cands, {q: pl.q[0][0], label: 'grasp ' + nm, pre: opened(side, w), waitUntil: o.waitUntil, min: .03});
    var tg = K.tl.c[side];
    K.grip(side, w, .4);
    K.attach(it, side, K.tl.c[side] - .1);
    K.armOut(side, {v: .12});
    K.armRoute(side, {p: [pt[0], pt[1], pt[2] + DZ], pitch: PITCH, yaw: ty, roll: pl.roll}, {label: 'to tote ' + nm});
    K.armLine(side, gt, {v: .18, label: 'into tote ' + nm});
    var t0 = K.tl.c[side];
    K.grip(side, Math.min(.088, w + .022), .35);
    K.attach(it, 'base', t0 + .12, {p: slot, yaw: y0 + (ty - pl.yaw[0]) * D2R});
    K.armOut(side, {v: .26});
    return {grasp: tg, place: t0, plan: pl};
  }
  // A direct joint move near a shelf can swing the hand forward into the shelf front. viaBack splits the move into two
  // groups of joints: of all splits of the seven joints the one is taken whose finger tips stay furthest back (their
  // largest x on the way); guard(F) marks hand poses that are not wanted. It returns the pose between the two moves.
  function viaBack(side, q0, q1, guard) {
    var sh = K.tl.lift.end(), best = null;
    var cost = function (pts) {
      var mx = -1e9;
      for (var i = 1; i < pts.length; i++) for (var j = 0; j <= 10; j++) {
        var u = j / 10, F = K.fkPose(side, pts[i - 1].map(function (v, k) { return v + (pts[i][k] - v) * u; }), sh);
        var cp = Math.cos(F.pitch * D2R), sp = Math.sin(F.pitch * D2R), cy = Math.cos(F.yaw * D2R), sy = Math.sin(F.yaw * D2R);  // reach of the finger tips in x
        mx = Math.max(mx, F.p[0] + .02 * Math.abs(cp * cy) + .06 * Math.abs(sy) + .028 * Math.abs(sp * cy) + (guard && guard(F) ? 1 : 0));
      }
      return mx;
    };
    for (var m = 0; m < 127; m++) {
      var via = q0.map(function (v, k) { return m >> k & 1 ? q1[k] : v; }), c = cost(m ? [q0, via, q1] : [q0, q1]) + (m ? .005 : 0);
      if (!best || c < best.c - 1e-9) best = {c: c, via: m ? via : null};
    }
    return best.via;
  }
  // fold an arm after work in a shelf: not lower than the stowed hand and not towards the lift column on the way
  function stowLine(side) {
    var qS = K.STOW[side === 'L' ? 'left' : 'right'], zS = K.fkPose(side, qS, K.tl.lift.end()).p[2];
    var via = viaBack(side, K.tl.q[side].end(), qS, function (F) { return F.p[2] < zS - .01 || Math.abs(F.p[1]) < .1; });
    if (via) K.armQ(side, via, {});
    return K.stow(side);
  }
  // where each arm holds a product in a handover: A takes it from the tote, B sets it into the facing
  function gspec(it, which) {
    var m = it.meta;
    if (m.type === 'carton') return {gx: which === 'A' ? .03 : -.03, gz: m.gz, w: m.w};
    if (m.type === 'bottle') return which === 'A' ? {gx: 0, gz: .022, w: .028} : {gx: 0, gz: .11, w: m.w};
    return which === 'A' ? {gx: 0, gz: .016, w: m.w} : {gx: 0, gz: .072, w: m.w};
  }
  // both arms: one takes a product from the stock tote and hands it over, the other sets it into the facing, front face
  // forward. The product stands in the tote with its front towards the tote's inner wall.
  function restock(it, slotW, o) {
    o = o || {};
    var A = o.from || 'L', B = A === 'L' ? 'R' : 'L', m = it.meta, iy = TY[A] + 180, pT = restR(it), sA = gspec(it, 'A'), sB = gspec(it, 'B'), hp = o.hand || HANDP, sr = K.toRobot(slotW);
    var pc = o.place || {}, py = pc.yaw || 0, bp = K.basePose();  // o.place: the product lands crooked (yaw in degrees, offsets in the robot frame)
    if (o.place) { sr = [sr[0] + (pc.dx || 0), sr[1] + (pc.dy || 0), sr[2]]; slotW = K.toWorld(sr, bp); }
    var hA = function (p, roll) { return hold(it, p, iy, TY[A], roll, sA.gx, sA.gz); }, hB = function (p, iyy, hy, roll) { return hold(it, p, iyy, hy, roll, sB.gx, sB.gz); };
    var plA = K.plan(A, [{ps: [hA(pT, 1).p, off(hA(pT, 1), 0, 0, DZ).p], pitch: PITCH, yaws: [TY[A]]}, {ps: [hA(hp, 1).p], pitch: PITCH, yaws: [TY[A]]}], 'take ' + m.name);
    var plB = K.plan(B, [{ps: [hB(hp, iy, TY[B], 1).p], pitch: PITCH, yaws: [TY[B]]}, {ps: [hB([sr[0], sr[1], sr[2] + .006], py, py, 1).p], pitch: PITCH, yaws: [py]}], 'place ' + m.name);
    var gT = hA(pT, plA.roll), gH = hA(hp, plA.roll), bH = hB(hp, iy, TY[B], plB.roll), bS = hB(sr, py, py, plB.roll);
    K.armInto(A, gT, [0, 0, DZ], {q: plA.q[0][0], label: 'stock grasp ' + m.name, planOnly: true});
    var vA = viaBack(A, K.tl.q[A].end(), K.tl.last[A][0], function (F) { return F.p[2] < RIM + .02; });  // back to the tote without a swing into the shelf front
    if (vA) K.armQ(A, vA, {});
    K.armInto(A, gT, [0, 0, DZ], {q: plA.q[0][0], label: 'stock grasp ' + m.name, pre: opened(A, sA.w), waitUntil: o.waitUntil});
    var tg = K.tl.c[A];
    K.grip(A, sA.w, .4);
    K.attach(it, A, K.tl.c[A] - .1);
    K.armOut(A, {v: .2});
    K.armRoute(A, {p: gH.p, pitch: PITCH, yaw: TY[A], roll: plA.roll}, {label: 'to handover ' + m.name});
    var tA = K.tl.c[A];
    K.armInto(B, bH, bH.a.map(function (v) { return -v * .09; }), {q: plB.q[0][0], label: 'handover ' + m.name, waitUntil: tA - .2, pre: opened(B, sB.w), v: .14, min: .04});
    K.grip(B, sB.w, .4);
    var th = K.tl.c[B];
    K.attach(it, B, th - .05);
    K.sync([A], th);
    K.grip(A, Math.min(.088, sA.w + .022), .3);
    K.armLine(A, back(gH, .09), {label: 'leave handover', v: .2, soft: true});
    K.sync([B], K.tl.c[A] - .25);
    // the product is turned and lifted in front of the shelf; from there it goes straight in along its lane
    var IN = o.inx === undefined ? .15 : o.inx;
    K.armRoute(B, {p: [bS.p[0] - IN, bS.p[1], bS.p[2] + .03], pitch: PITCH, yaw: py, roll: plB.roll}, {label: 'to shelf ' + m.name});
    K.armLine(B, off(bS, 0, 0, .006), {v: .14, label: 'into facing ' + m.name});
    K.armLine(B, bS, {v: .05, dur: .4, soft: true});
    var tp = K.tl.c[B];
    K.grip(B, Math.min(.088, sB.w + .014), .35);
    K.attach(it, 'world', tp + .12, {p: slotW, yaw: bp.yaw + py * D2R});
    K.armLine(B, off(bS, -IN, 0, .03), {label: 'out of facing', v: .2, soft: true});
    return {grasp: tg, hand: th, place: tp, B: B, roll: plB.roll, at: slotW, watch: {p: bH.p, pitch: PITCH, yaw: TY[B], roll: plB.roll}};
  }
  // one arm: bring a product from the back of its lane to the front (or correct its position)
  function front(side, it, slotW, o) {
    o = o || {};
    var pitch = o.pitch || 45, ps = tcp(it, restR(it)), sr = K.toRobot(slotW), pe = tcp(it, sr), w = it.meta.w;
    var pl = K.plan(side, [{ps: [ps, [pe[0], pe[1], pe[2] + .006]], pitch: pitch, yaws: [0]}], 'front ' + it.meta.name);
    var g = K.hand(ps, pitch, 0, pl.roll), ge = K.hand(pe, pitch, 0, pl.roll);
    K.armInto(side, g, g.a.map(function (v) { return -v * .14; }), {q: pl.q[0][0], label: 'front grasp ' + it.meta.name, pre: opened(side, w)});
    var tg = K.tl.c[side];
    K.grip(side, w, .4);
    K.attach(it, side, K.tl.c[side] - .1);
    K.armLine(side, off(g, 0, 0, .006), {v: .05, dur: .35});
    K.armLine(side, off(ge, 0, 0, .006), {label: 'bring forward', v: .12});
    K.armLine(side, ge, {v: .05, dur: .35});
    var tp = K.tl.c[side];
    K.grip(side, Math.min(.088, w + .014), .35);
    K.attach(it, 'world', tp + .12, {p: slotW, yaw: it.rest.yaw});
    K.armLine(side, off(ge, -.16, 0, .05), {label: 'out of facing', v: .22});
    return {grasp: tg, place: tp};
  }

  // one arm: regrip a product that stands crooked in its lane and set it straight. o.at: where the product stands once the
  // jaws have closed (world), o.roll: the roll of the hand as at the placement, o.turn: the hand turns by this angle
  // (degrees) on the way to the facing, and the product with it
  function recover(side, it, slotW, o) {
    var w = gspec(it, 'B'), dzg = it.meta.gz - w.gz, s0 = K.toRobot(o.at), sr = K.toRobot(slotW), ps = tcp(it, s0), pe = tcp(it, sr), nm = it.meta.name, yw = K.basePose().yaw;
    ps = [ps[0], ps[1], ps[2] + dzg]; pe = [pe[0], pe[1], pe[2] + dzg];
    var turn = o.turn || 0, g = K.hand(ps, PITCH, 0, o.roll), ge = K.hand(pe, PITCH, turn, o.roll);
    K.armRoute(side, {p: [ps[0] - .15, ps[1], ps[2] + .03], pitch: PITCH, yaw: 0, roll: o.roll}, {label: 'to shelf, regrip ' + nm});  // in front of the shelf; from there straight in
    K.grip(side, .088, .3, K.tl.c[side] - .6);
    K.armLine(side, g, {v: .06, label: 'regrip ' + nm});
    var tg = K.tl.c[side];
    K.grip(side, w.w, .45);
    if (!turn) K.moveItem(it, tg + .04, tg + .4, {p: o.at, yaw: yw});  // the closing jaws set the product upright
    K.attach(it, side, tg + .42);
    K.armLine(side, off(g, 0, 0, .012), {v: .05, dur: .4});
    K.armLine(side, off(ge, 0, 0, .012), {v: .05, dur: turn ? 1.0 : .5});
    K.armLine(side, ge, {v: .05, dur: .4, soft: true});
    var tp = K.tl.c[side];
    K.grip(side, Math.min(.088, w.w + .014), .35);
    K.attach(it, 'world', tp + .12, {p: slotW, yaw: yw});
    K.armLine(side, off(ge, -.15, 0, .03), {label: 'out of facing', v: .2, soft: true});
    return {grasp: tg, place: tp};
  }

  // ================================================================= M: model check
  S.M = function (k) {
    K = k; T = K.T;
    lights({hemi: .9, key: 2.4, cx: 0, cy: 0, r: 4, exposure: 1.05, bg: '#eef0f2', fills: [[-4, 5, 5, .5], [5, 4, 3, .35]]});
    var fl = new T.Mesh(new T.PlaneGeometry(30, 30), K.mat('#e9ebed', .9)); fl.receiveShadow = true; K.world.add(fl);
    hidePageTotes();
    K.init({x: 0, y: 0, yaw: 0, qL: [0, 0, 0, 0, 0, 0, 0], qR: [0, 0, 0, 0, 0, 0, 0], gL: .6, gR: .6});
    K.lift(1.34); K.lift(.99);
    K.shot({name: 'model', dur: 2, t0: 0, speed: 1, cam: K.camMove([1.9, -1.7, 1.25, 0, 0, .6, 30])});
  };

  // ================================================================= X: cards of the combined video
  S.X = function (k) {
    K = k; T = K.T;
    var logo = {}, load = function (n, f) { var i = new Image(); i.onload = function () { logo[n] = i; }; i.src = 'model/logo/' + f; };
    load('emblem', 'botshare_emblem_orange.png'); load('word', 'botshare_word_orange.png');
    K.shot({name: 'opening card', dur: 3, card: K.cards.opening(), capSpeed: 1});
    K.shot({name: 'roadmap card', dur: 5, card: K.cards.roadmap(), capSpeed: 1});
    K.shot({name: 'end card', dur: 5, card: K.cards.end(logo), capSpeed: 1});
  };

  S._kit = {lights: lights, room: room, marks: marks, shelf: shelf, fill: fill, fillRow: fillRow, fillPeople: fillPeople, tote: tote, toteItem: toteItem, risers: risers, hidePageTotes: hidePageTotes,
    figure: figure, rollCage: rollCage, pallet: pallet, bench: bench, dock: dock, crateStack: crateStack, cartonBox: cartonBox, trolley: trolley, bag: bag, faceLabel: faceLabel, textTex: textTex,
    gTop: gTop, gRear: gRear, off: off, back: back, restR: restR, tcp: tcp, pickPlace: pickPlace, restock: restock, recover: recover, stowLine: stowLine, hold: hold, gspec: gspec, front: front, TY: TY, RIM: RIM, DZ: DZ, HANDP: HANDP, PITCH: PITCH, cyl: cyl, yawR: yawR, opened: opened, YAWS_ANY: YAWS_ANY, YAWS_SHELF: YAWS_SHELF,
    COVER: COVER, RISER: RISER, TOTE: TOTE, TOTE_FLOOR: TOTE_FLOOR, set: function (k) { K = k; T = k.T; }};
})();

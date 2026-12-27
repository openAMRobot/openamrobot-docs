/* SPDX-License-Identifier: MIT
 * OpenAMRobot 2.0 roadmap: grocery workflow video scenes (robot.html?render=1&grocery=A|B|C|M).
 *
 * Video scenes only. Without the grocery parameter this file does nothing and the robot page is unchanged.
 * The scenes reuse the renderer, the look, the articulated OpenArm model and the kinematics of the robot page
 * (window.__sim of robot.html, model/model.js, model/look.js, model/openarm.js) and add:
 *  - the exterior of the robot from the hardware rev 4.6 issue 6 STEP, configuration A1
 *    (model/oamr2_rev46_issue6_A1.glb, parameter model=step46, the default here; model=page keeps the page model);
 *  - three generic grocery sites (A compact fulfilment hub, B discount store with shelf-ready cases,
 *    C supermarket aisle) with invented plain product labels;
 *  - a deterministic timeline per scene (base path, lift, both arms through the page's inverse kinematics,
 *    grippers, carried objects), camera cuts, on-screen texts and a head camera inset.
 * Everything a frame shows is a function of its frame number, so frames can be rendered in parallel
 * (scripts/render_store.js --query "grocery=A").
 * Simulation visualization: robot steps are development targets, nothing here is measured behaviour.
 * The case carrier of scene B is a concept and not a part of hardware rev 4.6 issue 6.
 */
(function () {
  'use strict';
  var Q = new URLSearchParams(location.search), SCENE = (Q.get('grocery') || '').toUpperCase();
  if (!SCENE) return;
  var num = function (k, d, lo, hi) { var v = parseFloat(Q.get(k)); return isFinite(v) ? Math.max(lo, Math.min(hi, v)) : d; };
  var W = Math.round(num('w', 1920, 64, 4096)), H = Math.round(num('h', 1080, 64, 4096)), FPS = num('fps', 24, 1, 120);
  var MODEL = Q.get('model') || 'step46', CAPTION = Q.get('caption') !== '0', PORTRAIT = H > W;
  var OVERLAYS = Q.get('overlays') !== '0', CARDS = Q.get('cards') || 'all';  // cards: all | noroadmap (combined video)
  var G = (window.__grocery = {scene: SCENE, errors: [], log: []});
  var sim, T, robot, an, scene, renderer, camera, M;
  var PI = Math.PI, D2R = PI / 180;
  var ORANGE = '#FF9500', NAVY = 'rgb(21,46,69)', INK = '#0e1a26';
  var clamp = function (v, a, b) { return Math.max(a, Math.min(b, v)); };
  var lerp = function (a, b, u) { return a + (b - a) * u; };
  var smooth = function (u) { u = clamp(u, 0, 1); return u * u * (3 - 2 * u); };
  var smoother = function (u) { u = clamp(u, 0, 1); return u * u * u * (u * (u * 6 - 15) + 10); };
  var err = function (m) { G.errors.push(m); console.error('grocery: ' + m); };

  // ================================================================= STEP-based robot exterior
  var step = null;
  function parseGLB(buf) {
    var dv = new DataView(buf), jl = dv.getUint32(12, true);
    var doc = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 20, jl))), bin = 20 + jl + 8;
    var OM = window.OAMR_MODEL;
    var mats = doc.materials.map(function (m) {
      var c = m.pbrMetallicRoughness, f = c.baseColorFactor, cls = (m.extras || {}).cls || 'plastic';
      var hex = new T.Color().setRGB(f[0], f[1], f[2], T.LinearSRGBColorSpace).getHex(), mat;
      if (cls === 'plastic') {
        mat = new T.MeshStandardMaterial({color: hex, roughness: c.roughnessFactor, metalness: c.metallicFactor});
        mat.userData.cls = cls;
      } else mat = OM.classMaterial(T, cls, hex, cls === 'rubber' || cls === 'sensor_glass' ? {} : {roughness: c.roughnessFactor, metalness: c.metallicFactor});
      mat.name = m.name;
      return mat;
    });
    var view = function (i) { var a = doc.accessors[i], v = doc.bufferViews[a.bufferView]; return {a: a, off: bin + v.byteOffset + (a.byteOffset || 0)}; };
    var meshes = doc.meshes.map(function (me) {
      return me.primitives.map(function (p) {
        var g = new T.BufferGeometry(), P = view(p.attributes.POSITION), N = view(p.attributes.NORMAL), I = view(p.indices);
        g.setAttribute('position', new T.BufferAttribute(new Float32Array(buf.slice(P.off, P.off + P.a.count * 12)), 3));
        var n8 = new Int8Array(buf, N.off, N.a.count * 4), nf = new Float32Array(N.a.count * 3);
        for (var i = 0; i < N.a.count; i++) { nf[i * 3] = n8[i * 4] / 127; nf[i * 3 + 1] = n8[i * 4 + 1] / 127; nf[i * 3 + 2] = n8[i * 4 + 2] / 127; }
        g.setAttribute('normal', new T.BufferAttribute(nf, 3));
        g.setIndex(new T.BufferAttribute(new Uint32Array(buf.slice(I.off, I.off + I.a.count * 4)), 1));
        return {g: g, m: mats[p.material]};
      });
    });
    var out = {doc: doc, nodes: {}};
    doc.nodes.forEach(function (n) {
      var grp = new T.Group();
      grp.name = 'step_' + n.name;
      if (n.translation) grp.position.fromArray(n.translation);
      if (n.mesh !== undefined) meshes[n.mesh].forEach(function (p) {
        var me = new T.Mesh(p.g, p.m);
        me.castShadow = me.receiveShadow = true;
        grp.add(me);
      });
      grp.userData = n.extras || {};
      out.nodes[n.name] = grp;
    });
    return out;
  }
  function buildStep(glb) {
    var OM = window.OAMR_MODEL, N = glb.nodes, root = new T.Group();
    root.name = 'step_rev46_issue6_A1';
    step = {root: root, lift: N.lift_stage, wheels: {left: N.wheel_left, right: N.wheel_right}, chain: new T.Group(), links: [], info: glb.doc.asset.extras};
    root.add(N.base, N.wheel_left, N.wheel_right, N.lift_stage, step.chain);
    N.lift_stage.add(N.head);
    step.ch = N.chain_link.userData;
    for (var i = 0; i < step.ch.links; i++) {
      var l = N.chain_link.clone();  // shares the geometry and the materials
      step.chain.add(l);
      step.links.push(l);
    }
    // the page model stays loaded (frames, arms, totes, wrist cameras, kinematics); its exterior parts are hidden
    var keep = new Set(), top = function (o) { while (o && o.parent !== robot.g) o = o.parent; return o; };
    ['left', 'right'].forEach(function (s) {
      keep.add(top(robot.arm[s].gBase));
      robot.arm[s].gLinks.forEach(function (g) { keep.add(top(g)); });
      robot.arm[s].fingers.forEach(function (f) { keep.add(top(f.g)); });
      keep.add(top(robot.totes[s]));
    });
    Object.keys(robot.wrist).forEach(function (k) { keep.add(top(robot.wrist[k].g)); });
    Object.keys(robot.frames).forEach(function (k) { var t = top(robot.frames[k].obj); if (t && t !== robot.colAsm && t !== robot.baseCad) keep.add(t); });
    robot.g.children.forEach(function (c) { if (!keep.has(c)) c.visible = false; });
    robot.g.add(root);
    // head camera: the STEP has the yoke, the cradle and the rear frame but no camera body; the page's ZED Mini
    // envelope sits in the STEP cradle at the page position (lens line 55.6 mm ahead of and 223.4 mm above the arm axis)
    step.lift.add(robot.zed);
    robot.zed.position.x += robot.bpX;
    robot.zed.children.forEach(function (c) { c.visible = true; });
    // orange logo on the chest cover UPR-F01 (model/logo, placement.json logo; not redrawn)
    var L = OM.PLACE && OM.PLACE.logo, B = new T.Matrix4().makeBasis(new T.Vector3(0, 1, 0), new T.Vector3(0, 0, 1), new T.Vector3(1, 0, 0));
    step.logoReady = Promise.all(!L ? [] : ['word', 'emblem'].map(function (k) {
      return new Promise(function (res) {
        var e = L[k], tex = new T.TextureLoader().load((OM.BASE_URL || 'model/') + e.file, res, undefined, res);
        tex.colorSpace = T.SRGBColorSpace;
        tex.anisotropy = 8;
        var m = new T.Mesh(new T.PlaneGeometry(e.w, e.h), new T.MeshStandardMaterial({map: tex, transparent: true, alphaTest: .35, roughness: .55,
          metalness: 0, polygonOffset: true, polygonOffsetFactor: -4, emissive: 0xff9500, emissiveMap: tex, emissiveIntensity: .12}));
        m.quaternion.setFromRotationMatrix(B);
        m.position.set(e.x + robot.bpX + .0008, e.y, e.z);
        m.name = 'logo_' + k;
        step.lift.add(m);
      });
    }));
    OM.prepare(T, root);
    window.OAMR_LOOK.robotEnv(root, window.OAMR_LOOK.CAL.robot);
    setStepLift();
  }
  function setStepLift() {
    if (!step) return;
    var h = robot.sh - M.DIMS.STOPS.L1000, c = step.ch, R = c.radius;
    step.lift.position.z = h;
    var L1 = c.z_fixed_top - c.z_bend_centre_down - h / 2, zc = c.z_bend_centre_down + h / 2, yc = (c.y_fixed + c.y_moving) / 2;
    for (var i = 0; i < step.links.length; i++) {
      var s = c.first + i * c.pitch, l = step.links[i], f;
      if (s < L1) { l.position.set(c.x, c.y_fixed, c.z_fixed_top - s); l.rotation.x = 0; }
      else if (s < L1 + PI * R) { f = (s - L1) / R; l.position.set(c.x, yc - R * Math.cos(f), zc - R * Math.sin(f)); l.rotation.x = f; }
      else { l.position.set(c.x, c.y_moving, zc + (s - L1 - PI * R)); l.rotation.x = PI; }
    }
  }
  function setWheels(aL, aR) { if (step) { step.wheels.left.rotation.y = aL; step.wheels.right.rotation.y = aR; } }

  // ================================================================= kit: materials, merged geometry, products
  var K = (window.__groceryKit = {G: G, W: W, H: H, FPS: FPS, PORTRAIT: PORTRAIT, SCENE: SCENE, ORANGE: ORANGE, NAVY: NAVY, PI: PI, D2R: D2R,
    clamp: clamp, lerp: lerp, smooth: smooth, smoother: smoother, err: err});
  var mats = {}, items = [], actors = [], hooks = [], visKeys = [], shots = [], OV = [], marks = {}, colliders = [];
  K.items = items; K.shots = shots; K.marks = marks; K.colliders = colliders; K.hooks = hooks;
  function mat(hex, r, m, extra) {
    var k = hex + '|' + r + '|' + m + (extra ? JSON.stringify(extra) : '');
    return mats[k] || (mats[k] = new T.MeshStandardMaterial(Object.assign({color: hex, roughness: r === undefined ? .8 : r, metalness: m || 0}, extra || {})));
  }
  function ctex(w, h, draw) {
    var c = document.createElement('canvas');
    c.width = w; c.height = h;
    draw(c.getContext('2d'), w, h);
    var t = new T.CanvasTexture(c);
    t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8;
    return t;
  }
  K.mat = mat; K.ctex = ctex;
  function Batch() { this.map = new Map(); this.M = new T.Matrix4(); this.stack = []; }
  Batch.prototype.push = function (x, y, z, rz) {
    this.stack.push(this.M.clone());
    var m = new T.Matrix4().makeRotationZ(rz || 0);
    m.setPosition(x || 0, y || 0, z || 0);
    this.M.multiply(m);
    return this;
  };
  Batch.prototype.pop = function () { this.M.copy(this.stack.pop()); return this; };
  Batch.prototype.geo = function (material, g, local) {
    var m = this.M.clone();
    if (local) m.multiply(local);
    g.applyMatrix4(m);
    var l = this.map.get(material);
    if (!l) this.map.set(material, (l = []));
    l.push(g);
    return this;
  };
  Batch.prototype.box = function (material, cx, cy, cz, sx, sy, sz) { return this.geo(material, new T.BoxGeometry(sx, sy, sz), new T.Matrix4().makeTranslation(cx, cy, cz)); };
  Batch.prototype.cyl = function (material, cx, cy, cz, r, h, axis, seg, r2) {
    var g = new T.CylinderGeometry(r2 === undefined ? r : r2, r, h, seg || 18);
    if (axis === 'x') g.rotateZ(-PI / 2); else if (axis !== 'y') g.rotateX(PI / 2);
    return this.geo(material, g, new T.Matrix4().makeTranslation(cx, cy, cz));
  };
  // a box that is also an obstacle of the collision check (world axis-aligned box of its corners)
  Batch.prototype.cbox = function (name, material, cx, cy, cz, sx, sy, sz) {
    var b = new T.Box3(), v = new T.Vector3();
    for (var i = 0; i < 8; i++) b.expandByPoint(v.set(cx + (i & 1 ? .5 : -.5) * sx, cy + (i & 2 ? .5 : -.5) * sy, cz + (i & 4 ? .5 : -.5) * sz).applyMatrix4(this.M));
    colliders.push({name: name, box: b});
    return material ? this.box(material, cx, cy, cz, sx, sy, sz) : this;
  };
  Batch.prototype.build = function (parent, o) {
    o = o || {};
    this.map.forEach(function (list, material) {
      var me = new T.Mesh(list.length > 1 ? T.mergeGeometries(list, false) : list[0], material);
      me.castShadow = o.cast !== false; me.receiveShadow = o.receive !== false;
      parent.add(me);
    });
    this.map.clear();
    return parent;
  };
  K.Batch = Batch;

  // Products: packaged ambient goods with invented plain labels (no brands). Local frame: origin bottom centre,
  // x depth (the front face looks along -x, towards the aisle), y width (the side the jaws close on), z up.
  var PT = (K.PT = {
    carton: {d: .12, w: .06, h: .15, gx: .04, gz: .02},      // narrow side out
    can: {d: .073, w: .073, h: .11, gx: .0365, gz: .03},
    bottle: {d: .066, w: .066, h: .23, gx: .033, gz: .07}});  // PET bottle
  var VAR = (K.VAR = {
    oats: {type: 'carton', bg: '#eadfc6', band: '#b07a2e', ink: '#3b2a12', word: 'OATS'},
    rice: {type: 'carton', bg: '#f3f3ee', band: '#2f6f8f', ink: '#17384a', word: 'RICE'},
    pasta: {type: 'carton', bg: '#f4e3a1', band: '#b5432f', ink: '#5a1c12', word: 'PASTA'},
    tea: {type: 'carton', bg: '#dfe8d6', band: '#3f7a4a', ink: '#1d3a23', word: 'TEA'},
    cocoa: {type: 'carton', bg: '#e7d3c2', band: '#6b3f2a', ink: '#3a2012', word: 'COCOA'},
    muesli: {type: 'carton', bg: '#f1e6d8', band: '#7a5aa0', ink: '#33254a', word: 'MUESLI'},
    beans: {type: 'can', bg: '#cf5a40', band: '#f4efe6', ink: '#5a1c12', word: 'BEANS'},
    corn: {type: 'can', bg: '#efc53a', band: '#2f6f3f', ink: '#22401f', word: 'CORN'},
    soup: {type: 'can', bg: '#f0ede4', band: '#c8551f', ink: '#5a2410', word: 'SOUP'},
    peas: {type: 'can', bg: '#4a9565', band: '#f4efe6', ink: '#173a25', word: 'PEAS'},
    water: {type: 'bottle', bg: '#c9e2f0', band: '#2c6fa8', ink: '#ffffff', word: 'WATER'},
    apple: {type: 'bottle', bg: '#e3cf7a', band: '#4f8a3a', ink: '#ffffff', word: 'APPLE'}});
  var pgeo = {};
  function label(v, w, h, big, repeat) {
    return ctex(w, h, function (x) {
      x.fillStyle = v.bg; x.fillRect(0, 0, w, h);
      x.fillStyle = v.band; x.fillRect(0, h * .12, w, h * .2);
      x.fillRect(0, h * .86, w, h * .06);
      x.fillStyle = v.ink; x.textAlign = 'center'; x.textBaseline = 'middle';
      for (var i = 0; i < repeat; i++) {
        var cx = (i + .5) * w / repeat, fs = big;
        x.font = '700 ' + fs + 'px "Barlow Semi Condensed", sans-serif';
        while (x.measureText(v.word).width > w / repeat * .86 && fs > 6) { fs -= 2; x.font = '700 ' + fs + 'px "Barlow Semi Condensed", sans-serif'; }
        x.fillText(v.word, cx, h * .47);
        x.globalAlpha = .55;
        x.beginPath(); x.arc(cx, h * .68, Math.min(w / repeat, h) * .11, 0, 2 * PI); x.fill();
        x.globalAlpha = 1;
      }
    });
  }
  function productGeo(name) {
    if (pgeo[name]) return pgeo[name];
    var v = VAR[name], p = PT[v.type], g, m;
    if (v.type === 'carton') {
      g = new T.BoxGeometry(p.d, p.h, p.w);
      g.rotateX(PI / 2); g.translate(0, 0, p.h / 2);
      var front = new T.MeshStandardMaterial({map: label(v, 128, 320, 40, 1), roughness: .7}), side = new T.MeshStandardMaterial({map: label(v, 256, 320, 56, 1), roughness: .7}),
        plain = mat(v.bg, .7);
      m = [front, front, plain, plain, side, side];
    } else if (v.type === 'can') {
      g = new T.CylinderGeometry(p.w / 2, p.w / 2, p.h, 28);
      g.rotateX(PI / 2); g.translate(0, 0, p.h / 2);
      var lid = mat('#c9ccd0', .35, .85);
      m = [new T.MeshStandardMaterial({map: label(v, 512, 160, 64, 3), roughness: .45, metalness: .1}), lid, lid];
    } else {
      var r = p.w / 2, pts = [[0, 0], [r * .8, 0], [r, .012], [r, .135], [r * .93, .15], [r, .162], [r * .85, .185], [.0135, .205], [.0135, .214]].map(function (q) { return new T.Vector2(q[0], q[1]); });
      var body = new T.LatheGeometry(pts, 24), lab = new T.CylinderGeometry(r + .0006, r + .0006, .07, 24, 1, true), cap = new T.CylinderGeometry(.0155, .0155, .018, 18);
      lab.translate(0, .09, 0); cap.translate(0, .221, 0);
      g = T.mergeGeometries([body, lab, cap], true);
      g.rotateX(PI / 2);
      m = [new T.MeshStandardMaterial({color: v.bg, roughness: .12, metalness: 0}), new T.MeshStandardMaterial({map: label(v, 512, 160, 60, 3), roughness: .5, side: T.DoubleSide}), mat(v.band, .5)];
    }
    return (pgeo[name] = {g: g, m: m, p: p, v: v});
  }
  var stock = {};  // static products, one instanced mesh per variant
  K.stockAt = function (name, x, y, z, yaw) { (stock[name] || (stock[name] = [])).push(new T.Matrix4().makeRotationZ(yaw || 0).setPosition(x, y, z)); };
  K.buildStock = function (parent) {
    Object.keys(stock).forEach(function (name) {
      var d = productGeo(name), me = new T.InstancedMesh(d.g, d.m, stock[name].length);
      stock[name].forEach(function (mx, i) { me.setMatrixAt(i, mx); });
      me.castShadow = me.receiveShadow = true;
      me.frustumCulled = false;
      parent.add(me);
    });
    stock = {};
  };
  K.product = function (name) {
    var d = productGeo(name), me = new T.Mesh(d.g, d.m);
    me.castShadow = me.receiveShadow = true;
    return new Item(me, {kind: v2kind(d.v.type), type: d.v.type, name: name, d: d.p.d, w: d.p.w, h: d.p.h, gx: d.p.gx, gz: d.p.gz});
  };
  function v2kind(t) { return t === 'bottle' ? 'PET bottle' : t; }

  // ================================================================= carried objects and actors
  // An item is a rigid object whose parent frame changes at events: world, base (robot root), lift (moving lift
  // stage), L or R (gripper flange) or another object. At an event the item keeps its world pose (no jump) unless a
  // designed rest pose is given; that pose is then checked against the carried pose.
  function Item(obj, meta) {
    this.obj = obj; this.meta = meta || {}; this.st = []; this.size = meta && meta.d ? [meta.d, meta.w, meta.h] : null;
    obj.matrixAutoUpdate = false;
    K.dyn.add(obj);
    items.push(this);
  }
  Item.prototype.at = function (x, y, z, yaw) {  // start pose in the world
    this.st = [{t: -1e9, parent: 'world', local: new T.Matrix4().makeRotationZ(yaw || 0).setPosition(x, y, z)}];
    this.rest = {frame: 'world', p: [x, y, z], yaw: yaw || 0};
    return this;
  };
  Item.prototype.on = function (parent, x, y, z, yaw) {  // start pose in a frame (base: on the robot)
    this.st = [{t: -1e9, parent: parent, local: new T.Matrix4().makeRotationZ(yaw || 0).setPosition(x, y, z)}];
    this.rest = {frame: parent, p: [x, y, z], yaw: yaw || 0};
    return this;
  };
  K.Item = Item;
  var I4 = null, tmpM = null;
  function parentWorld(kind, out) {
    if (kind === 'world') return out.identity();
    if (kind === 'base') return out.copy(robot.g.matrixWorld);
    if (kind === 'lift') return out.copy(robot.g.matrixWorld).multiply(tmpM.makeTranslation(0, 0, robot.sh - M.DIMS.STOPS.L1000));
    if (kind === 'L' || kind === 'R') return out.copy(robot.g.matrixWorld).multiply(robot.arm[kind === 'L' ? 'left' : 'right'].ee);
    kind.updateWorldMatrix(true, false);
    return out.copy(kind.matrixWorld);
  }
  var pw = null;
  function itemState(it, t) { var s = it.st, i = s.length - 1; while (i > 0 && s[i].t > t) i--; return s[i]; }
  function updateItem(it, t) {
    var s = itemState(it, t), m = it.obj.matrix;
    parentWorld(s.parent, pw);
    if (s.anim && t < s.anim.t1) {  // a keyed move in the parent frame (a drop, a slide)
      var a = s.anim, u = clamp((t - a.t0) / (a.t1 - a.t0), 0, 1), e = a.ease ? a.ease(u) : smooth(u);
      var p = a.p0.clone().lerp(a.p1, e), q = a.q0.clone().slerp(a.q1, e);
      if (a.arc) p.z += a.arc * 4 * e * (1 - e);
      m.compose(p, q, a.s).premultiply(pw);
    } else m.multiplyMatrices(pw, s.local);
    it.obj.matrixWorld.copy(m);
    it.obj.matrixWorldNeedsUpdate = true;
  }
  var events = [];
  // attach(item, parent, t, rest): rest {p:[x,y,z], yaw} in the new parent frame is the designed pose
  K.attach = function (it, parent, t, rest, o) { events.push({t: t, it: it, parent: parent, rest: rest, o: o || {}, n: events.length}); if (rest) it.rest = {frame: parent, p: rest.p, yaw: rest.yaw || 0}; };
  // moveItem(item, t0, t1, rest, {arc}): a keyed move inside the current parent frame to a new rest pose
  K.moveItem = function (it, t0, t1, rest, o) { events.push({t: t0, it: it, move: {t1: t1, rest: rest, o: o || {}}, n: events.length}); it.rest = {frame: it.rest.frame, p: rest.p, yaw: rest.yaw || 0}; };
  function bake() {
    events.sort(function (a, b) { return a.t - b.t || a.n - b.n; });
    var inv = new T.Matrix4(), mw = new T.Matrix4();
    events.forEach(function (e) {
      applyState(e.t);
      var it = e.it, cur = itemState(it, e.t);
      if (e.move) {
        var a = {t0: e.t, t1: e.move.t1, p0: new T.Vector3(), q0: new T.Quaternion(), s: new T.Vector3(), arc: e.move.o.arc || 0, ease: e.move.o.ease};
        cur.local.decompose(a.p0, a.q0, a.s);
        a.p1 = new T.Vector3().fromArray(e.move.rest.p);
        a.q1 = e.move.rest.quat || new T.Quaternion().setFromAxisAngle(new T.Vector3(0, 0, 1), e.move.rest.yaw || 0);
        it.st.push({t: e.t, parent: cur.parent, local: new T.Matrix4().compose(a.p1, a.q1, a.s), anim: a});
        return;
      }
      mw.copy(it.obj.matrix);
      parentWorld(e.parent, inv).invert();
      var local = inv.clone().multiply(mw);
      if (e.rest) {
        var want = new T.Matrix4().makeRotationZ(e.rest.yaw || 0).setPosition(e.rest.p[0], e.rest.p[1], e.rest.p[2]);
        var d = new T.Vector3().setFromMatrixPosition(local).distanceTo(new T.Vector3().setFromMatrixPosition(want));
        var zz = new T.Vector3().setFromMatrixColumn(local, 2).angleTo(new T.Vector3(0, 0, 1));
        if ((d > .006 || zz > .03) && !e.o.quiet) err('item ' + (it.meta.name || it.meta.kind) + ' at t=' + e.t.toFixed(2) + ': carried pose is ' + (d * 1000).toFixed(1) + ' mm, ' + (zz / D2R).toFixed(1) + ' deg from its rest pose');
        if (e.o.settle) { // short settle from the carried pose to the rest pose
          var a2 = {t0: e.t, t1: e.t + e.o.settle, p0: new T.Vector3(), q0: new T.Quaternion(), s: new T.Vector3(), p1: new T.Vector3(), q1: new T.Quaternion(), arc: 0};
          local.decompose(a2.p0, a2.q0, a2.s); want.decompose(a2.p1, a2.q1, new T.Vector3());
          it.st.push({t: e.t, parent: e.parent, local: want, anim: a2});
          return;
        }
        local = want;
      }
      it.st.push({t: e.t, parent: e.parent, local: local});
    });
  }
  // keyed visibility
  var visByObj = new Map();
  K.vis = function (obj, t, on) { var l = visByObj.get(obj); if (!l) visByObj.set(obj, (l = [])); l.push({t: t, on: on}); l.sort(function (a, b) { return a.t - b.t; }); };
  // actors: objects with a keyed pose [x, y, yaw] and optional keyed scalars
  function Actor(obj, x, y, yaw) { this.obj = obj; this.pose = new Track([x, y, yaw || 0]); this.k = {}; this.t = 0; actors.push(this); K.dyn.add(obj); }
  Actor.prototype.go = function (t0, x, y, yaw, v) {  // straight walk to (x, y); yaw given or along the path
    var a = this.pose.end(), d = Math.hypot(x - a[0], y - a[1]), dur = Math.max(.01, d / (v || 1.1));
    var face = yaw === undefined || yaw === null ? Math.atan2(y - a[1], x - a[0]) : yaw;
    if (d > .05 && Math.abs(angDiff(face, a[2])) > .05 && (yaw === undefined || yaw === null)) { this.pose.to(t0, .5, [a[0], a[1], a[2] + angDiff(face, a[2])], smooth); t0 += .5; a = this.pose.end(); }
    this.pose.to(t0, dur, [x, y, a[2] + angDiff(face, a[2])], function (u) { return u; });
    return (this.t = t0 + dur);
  };
  Actor.prototype.turn = function (t0, yaw, dur) { var a = this.pose.end(); this.pose.to(t0, dur || .6, [a[0], a[1], a[2] + angDiff(yaw, a[2])], smooth); return (this.t = t0 + (dur || .6)); };
  Actor.prototype.key = function (name, t0, dur, v, v0) { (this.k[name] || (this.k[name] = new Track(v0 === undefined ? 0 : v0))).to(t0, dur, v, smooth); };
  K.Actor = Actor;
  function angDiff(a, b) { var d = (a - b) % (2 * PI); return d > PI ? d - 2 * PI : d < -PI ? d + 2 * PI : d; }
  K.angDiff = angDiff;

  // ================================================================= timeline
  function Track(v0) { this.s = []; this.v0 = v0; }
  Track.prototype.end = function () { return this.s.length ? this.s[this.s.length - 1].b : this.v0; };
  Track.prototype.endT = function () { return this.s.length ? this.s[this.s.length - 1].t1 : -1e9; };
  Track.prototype.to = function (t0, dur, b, ease) {
    if (t0 < this.endT() - 1e-6) err('track segment starts at ' + t0.toFixed(2) + ' before the previous one ends at ' + this.endT().toFixed(2));
    this.s.push({t0: t0, t1: t0 + dur, a: this.end(), b: b, e: ease || smoother});
    return t0 + dur;
  };
  Track.prototype.seg = function (t) { var s = this.s, lo = 0, hi = s.length - 1; if (hi < 0 || t < s[0].t0) return null; while (lo < hi) { var mid = (lo + hi + 1) >> 1; if (s[mid].t0 <= t) lo = mid; else hi = mid - 1; } return s[lo]; };
  Track.prototype.at = function (t) {
    var g = this.seg(t);
    if (!g) return this.s.length ? this.s[0].a : this.v0;
    if (t >= g.t1) return g.b;
    var u = g.e((t - g.t0) / (g.t1 - g.t0));
    if (g.path) { var f = u * (g.path.length - 1), i = Math.min(g.path.length - 2, Math.floor(f)), w = f - i, A = g.path[i], B = g.path[i + 1]; return A.map(function (v, k) { return v + (B[k] - v) * w; }); }
    return typeof g.a === 'number' ? g.a + (g.b - g.a) * u : g.a.map(function (v, k) { return v + (g.b[k] - v) * u; });
  };
  K.Track = Track;
  var WHEEL_R = .098, HALF_TRACK = .2006, LIFT_V = .018, STOW = {left: [.25, -.12, 0, 1.9, 0, -.78, 0], right: [-.25, .12, 0, 1.9, 0, .78, 0]};
  K.STOW = STOW;
  var tl = (K.tl = {c: {B: 0, Z: 0, L: 0, R: 0}, base: [], pose0: {x: 0, y: 0, yaw: 0}, lift: null, q: {}, g: {}, hp: null, bank: {left: [], right: []}, last: {L: null, R: null}, good: {}});
  var SIDE = {L: 'left', R: 'right'};
  K.init = function (o) {  // start state of the robot
    tl.pose0 = {x: o.x, y: o.y, yaw: o.yaw || 0};
    tl.lift = new Track(o.sh || M.DIMS.STOPS.L1000);
    tl.q = {L: new Track(o.qL || STOW.left), R: new Track(o.qR || STOW.right)};
    tl.g = {L: new Track(o.gL === undefined ? .5 : o.gL), R: new Track(o.gR === undefined ? .5 : o.gR)};
    tl.hp = new Track(o.hp === undefined ? 30 : o.hp);
  };
  K.now = function () { return Math.max(tl.c.B, tl.c.Z, tl.c.L, tl.c.R); };
  K.sync = function (chs, t) { var m = t === undefined ? 0 : t; (chs || ['B', 'Z', 'L', 'R']).forEach(function (c) { m = Math.max(m, tl.c[c]); }); (chs || ['B', 'Z', 'L', 'R']).forEach(function (c) { tl.c[c] = m; }); return m; };
  K.wait = function (ch, dt) { (Array.isArray(ch) ? ch : [ch]).forEach(function (c) { tl.c[c] += dt; }); };
  K.mark = function (name, t) { marks[name] = t === undefined ? K.now() : t; return marks[name]; };
  // ---- base: straight drives, turns on the spot and smooth paths of lines and arcs, each with acceleration and braking
  function basePoseEnd() { var b = tl.base; return b.length ? b[b.length - 1].to : tl.pose0; }
  K.basePose = basePoseEnd;
  function pushBase(seg, dur) {
    var t0 = tl.c.B, prev = tl.base.length ? tl.base[tl.base.length - 1] : null;
    seg.t0 = t0; seg.t1 = t0 + dur; seg.w0 = prev ? prev.w1 : [0, 0];
    seg.w1 = [seg.w0[0] + seg.dw[0], seg.w0[1] + seg.dw[1]];
    tl.base.push(seg);
    return (tl.c.B = seg.t1);
  }
  K.drive = function (dist, v) {  // along the heading; negative reverses
    var a = basePoseEnd(), to = {x: a.x + Math.cos(a.yaw) * dist, y: a.y + Math.sin(a.yaw) * dist, yaw: a.yaw};
    return pushBase({kind: 'line', from: a, to: to, dist: dist, dw: [dist / WHEEL_R, dist / WHEEL_R]}, Math.max(.6, 1.875 * Math.abs(dist) / (v || .55)));
  };
  K.turn = function (dyaw, w) {  // on the spot
    var a = basePoseEnd(), to = {x: a.x, y: a.y, yaw: a.yaw + dyaw};
    return pushBase({kind: 'turn', from: a, to: to, dyaw: dyaw, dw: [-dyaw * HALF_TRACK / WHEEL_R, dyaw * HALF_TRACK / WHEEL_R]}, Math.max(.6, 1.875 * Math.abs(dyaw) / (w || .8)));
  };
  K.turnTo = function (yaw, w) { return K.turn(angDiff(yaw, basePoseEnd().yaw), w); };
  K.path = function (prims, v) {  // prims: [['l', length] | ['a', radius, angle]]: one smooth run
    var a = basePoseEnd(), p = {x: a.x, y: a.y, yaw: a.yaw}, S = 0, list = [], dl = 0, dr = 0;
    prims.forEach(function (q) {
      var len = q[0] === 'l' ? q[1] : Math.abs(q[1] * q[2]);
      list.push({kind: q[0], len: len, s0: S, from: {x: p.x, y: p.y, yaw: p.yaw}, R: q[1], ang: q[2]});
      if (q[0] === 'l') { p.x += Math.cos(p.yaw) * len; p.y += Math.sin(p.yaw) * len; dl += len; dr += len; }
      else { var sg = Math.sign(q[2]), cx = p.x - Math.sin(p.yaw) * q[1] * sg, cy = p.y + Math.cos(p.yaw) * q[1] * sg; p.yaw += q[2]; p.x = cx + Math.sin(p.yaw) * q[1] * sg; p.y = cy - Math.cos(p.yaw) * q[1] * sg; dl += len - q[2] * HALF_TRACK; dr += len + q[2] * HALF_TRACK; }
      S += len;
    });
    return pushBase({kind: 'path', from: a, to: p, list: list, S: S, dw: [dl / WHEEL_R, dr / WHEEL_R]}, Math.max(.8, 1.875 * S / (v || .55)));
  };
  function baseAt(t) {
    var b = tl.base, i = b.length - 1;
    if (i < 0 || t <= b[0].t0) return {x: tl.pose0.x, y: tl.pose0.y, yaw: tl.pose0.yaw, w: [0, 0]};
    while (i > 0 && b[i].t0 > t) i--;
    var g = b[i];
    if (t >= g.t1) return {x: g.to.x, y: g.to.y, yaw: g.to.yaw, w: g.w1};
    var u = smoother((t - g.t0) / (g.t1 - g.t0)), w = [g.w0[0] + g.dw[0] * u, g.w0[1] + g.dw[1] * u];
    if (g.kind === 'line') return {x: g.from.x + (g.to.x - g.from.x) * u, y: g.from.y + (g.to.y - g.from.y) * u, yaw: g.from.yaw, w: w};
    if (g.kind === 'jump') return {x: g.from.x, y: g.from.y, yaw: g.from.yaw, w: w};
    if (g.kind === 'turn') return {x: g.from.x, y: g.from.y, yaw: g.from.yaw + g.dyaw * u, w: w};
    var s = u * g.S, k = g.list.length - 1;
    while (k > 0 && g.list[k].s0 > s) k--;
    var q = g.list[k], d = s - q.s0, f = q.from;
    if (q.kind === 'l') return {x: f.x + Math.cos(f.yaw) * d, y: f.y + Math.sin(f.yaw) * d, yaw: f.yaw, w: w};
    var sg = Math.sign(q.ang), cx = f.x - Math.sin(f.yaw) * q.R * sg, cy = f.y + Math.cos(f.yaw) * q.R * sg, yaw = f.yaw + sg * d / q.R;
    return {x: cx + Math.sin(yaw) * q.R * sg, y: cy - Math.cos(yaw) * q.R * sg, yaw: yaw, w: w};
  }
  K.baseAt = baseAt;
  // ---- lift (page value: 18 mm/s)
  K.lift = function (sh) { var d = Math.abs(sh - tl.lift.end()); if (d < 1e-6) return tl.c.Z; return (tl.c.Z = tl.lift.to(tl.c.Z, Math.max(.5, 1.5 * d / LIFT_V), sh, smooth)); };
  K.head = function (t0, deg, dur) { tl.hp.to(t0, dur || 1.2, deg, smooth); };
  // ---- world and robot frame
  K.toRobot = function (p, pose) { pose = pose || basePoseEnd(); var c = Math.cos(pose.yaw), s = Math.sin(pose.yaw), dx = p[0] - pose.x, dy = p[1] - pose.y; return [c * dx + s * dy, -s * dx + c * dy, p[2]]; };
  K.toWorld = function (p, pose) { pose = pose || basePoseEnd(); var c = Math.cos(pose.yaw), s = Math.sin(pose.yaw); return [pose.x + c * p[0] - s * p[1], pose.y + s * p[0] + c * p[1], p[2]]; };
  // ---- arms: inverse kinematics of the robot page (analysis.solve), seeded for continuity
  function fkGoal(side, q, sh) { var f = robot.fk(SIDE[side], q, sh, robot.bpX, false); return {p: f.tcp.toArray(), a: f.approach.toArray(), c: f.yAxis.toArray()}; }
  K.fkGoal = fkGoal;
  // The arm poses of a scene come from the page's own inverse kinematics. Every result is logged in call order
  // (model/grocery_ik_<scene>.bin), so a scene loads fast and is identical in every render worker.
  var ikLog = (K.ikLog = {rec: null, n: 0, out: [], stale: -1, fresh: 0});
  function h24(s, goal, sh, seeds) {
    var h = s === 'left' ? 2166136261 : 3166136261, add = function (v) { h ^= Math.round(v * 1e4) & 0xffff; h = Math.imul(h, 16777619); };
    goal.p.forEach(add); goal.a.forEach(add); if (goal.c) goal.c.forEach(add);
    add(goal.strict ? 1 : 0); add(sh);
    if (seeds) seeds.forEach(function (q) { q.forEach(add); });
    return (h >>> 0) & 0xffffff;
  }
  function solveIK(s, goal, sh, bpX, seeds) {
    var key = h24(s, goal, sh, seeds), i = ikLog.n++, R = ikLog.rec, o = i * 10, r;
    if (R && ikLog.stale < 0 && o + 9 < R.length && R[o] === key) r = {ok: R[o + 1] > .5, pe: R[o + 2], ae: 0, ce: 0, q: Array.prototype.slice.call(R, o + 3, o + 10)};
    else {
      if (R && ikLog.stale < 0) ikLog.stale = i;
      r = an.solve(s, goal, sh, bpX, seeds);
      r = {ok: r.ok, pe: Math.fround(r.pe), ae: r.ae, ce: r.ce, q: r.q.map(Math.fround)};
      ikLog.fresh++;
    }
    ikLog.out.push(key, r.ok ? 1 : 0, r.pe, r.q[0], r.q[1], r.q[2], r.q[3], r.q[4], r.q[5], r.q[6]);
    return r;
  }
  function ik(side, goal, sh, seed, labelText, fast) {
    if (goal.c && goal.strict === undefined) goal = {p: goal.p, a: goal.a, c: goal.c, strict: true};  // the sign of the jaw axis counts: a carried object must not flip
    var s = SIDE[side], r = solveIK(s, goal, sh, robot.bpX, seed ? [seed] : undefined), i, r2;
    if (r.ok) return r;
    r2 = solveIK(s, goal, sh, robot.bpX);
    if (r2.ok) return r2;
    if (fast === true || fast === 'quiet') { if (fast !== 'quiet') err('IK ' + side + ' ' + (labelText || '') + ' p=' + goal.p.map(function (v) { return v.toFixed(3); }) + ' sh=' + sh.toFixed(3) + ' pe=' + (r.pe * 1000).toFixed(1) + 'mm'); return r; }
    var bank = tl.bank[s];
    for (i = bank.length - 1; i >= Math.max(0, bank.length - 14); i--) { r2 = solveIK(s, goal, sh, robot.bpX, [bank[i]]); if (r2.ok) return r2; }
    var q = null;  // continuation: walk the lift down from where the goal is easier
    for (var h = Math.min(1.34, sh + .16); h >= sh - 1e-6; h -= .01) { r2 = solveIK(s, goal, Math.max(h, sh), robot.bpX, q ? [q] : undefined); q = r2.ok ? r2.q : null; }
    if (r2.ok) return r2;
    for (var back = .12; back >= -1e-6; back -= .01) {  // continuation: walk in along the approach
      var g2 = {p: goal.p.map(function (v, k) { return v - goal.a[k] * back; }), a: goal.a, c: goal.c, strict: goal.strict};
      r2 = solveIK(s, g2, sh, robot.bpX, q ? [q] : (seed ? [seed] : undefined)); q = r2.ok ? r2.q : null;
    }
    if (r2.ok) return r2;
    if (fast === 'try') return r;
    err('IK ' + side + ' ' + (labelText || '') + ' p=' + goal.p.map(function (v) { return v.toFixed(3); }) + ' a=' + goal.a.map(function (v) { return v.toFixed(2); }) + ' sh=' + sh.toFixed(3) + ' pe=' + (r.pe * 1000).toFixed(1) + 'mm');
    return r;
  }
  K.ik = ik;
  function goalQuat(g) { var z = new T.Vector3(-g.a[0], -g.a[1], -g.a[2]).normalize(), y = new T.Vector3().fromArray(g.c), x = new T.Vector3().crossVectors(y, z).normalize(); y.crossVectors(z, x); return new T.Quaternion().setFromRotationMatrix(new T.Matrix4().makeBasis(x, y, z)); }
  function quatGoal(p, q) { var m = new T.Matrix4().makeRotationFromQuaternion(q), e = m.elements; return {p: p, a: [-e[8], -e[9], -e[10]], c: [e[4], e[5], e[6]]}; }
  function pushArm(side, path, dur, ease) {
    var tr = tl.q[side], n = path.length - 1, mx = 0;
    for (var i = 0; i < n; i++) for (var k = 0; k < 7; k++) mx = Math.max(mx, Math.abs(path[i + 1][k] - path[i][k]));
    dur = Math.max(dur, 1.875 * mx * n / 1.7);  // joint speed limit of the visualization: 1.7 rad/s
    if (n === 1 && mx > 1e-9) for (var k2 = 0; k2 < 7; k2++) if (Math.abs(path[1][k2] - path[0][k2]) > 3.3) err('arm ' + side + ' joint ' + (k2 + 1) + ' moves ' + (path[1][k2] - path[0][k2]).toFixed(2) + ' rad in one move');
    var t0 = tl.c[side];
    tr.s.push({t0: t0, t1: t0 + dur, a: path[0], b: path[n], path: path, e: ease || smoother});
    path.forEach(function (q) { tl.bank[SIDE[side]].push(q); });
    return (tl.c[side] = t0 + dur);
  }
  K.armQ = function (side, q, o) {  // joint move
    o = o || {};
    var q0 = tl.q[side].end(), mx = 0;
    for (var k = 0; k < 7; k++) mx = Math.max(mx, Math.abs(q[k] - q0[k]));
    return pushArm(side, [q0, q], o.dur || Math.max(.5, 1.875 * mx / (o.w || 1.1)), o.ease);
  };
  K.armGoal = function (side, goal, o) {  // joint move to a Cartesian goal (robot frame)
    o = o || {};
    var r = ik(side, goal, o.sh || tl.lift.end(), o.seed || tl.q[side].end(), o.label);
    return K.armQ(side, r.q, o);
  };
  K.armLine = function (side, goal, o) {  // straight line of the tool centre point, orientation blended
    o = o || {};
    var sh = o.sh || tl.lift.end(), q0 = tl.q[side].end(), g0 = fkGoal(side, q0, sh);
    var p0 = new T.Vector3().fromArray(g0.p), p1 = new T.Vector3().fromArray(goal.p), d = p0.distanceTo(p1), r0 = goalQuat(g0), r1 = goalQuat(goal), ang = r0.angleTo(r1);
    var n = o.n || Math.max(2, Math.ceil(d / .02), Math.ceil(ang / .12)), path = [q0], q = q0, bad = 0;
    for (var i = 1; i <= n; i++) {
      var u = i / n, g = quatGoal(p0.clone().lerp(p1, u).toArray(), r0.clone().slerp(r1, u));
      if (o.via) { var b = 4 * u * (1 - u); g.p = g.p.map(function (v, k) { return v + o.via[k] * b; }); }
      var qn = ikNear(side, g, sh, q, .5), r = qn ? {ok: true, q: qn} : o.soft ? {ok: false} : ik(side, g, sh, q, (o.label || 'line') + ' ' + i + '/' + n, i === n ? false : (bad ? 'quiet' : true));
      if (!r.ok) { bad++; continue; }
      var jump = 0;
      for (var k = 0; k < 7; k++) jump = Math.max(jump, Math.abs(r.q[k] - q[k]));
      if (jump > .9 && o.soft && i < n) { bad++; continue; }
      if (jump > .9) err('arm ' + side + ' ' + (o.label || 'line') + ' ' + i + '/' + n + ': joint jump ' + jump.toFixed(2) + ' rad');
      path.push(r.q); q = r.q;
    }
    if (path.length < 2) path.push(q0);
    tl.last[side] = path;
    return pushArm(side, path, o.dur || Math.max(.45, 1.875 * d / (o.v || .32), 1.875 * ang / 1.4), o.ease);
  };
  function linearEase(u) { return smoother(u); }
  var TIP_OPEN = .144;
  K.grip = function (side, width, dur, at) {  // jaw opening in metres (at: start time, without moving the arm's cursor)
    var g = clamp(width / TIP_OPEN, 0, 1), tr = tl.g[side];  // finger tips of the arm model: 144 mm apart at the open limit, linear in the joint angle
    if (width > .0881) err('gripper ' + side + ' asked for ' + (width * 1000).toFixed(0) + ' mm, over 88 mm');
    if (at !== undefined) return tr.to(Math.max(at, tr.endT()), dur || .4, g, smooth);
    return (tl.c[side] = tr.to(Math.max(tl.c[side], tr.endT()), dur || .4, g, smooth));
  };
  K.jump = function (x, y, yaw) {  // a cut in sim time: the robot continues from another pose (never shown as motion)
    var a = basePoseEnd();
    return pushBase({kind: 'jump', from: a, to: {x: x, y: y, yaw: yaw}, dw: [0, 0]}, .001);
  };
  // hand orientation: pitch below the horizontal, yaw about the vertical, roll sign of the jaw axis. A carried object
  // stays level when only the yaw changes between grasp and release.
  K.hand = function (p, pitch, yaw, roll) { var a = pitch * D2R, y = yaw * D2R; return {p: p, a: [Math.cos(a) * Math.cos(y), Math.cos(a) * Math.sin(y), -Math.sin(a)], c: [-roll * Math.sin(y), roll * Math.cos(y), 0]}; };
  // plan(side, keys): one roll sign and one yaw per key pose so that every pose is reachable; keys: [{ps: [p, ...], pitch, yaws: [...]}]
  function jdist(a, b) { var m = 0; for (var k = 0; k < 7; k++) m = Math.max(m, Math.abs(a[k] - b[k])); return m; }
  // local IK: the solution next to the seed, or null (never a jump to another arm configuration)
  function ikNear(side, goal, sh, seed, lim) {
    if (goal.c && goal.strict === undefined) goal = {p: goal.p, a: goal.a, c: goal.c, strict: true};
    var r = solveIK(SIDE[side], goal, sh, robot.bpX, [seed]);
    return r.ok && jdist(r.q, seed) < (lim || .6) ? r.q : null;
  }
  K.ikNear = ikNear;
  K.plan = function (side, keys, labelText, sh) {
    sh = sh || tl.lift.end();
    var rolls = side === 'L' ? [1, -1] : [-1, 1], best = null;
    for (var ri = 0; ri < 2; ri++) {
      var res = {roll: rolls[ri], yaw: [], q: [], pitch: [], cost: 0}, all = true, prev = tl.q[side].end();
      for (var ki = 0; ki < keys.length && all; ki++) {
        var key = keys[ki], found = null;
        for (var yi = 0; yi < key.yaws.length; yi++) {
          var qs = [], good = true, seed = prev;
          for (var pi = 0; pi < key.ps.length && good; pi++) {
            var g = K.hand(key.ps[pi], key.pitch, key.yaws[yi], rolls[ri]), q = pi ? ikNear(side, g, sh, seed, 1.2) : null;
            if (!q) { var r = ik(side, g, sh, seed, '', 'try'); q = r.ok ? r.q : null; }
            if (q) { qs.push(q); seed = q; } else good = false;
          }
          if (good) { var c = jdist(qs[0], prev) + yi * .15; if (!found || c < found.c) found = {c: c, yaw: key.yaws[yi], qs: qs}; if (c < 1.6) break; }
        }
        if (found) { res.yaw.push(found.yaw); res.q.push(found.qs); res.pitch.push(key.pitch); res.cost = Math.max(res.cost, found.c); prev = found.qs[found.qs.length - 1]; } else all = false;
      }
      if (all && (!best || res.cost < best.cost)) best = res;
      if (best && best.cost < 2.2) break;
    }
    if (best) { if (best.cost > 3.6) err('grasp plan ' + side + ' ' + (labelText || '') + ': a joint turns ' + best.cost.toFixed(2) + ' rad between poses'); return best; }
    err('no consistent grasp: ' + side + ' ' + (labelText || ''));
    return {roll: rolls[0], yaw: keys.map(function (k) { return k.yaws[0]; }), q: keys.map(function (k) { return k.ps.map(function () { return tl.q[side].end(); }); }), pitch: keys.map(function (k) { return k.pitch; }), failed: true};
  };
  // armInto(side, goal, from, o): the last straight stretch onto a goal, from goal + from; the path is solved back from the
  // goal (seed o.q), then the arm moves to its start (joint move, or o.carry: a level carry) and runs it
  K.armInto = function (side, goal, from, o) {
    o = o || {};
    var sh = o.sh || tl.lift.end(), r = o.q ? {q: o.q} : ik(side, goal, sh, tl.q[side].end(), o.label), cands = Array.isArray(from[0]) ? from : [from], best = null;
    var gk = side + '|' + String(o.label || '').replace(/ [^ ]*$/, ''), goals = [r.q];
    var tryGoal = function (gq) {
      cands.forEach(function (fr) {  // the longest straight approach of the candidates
        var d = Math.hypot(fr[0], fr[1], fr[2]), n = Math.max(2, Math.ceil(d / .015)), path = [gq], q = gq;
        if (best && best.reach >= best.d * .9) return;
        for (var i = 1; i <= n; i++) {
          var u = i / n, q2 = ikNear(side, {p: goal.p.map(function (v, k) { return v + fr[k] * u; }), a: goal.a, c: goal.c, strict: goal.strict}, sh, q, .35);
          if (!q2) break;
          path.push(q2); q = q2;
        }
        var reach = (path.length - 1) / n * d;
        if (!best || reach > best.reach) best = {reach: reach, d: d, path: path};
      });
    };
    tryGoal(r.q);
    if (best.reach < best.d * .9) {  // another arm configuration at the goal: the one of an earlier grasp of this kind, then the stowed arm as seed
      [tl.good[gk], STOW[SIDE[side]]].forEach(function (seed) {
        if (!seed || best.reach >= best.d * .9) return;
        var r2 = ik(side, goal, sh, seed, o.label, 'quiet');
        if (r2 && r2.ok && jdist(r2.q, r.q) > .05) tryGoal(r2.q);
      });
    }
    var path = best.path, reach = best.reach, d = best.d;
    if (reach >= d * .9) tl.good[gk] = path[0];
    if (reach < (o.min === undefined ? d * .9 : o.min)) err('arm ' + side + ' ' + (o.label || '') + ': straight approach only ' + (reach * 1000).toFixed(0) + ' mm of ' + (d * 1000).toFixed(0));
    path.reverse();
    if (o.planOnly) { tl.last[side] = path; return tl.c[side]; }
    if (o.carry) K.armCarry(side, path[0], o.carry); else K.armQ(side, path[0], o);
    if (o.waitUntil !== undefined) tl.c[side] = Math.max(tl.c[side], o.waitUntil);
    if (o.pre) o.pre();
    tl.last[side] = path;
    return path.length > 1 ? pushArm(side, path, Math.max(.4, 1.875 * reach / (o.v || .16)), o.ease) : tl.c[side];
  };
  // armOut(side): back out along the last straight approach
  K.armOut = function (side, o) {
    o = o || {};
    var path = tl.last[side].slice().reverse(), q0 = tl.q[side].end();
    if (jdist(path[0], q0) > .05) path.unshift(q0);
    var A = robot.fk(SIDE[side], path[0], tl.lift.end(), robot.bpX, false), B = robot.fk(SIDE[side], path[path.length - 1], tl.lift.end(), robot.bpX, false);
    return path.length > 1 ? pushArm(side, path, Math.max(.4, 1.875 * A.tcp.distanceTo(B.tcp) / (o.v || .22)), o.ease) : tl.c[side];
  };
  // armCarry(side, qEnd, o): a level carry. The hand position follows the joint move to qEnd; at every step the hand is
  // set level again (pitch and roll kept, yaw blended), so a carried object does not tilt.
  K.armCarry = function (side, qEnd, o) {
    o = o || {};
    var sh = tl.lift.end(), s = SIDE[side], q0 = tl.q[side].end(), A = robot.fk(s, q0, sh, robot.bpX, false), B = robot.fk(s, qEnd, sh, robot.bpX, false);
    var ya = Math.atan2(A.approach.y, A.approach.x), yb = Math.atan2(B.approach.y, B.approach.x), pa = Math.asin(clamp(-A.approach.z, -1, 1)), pb = Math.asin(clamp(-B.approach.z, -1, 1));
    if (Math.abs(pa) > 1.45) ya = yb; if (Math.abs(pb) > 1.45) yb = ya;
    var dy = o.long ? yb - ya : angDiff(yb, ya), mx = jdist(q0, qEnd), n = o.n || Math.max(6, Math.ceil(mx / .1), Math.ceil(A.tcp.distanceTo(B.tcp) / .03)), path = [q0], q = q0, miss = 0, tilt = 0;
    var roll = Math.sign(-A.yAxis.x * Math.sin(ya) + A.yAxis.y * Math.cos(ya)) || 1;
    for (var i = 1; i < n; i++) {
      var u = i / n, e = smooth(u), ql = q0.map(function (v, k) { return v + (qEnd[k] - v) * u; }), F = robot.fk(s, ql, sh, robot.bpX, false), yw = ya + dy * e, pt = pa + (pb - pa) * e, bb = 4 * u * (1 - u);
      var g = {p: [F.tcp.x + (o.via ? o.via[0] * bb : 0), F.tcp.y + (o.via ? o.via[1] * bb : 0), F.tcp.z + (o.via ? o.via[2] * bb : 0)], a: [Math.cos(pt) * Math.cos(yw), Math.cos(pt) * Math.sin(yw), -Math.sin(pt)], c: [-roll * Math.sin(yw), roll * Math.cos(yw), 0]};
      var q2 = ikNear(side, g, sh, ql, .8) || ikNear(side, g, sh, q, .5);
      if (q2 && jdist(q2, q) > .6) q2 = null;
      if (!q2) { miss++; q2 = ql; tilt = Math.max(tilt, Math.acos(clamp(F.approach.x * g.a[0] + F.approach.y * g.a[1] + F.approach.z * g.a[2], -1, 1)) / D2R); if (jdist(ql, q) > .6) continue; }
      path.push(q2); q = q2;
    }
    path.push(qEnd);
    if (miss && tilt > 4 && !o.free) err('arm ' + side + ' carry ' + (o.label || '') + ': not level at ' + miss + ' of ' + n + ' steps (up to ' + tilt.toFixed(0) + ' deg)');
    var len = 0; for (i = 1; i < path.length; i++) len = Math.max(len, jdist(path[i], path[i - 1]));
    return pushArm(side, path, o.dur || Math.max(.7, 1.875 * mx / (o.w || 1.3), 1.875 * A.tcp.distanceTo(B.tcp) / (o.v || .35)), linearEase);
  };
  function fkPose(side, q, sh) {
    var F = robot.fk(SIDE[side], q, sh, robot.bpX, false), a = F.approach, yaw = Math.atan2(a.y, a.x);
    return {p: [F.tcp.x, F.tcp.y, F.tcp.z], yaw: yaw / D2R, pitch: Math.asin(clamp(-a.z, -1, 1)) / D2R, roll: Math.sign(-F.yAxis.x * Math.sin(yaw) + F.yAxis.y * Math.cos(yaw)) || 1};
  }
  K.fkPose = fkPose;
  function siteBoxes(sh) {  // what the arms must not touch, in the robot frame at the end of the base track
    var b = basePoseEnd(), c = Math.cos(b.yaw), s = Math.sin(b.yaw), obs = robot.selfBoxes(sh, robot.bpX).filter(function (o) { return !K.noTotes || o.name.indexOf('tote') < 0; }).map(function (o) { return {name: o.name, box: o.box}; });
    colliders.forEach(function (cl) {
      if (cl.arm === false) return;
      var bx = new T.Box3();
      for (var i = 0; i < 4; i++) { var dx = (i & 1 ? cl.box.max.x : cl.box.min.x) - b.x, dy = (i & 2 ? cl.box.max.y : cl.box.min.y) - b.y; bx.expandByPoint(new T.Vector3(c * dx + s * dy, -s * dx + c * dy, cl.box.min.z)); bx.expandByPoint(new T.Vector3(c * dx + s * dy, -s * dx + c * dy, cl.box.max.z)); }
      if (bx.max.x < -1.2 || bx.min.x > 1.2 || bx.max.y < -1.2 || bx.min.y > 1.2) return;
      obs.push({name: cl.name, box: bx});
    });
    return obs;
  }
  // armRoute(side, G, o): a level carry to the hand pose G = {p, pitch, yaw, roll}. A search over hand positions (5 cm)
  // and yaw (15 degrees) finds a way that the arm can follow without a jump of its joints and without touching the
  // robot or the site; pitch and roll never change, so a carried object stays level.
  K.armRoute = function (side, G, o) {
    o = o || {};
    var sh = tl.lift.end(), s = SIDE[side], q0 = tl.q[side].end(), P0 = fkPose(side, q0, sh), H = o.h || .05, YS = 15, gy = P0.yaw + angDiff(G.yaw * D2R, P0.yaw * D2R) / D2R, obs = siteBoxes(sh), lab = side + ' ' + (o.label || '');
    if (Math.abs(P0.pitch - G.pitch) > 4 || P0.roll !== G.roll) err('route ' + lab + ': the hand is at pitch ' + P0.pitch.toFixed(0) + ' roll ' + P0.roll + ', the goal at pitch ' + G.pitch + ' roll ' + G.roll);
    var GP = {p: G.p, yaw: gy, pitch: G.pitch, roll: P0.roll};
    function pose(n) { return {p: [P0.p[0] + n[0] * H, P0.p[1] + n[1] * H, P0.p[2] + n[2] * H], yaw: P0.yaw + n[3] * YS, pitch: G.pitch, roll: P0.roll}; }
    function hg(P) { return K.hand(P.p, P.pitch, P.yaw, P.roll); }
    function dist(A, B) { return Math.hypot(A.p[0] - B.p[0], A.p[1] - B.p[1], A.p[2] - B.p[2]); }
    function hc(P) { return dist(P, GP) / H + Math.abs(P.yaw - gy) / YS * .7; }
    function free(q, P) { return o.free || dist(P, P0) < .09 || dist(P, GP) < .09 || an.collide(s, q, sh, robot.bpX, obs, true).hits.length === 0; }
    var open = [{n: [0, 0, 0, 0], g: 0, f: hc(P0), parent: null}], seen = {}, fails = {}, pops = 0, goal = null, qg = null, DIRS = [[1, 0, 0, 0], [-1, 0, 0, 0], [0, 1, 0, 0], [0, -1, 0, 0], [0, 0, 1, 0], [0, 0, -1, 0], [0, 0, 0, 1], [0, 0, 0, -1]];
    while (open.length && pops < (o.max || 700) && !goal) {
      var bi = 0, i;
      for (i = 1; i < open.length; i++) if (open[i].f < open[bi].f) bi = i;
      var nd = open.splice(bi, 1)[0], key = nd.n.join(',');
      if (seen[key] || (fails[key] || 0) >= 2) continue;
      var P = pose(nd.n), q = nd.parent ? ikNear(side, hg(P), sh, nd.parent.q, .5) : q0;
      pops++;
      if (!q || !free(q, P)) { fails[key] = (fails[key] || 0) + 1; continue; }
      nd.q = q; seen[key] = nd;
      if (Math.abs(P.p[0] - G.p[0]) <= H * .8 && Math.abs(P.p[1] - G.p[1]) <= H * .8 && Math.abs(P.p[2] - G.p[2]) <= H * .8 && Math.abs(P.yaw - gy) <= YS) {
        qg = ikNear(side, hg(GP), sh, q, .7);
        if (qg) { goal = nd; break; }
      }
      for (i = 0; i < 8; i++) {
        var n2 = [nd.n[0] + DIRS[i][0], nd.n[1] + DIRS[i][1], nd.n[2] + DIRS[i][2], nd.n[3] + DIRS[i][3]], k2 = n2.join(',');
        if (seen[k2] || (fails[k2] || 0) >= 2) continue;
        var P2 = pose(n2);
        if (o.zmin !== undefined && P2.p[2] < o.zmin) continue;
        open.push({n: n2, g: nd.g + 1, f: nd.g + 1 + 1.6 * hc(P2), parent: nd});
      }
    }
    if (!goal) { err('route ' + lab + ': no level way found (' + pops + ' hand poses tried)'); var rq = ik(side, hg(GP), sh, q0, lab, 'try'); return K.armCarry(side, rq.q, {label: o.label}); }
    var nodes = [], qs = [];
    for (nd = goal; nd; nd = nd.parent) { nodes.unshift(pose(nd.n)); qs.unshift(nd.q); }
    nodes[0] = P0; nodes.push(GP); qs.push(qg);
    function link(A, B, q) {  // straight in position and yaw, if the arm can follow it
      var n = Math.max(1, Math.ceil(dist(A, B) / .02), Math.ceil(Math.abs(B.yaw - A.yaw) / 5)), out = [];
      for (var k = 1; k <= n; k++) {
        var u = k / n, P = {p: [A.p[0] + (B.p[0] - A.p[0]) * u, A.p[1] + (B.p[1] - A.p[1]) * u, A.p[2] + (B.p[2] - A.p[2]) * u], yaw: A.yaw + (B.yaw - A.yaw) * u, pitch: G.pitch, roll: P0.roll};
        q = ikNear(side, hg(P), sh, q, .4);
        if (!q || !free(q, P)) return null;
        out.push(q);
      }
      return out;
    }
    var path = [q0], i0 = 0, qc = q0, len = 0, turn = 0;
    while (i0 < nodes.length - 1) {
      var seg = null, j;
      for (j = nodes.length - 1; j > i0 && !seg; j--) { seg = link(nodes[i0], nodes[j], qc); if (seg) break; }
      if (!seg) { j = i0 + 1; seg = [qs[j]]; }
      len += dist(nodes[i0], nodes[j]); turn += Math.abs(nodes[j].yaw - nodes[i0].yaw) * D2R;
      path = path.concat(seg); qc = seg[seg.length - 1]; i0 = j;
    }
    for (var pass = 0; pass < 4; pass++) {  // round the corners of the way
      var sm = [path[0]];
      for (i = 1; i < path.length - 1; i++) sm.push(path[i].map(function (v, k) { return (path[i - 1][k] + 2 * v + path[i + 1][k]) / 4; }));
      sm.push(path[path.length - 1]); path = sm;
    }
    K.routes.push({arm: side, label: o.label || '', tried: pops, length_mm: Math.round(len * 1000), yaw_deg: Math.round(turn / D2R)});
    return pushArm(side, path, Math.max(.7, 1.875 * len / (o.v || .32), 1.875 * turn / 1.4), linearEase);
  };
  K.routes = [];
  K.dual = function (gL, gR, o) {  // both arms on straight lines in step (two-arm handling)
    K.sync(['L', 'R']);
    K.armLine('L', gL, o); K.armLine('R', gR, o);
    var a = tl.q.L.s[tl.q.L.s.length - 1], b = tl.q.R.s[tl.q.R.s.length - 1], t1 = Math.max(a.t1, b.t1);
    a.t1 = b.t1 = t1;
    return (tl.c.L = tl.c.R = t1);
  };
  K.stow = function (side, o) { return K.armQ(side, STOW[SIDE[side]], o); };

  // ================================================================= state of a sim time
  var lastHp = null;
  function applyRobot(t) {
    var b = baseAt(t), sh = tl.lift.at(t);
    robot.setPose(b.x, b.y, b.yaw);
    robot.arm.left.grip = tl.g.L.at(t); robot.arm.right.grip = tl.g.R.at(t);
    robot.arm.left.q = tl.q.L.at(t); robot.arm.right.q = tl.q.R.at(t);
    robot.setLift(sh);  // also applies both arms
    setStepLift();
    setWheels(b.w[0], b.w[1]);
    var hp = tl.hp.at(t);
    if (hp !== lastHp) { robot.setHeadPitch(hp); lastHp = hp; }
    robot.g.updateMatrixWorld(true);
    return b;
  }
  function applyState(t) {
    var b = applyRobot(t);
    actors.forEach(function (a) { var p = a.pose.at(t); a.obj.position.set(p[0], p[1], a.z || 0); a.obj.rotation.z = p[2]; if (a.update) a.update(t, a); a.obj.updateMatrixWorld(true); });
    items.forEach(function (it) { updateItem(it, t); it.obj.updateMatrixWorld(true); });
    visByObj.forEach(function (keys, o) { var on = !keys[0].on; for (var i = 0; i < keys.length && keys[i].t <= t; i++) on = keys[i].on; o.visible = on; });
    hooks.forEach(function (h) { h(t, b); });
    return b;
  }
  K.applyState = applyState;

  // ================================================================= shots and cameras
  // A shot shows sim time t0 + (video time in the shot) x speed. cam(u, t) returns [px, py, pz, tx, ty, tz, fov]
  // or 'head' (the head camera frame). A card shot draws a full-frame card instead of the scene.
  K.shot = function (o) {
    var prev = shots[shots.length - 1];
    o.v0 = prev ? prev.v0 + prev.dur : 0;
    o.speed = o.speed || 1;
    if (o.t0 === undefined) o.t0 = prev && !prev.card ? prev.t0 + prev.dur * prev.speed : 0;
    o.t1 = o.t0 + o.dur * o.speed;
    if (o.card && K.cardText) { o.cardText = K.cardText; K.cardText = null; }
    shots.push(o);
    return o;
  };
  K.vt = function (shot, tSim) { return shot.v0 + clamp((tSim - shot.t0) / shot.speed, 0, shot.dur); };  // video time of a sim time inside a shot
  K.camMove = function (a, b, ease) { return function (u) { var e = ease ? ease(u) : u; return a.map(function (v, k) { return v + ((b || a)[k] - v) * e; }); }; };
  K.camTrack = function (a, b, o) {  // offsets from the robot position (world axes); o.yaw: fixed yaw to rotate the offsets by
    o = o || {};
    return function (u, t) {
      var p = baseAt(t), e = o.ease ? o.ease(u) : u, c = Math.cos(o.yaw || 0), s = Math.sin(o.yaw || 0);
      var v = a.map(function (x, k) { return x + ((b || a)[k] - x) * e; });
      return [p.x + c * v[0] - s * v[1], p.y + s * v[0] + c * v[1], v[2], p.x + c * v[3] - s * v[4], p.y + s * v[3] + c * v[4], v[5], v[6]];
    };
  };
  K.camHead = function () { return function () { return 'head'; }; };
  var HEAD_HFOV = 90, HEAD_VFOV = 2 * Math.atan(Math.tan(HEAD_HFOV / 2 * D2R) / (16 / 9)) / D2R;
  var headBasis = null, headM = null;
  function setHeadCamera(aspect) {
    robot.g.updateMatrixWorld(true);
    var f = robot.frames.head_camera_link.obj;
    f.updateWorldMatrix(true, false);
    headM.copy(f.matrixWorld).multiply(headBasis);
    headM.decompose(camera.position, camera.quaternion, camera.scale);
    camera.scale.set(1, 1, 1);
    camera.fov = HEAD_VFOV; camera.aspect = aspect; camera.near = +(Q.get('hnear') || .012); camera.far = 60;
    camera.updateProjectionMatrix(); camera.updateMatrixWorld(true);
  }
  function setCamera(v) {
    if (v === 'head') return setHeadCamera(W / H);
    camera.up.set(0, 0, 1);
    camera.position.set(v[0], v[1], v[2]);
    camera.lookAt(v[3], v[4], v[5]);
    camera.fov = PORTRAIT ? Math.min(80, v[6] * 1.55) : v[6]; camera.aspect = W / H; camera.near = .08; camera.far = 80;
    camera.updateProjectionMatrix(); camera.updateMatrixWorld(true);
  }
  // project a world point with the current camera to pixels of a viewport (x0, y0, w, h); null behind the camera
  var pv = null;
  function project(p, x0, y0, w, h) {
    pv.set(p[0], p[1], p[2]).applyMatrix4(camera.matrixWorldInverse);
    if (pv.z > -.02) return null;
    pv.applyMatrix4(camera.projectionMatrix);
    return [x0 + (pv.x * .5 + .5) * w, y0 + (1 - (pv.y * .5 + .5)) * h];
  }
  function itemBoxPx(it, x0, y0, w, h, pad) {  // screen rectangle of an item (its size box) in the current camera
    var s = it.size || [.1, .1, .1], m = it.obj.matrixWorld, v = new T.Vector3(), a = [1e9, 1e9, -1e9, -1e9], ok = 0;
    var lo = it.meta.box ? it.meta.box[0] : [-s[0] / 2, -s[1] / 2, 0], hi = it.meta.box ? it.meta.box[1] : [s[0] / 2, s[1] / 2, s[2]];
    for (var i = 0; i < 8; i++) {
      v.set(i & 1 ? hi[0] : lo[0], i & 2 ? hi[1] : lo[1], i & 4 ? hi[2] : lo[2]).applyMatrix4(m);
      var q = project([v.x, v.y, v.z], x0, y0, w, h);
      if (!q) continue;
      ok++; a[0] = Math.min(a[0], q[0]); a[1] = Math.min(a[1], q[1]); a[2] = Math.max(a[2], q[0]); a[3] = Math.max(a[3], q[1]);
    }
    if (ok < 8) return null;
    pad = pad || 0;
    var raw = (a[2] - a[0] + 2 * pad) * (a[3] - a[1] + 2 * pad);
    a = [Math.max(x0, a[0] - pad), Math.max(y0, a[1] - pad), Math.min(x0 + w, a[2] + pad), Math.min(y0 + h, a[3] + pad)];
    a.raw = raw;
    return a[2] - a[0] > 4 && a[3] - a[1] > 4 ? a : null;
  }

  // ================================================================= on-screen texts (2D canvas over the rendered frame)
  var comp = document.createElement('canvas'), X = null, U = W / 1920 * (PORTRAIT ? 1.25 : 1), insetC = document.createElement('canvas'), IX = null;
  var F = {h: '"Barlow", "Arial", sans-serif', c: '"Barlow Semi Condensed", "Arial Narrow", sans-serif', m: '"IBM Plex Mono", monospace'};
  var INSET = {w: 480, h: 270, m: 44};
  function rr(x, y, w, h, r) { X.beginPath(); X.moveTo(x + r, y); X.arcTo(x + w, y, x + w, y + h, r); X.arcTo(x + w, y + h, x, y + h, r); X.arcTo(x, y + h, x, y, r); X.arcTo(x, y, x + w, y, r); X.closePath(); }
  function font(wt, px, fam) { X.font = wt + ' ' + px * U + 'px ' + F[fam || 'c']; }
  function wrap(text, maxW) { var words = text.split(' '), lines = [], cur = ''; words.forEach(function (w) { var t = cur ? cur + ' ' + w : w; if (X.measureText(t).width > maxW && cur) { lines.push(cur); cur = w; } else cur = t; }); if (cur) lines.push(cur); return lines; }
  function tickPath(cx, cy, r) { X.beginPath(); X.moveTo(cx - r * .55, cy + r * .02); X.lineTo(cx - r * .15, cy + r * .42); X.lineTo(cx + r * .6, cy - r * .42); }
  function captionBox(speed) {  // the corner caption of the robot page's render mode, with the real speed factor of the shot
    var u = Math.min(W, H) / 620, text = 'OpenAMRobot 2.0, simulation visualization, ' + (Math.round(speed * 10) / 10) + 'x speed';
    X.font = '600 ' + 13 * u + 'px ' + F.c;
    var tw = X.measureText(text).width, bw = tw + 22 * u, bh = 26 * u, bx = 16 * u, by = H - bh - 16 * u;
    rr(bx, by, bw, bh, 6 * u);
    X.fillStyle = NAVY; X.fill();
    X.fillStyle = '#fff'; X.textBaseline = 'middle'; X.textAlign = 'left';
    X.fillText(text, bx + 11 * u, by + bh / 2 + .5 * u);
  }
  var CAP_TOP = H - (26 + 16) * Math.min(W, H) / 620, LEFT = 28 * (W / 1920) * (PORTRAIT ? 1 : 1);
  var TX = K.texts = [];  // every on-screen text with its video time span (shot lists, review)
  K.ov = function (a, b, draw, fade) { OV.push({a: a, b: b, draw: draw, f: fade === undefined ? .3 : fade}); };
  // lower third: bottom left, above the corner caption
  K.lower = function (a, dur, text) {
    TX.push({kind: 'lower third', a: a, b: a + dur, text: text});
    K.ov(a, a + dur, function (k) {
      font(600, 38, 'h');
      var maxW = W - 2 * LEFT - 60 * U, lines = wrap(text, maxW), lh = 48 * U, bh = lines.length * lh + 28 * U, tw = Math.max.apply(null, lines.map(function (l) { return X.measureText(l).width; }));
      var x = LEFT - (1 - k) * 24 * U, y = CAP_TOP - 20 * U - bh;
      X.globalAlpha = k * .93; rr(x, y, tw + 58 * U, bh, 8 * U); X.fillStyle = INK; X.fill();
      X.globalAlpha = k; X.fillStyle = ORANGE; X.fillRect(x, y, 8 * U, bh);
      X.fillStyle = '#fff'; X.textAlign = 'left'; X.textBaseline = 'middle';
      lines.forEach(function (l, i) { X.fillText(l, x + 30 * U, y + 14 * U + lh * (i + .5) + 1 * U); });
    });
  };
  var STEP_Y = function () { return CAP_TOP - 20 * U - 76 * U - 16 * U - 58 * U; };
  // step chip (scene B): lower left, above the lower third
  K.step = function (a, b, n, text, who) {
    TX.push({kind: 'step chip', a: a, b: b, text: n + ' ' + text + (who ? ' (' + who + ')' : '')});
    K.ov(a, b, function (k) {
      font(600, 32, 'c');
      var tw = X.measureText(text).width, x = LEFT, y = STEP_Y(), h = 58 * U, wd = tw + 96 * U, ww = 0;
      if (who) { font(500, 24, 'c'); ww = X.measureText(who).width + 34 * U; }
      X.globalAlpha = k * .93; rr(x, y, wd + ww, h, h / 2); X.fillStyle = INK; X.fill();
      X.globalAlpha = k; X.beginPath(); X.arc(x + h / 2, y + h / 2, h / 2 - 5 * U, 0, 2 * PI); X.fillStyle = ORANGE; X.fill();
      X.fillStyle = INK; font(700, 32, 'c'); X.textAlign = 'center'; X.textBaseline = 'middle'; X.fillText(String(n), x + h / 2, y + h / 2 + 1 * U);
      X.fillStyle = '#fff'; font(600, 32, 'c'); X.textAlign = 'left'; X.fillText(text, x + h + 12 * U, y + h / 2 + 1 * U);
      if (who) { font(500, 24, 'c'); X.fillStyle = '#ffd08a'; X.fillText(who, x + h + 12 * U + tw + 22 * U, y + h / 2 + 2 * U); }
    }, .2);
  };
  // time and heading chip: top left
  K.clock = function (a, b, time, chip) {
    TX.push({kind: 'time', a: a, b: b, text: time + (chip ? ', chip ' + chip : '')});
    K.ov(a, b, function (k) {
      var x = LEFT, y = 40 * U, h = 62 * U;
      font(500, 40, 'm');
      var tw = X.measureText(time).width;
      X.globalAlpha = k * .93; rr(x, y, tw + 44 * U, h, 8 * U); X.fillStyle = INK; X.fill();
      X.globalAlpha = k; X.fillStyle = '#fff'; X.textAlign = 'left'; X.textBaseline = 'middle'; X.fillText(time, x + 22 * U, y + h / 2 + 2 * U);
      if (chip) {
        font(600, 32, 'c');
        var cw = X.measureText(chip).width, cx = x + tw + 44 * U + 14 * U;
        rr(cx, y, cw + 44 * U, h, 8 * U); X.fillStyle = ORANGE; X.fill();
        X.fillStyle = INK; X.fillText(chip, cx + 22 * U, y + h / 2 + 2 * U);
      }
    });
  };
  // event line: under the time, left
  K.event = function (a, dur, text, robotLine) {
    TX.push({kind: 'overlay', a: a, b: a + dur, text: text});
    K.ov(a, a + dur, function (k) {
      font(600, 36, 'h');
      var tw = X.measureText(text).width, x = LEFT - (1 - k) * 20 * U, y = 122 * U, h = 68 * U;
      X.globalAlpha = k * .93; rr(x, y, tw + 56 * U, h, 8 * U); X.fillStyle = robotLine ? ORANGE : '#f4f5f6'; X.fill();
      X.globalAlpha = k; X.fillStyle = INK; X.textAlign = 'left'; X.textBaseline = 'middle'; X.fillText(text, x + 28 * U, y + h / 2 + 2 * U);
    });
  };
  // list panel (task list, order split): left, under the event line
  K.panel = function (a, b, title, rows, o) {
    o = o || {};
    TX.push({kind: 'panel', a: a, b: b, text: title + ': ' + rows.map(function (r) { return r.text + (r.tag ? ' [' + r.tag + ']' : ''); }).join('; ')});
    K.ov(a, b, function (k, tv) {
      var x = LEFT, y = (o.y || 206) * U, w = (o.w || 560) * U, rh = 46 * U, h = 66 * U + rows.length * rh + 14 * U;
      X.globalAlpha = k * .94; rr(x, y, w, h, 10 * U); X.fillStyle = INK; X.fill();
      X.globalAlpha = k; X.fillStyle = ORANGE; X.fillRect(x, y, w, 6 * U);
      font(600, 30, 'h'); X.fillStyle = '#fff'; X.textAlign = 'left'; X.textBaseline = 'middle'; X.fillText(title, x + 24 * U, y + 38 * U);
      rows.forEach(function (r, i) {
        var ry = y + 66 * U + i * rh, hi = r.hi && (!r.hiFrom || tv >= r.hiFrom);
        if (r.head) { font(600, 24, 'c'); X.fillStyle = r.color || '#ffd08a'; X.fillText(r.text, x + 24 * U, ry + rh / 2); return; }
        if (hi) { rr(x + 12 * U, ry + 3 * U, w - 24 * U, rh - 6 * U, 6 * U); X.fillStyle = 'rgba(255,149,0,.22)'; X.fill(); X.fillStyle = ORANGE; X.fillRect(x + 12 * U, ry + 3 * U, 5 * U, rh - 6 * U); }
        font(500, 27, 'c'); X.fillStyle = r.dim ? '#9fb0bf' : '#fff'; X.fillText(r.text, x + 34 * U, ry + rh / 2 + 1 * U);
        if (r.tag) { font(500, 22, 'c'); X.textAlign = 'right'; X.fillStyle = r.tagColor || '#9fb0bf'; X.fillText(r.tag, x + w - 22 * U, ry + rh / 2 + 1 * U); X.textAlign = 'left'; }
      });
    });
  };
  // staff handheld (scene C): a small device card, lower right
  K.handheld = function (a, b, head, title, lines, o) {
    o = o || {};
    TX.push({kind: 'staff handheld overlay', a: a, b: b, text: head + ': ' + title + '; ' + lines.join('; ')});
    K.ov(a, b, function (k) {
      var w = 470 * U, h = (150 + lines.length * 40) * U, x = o.left ? 44 * (W / 1920) - (1 - k) * 24 * U : W - w - 44 * (W / 1920) + (1 - k) * 24 * U, y = (o.left ? CAP_TOP - 24 * U : CAP_TOP + 26 * U) - h - (PORTRAIT ? 150 * U : 0);
      X.globalAlpha = k; rr(x - 10 * U, y - 10 * U, w + 20 * U, h + 20 * U, 26 * U); X.fillStyle = '#0b0e12'; X.fill();
      rr(x, y, w, h, 18 * U); X.fillStyle = '#f4f5f6'; X.fill();
      font(600, 22, 'c'); X.fillStyle = '#5b6672'; X.textAlign = 'left'; X.textBaseline = 'middle'; X.fillText(head.toUpperCase(), x + 26 * U, y + 34 * U);
      X.fillStyle = ORANGE; X.beginPath(); X.arc(x + w - 36 * U, y + 34 * U, 9 * U, 0, 2 * PI); X.fill();
      X.fillStyle = INK; font(700, 32, 'h'); X.fillText(title, x + 26 * U, y + 82 * U);
      font(500, 26, 'c'); X.fillStyle = '#2b333c';
      lines.forEach(function (l, i) { X.fillText(l, x + 26 * U, y + (128 + i * 40) * U); });
    });
  };
  // small note beside a world point (anchor(t) -> [x, y, z]), with a leader line
  K.note = function (a, dur, text, anchor, dx, dy) {
    TX.push({kind: 'note', a: a, b: a + dur, text: text.replace(/\n/g, ' ')});
    K.ov(a, a + dur, function (k, tv, st) {
      var p = project(anchor(st.t), 0, 0, W, H);
      if (!p) return;
      font(500, 26, 'c');
      var lines = text.split('\n'), tw = Math.max.apply(null, lines.map(function (l) { return X.measureText(l).width; })), lh = 34 * U, bw = tw + 36 * U, bh = lines.length * lh + 18 * U;
      var bx = clamp(p[0] + (dx || 120) * U, 10 * U, W - bw - 10 * U), by = clamp(p[1] + (dy || -150) * U, 84 * U, H - bh - 10 * U);  // below the row of the clock
      var il = W - (INSET.m + INSET.w + 16) * (W / 1920);  // and beside the head camera inset
      if (!PORTRAIT && by < (INSET.m + INSET.h + 84) * (W / 1920) && bx + bw > il) bx = il - bw;
      X.globalAlpha = k; X.strokeStyle = ORANGE; X.lineWidth = 2.5 * U; X.beginPath(); X.moveTo(p[0], p[1]); X.lineTo(bx < p[0] ? bx + bw : bx, by + bh / 2); X.stroke();
      X.beginPath(); X.arc(p[0], p[1], 5 * U, 0, 2 * PI); X.fillStyle = ORANGE; X.fill();
      X.globalAlpha = k * .95; rr(bx, by, bw, bh, 8 * U); X.fillStyle = INK; X.fill();
      X.globalAlpha = k; X.strokeStyle = ORANGE; X.lineWidth = 2 * U; X.stroke();
      X.fillStyle = '#fff'; X.textAlign = 'left'; X.textBaseline = 'middle';
      lines.forEach(function (l, i) { X.fillText(l, bx + 18 * U, by + 9 * U + lh * (i + .5) + 1 * U); });
    });
  };
  // head camera view: phases (the deck's words), detection frames and ticks are drawn on the inset, or on the full
  // frame in a head camera shot
  var phases = [], detects = [], ticks = [];
  K.phase = function (a, b, name) { phases.push({a: a, b: b, name: name}); TX.push({kind: 'status chip', a: a, b: b, text: name}); };
  K.detect = function (a, b, item, text, color) { detects.push({a: a, b: b, it: item, text: text, color: color}); TX.push({kind: 'detection frame (drawn only while the object is in the head camera view)', a: a, b: b, text: text}); };
  // a tick line stays for at least 3 s; lines that were given the same end leave together
  K.tick = function (a, b, text) {
    var c = {a: a, b0: b, b: Math.max(b, a + 3), text: text, tx: {kind: 'tick', a: a, b: 0, text: text}}, end = c.b;
    ticks.push(c); TX.push(c.tx);
    ticks.forEach(function (o) { if (o.b0 === b) end = Math.max(end, o.b); });
    ticks.forEach(function (o) { if (o.b0 === b) { o.b = end; o.tx.b = end; } });
  };
  // vis: the part of the view that is free for frames [x0, y0, x1, y1]; lab: [x0, y0, x1, y1] of the label bar of the
  // inset; avoid: rectangle of the status panel in a full-screen head camera shot. A frame is drawn only while at least
  // 35 % of it is inside vis; equal labels that would touch are drawn once.
  function drawDetect(tv, x0, y0, w, h, scale, vis, lab, avoid) {
    var done = [];
    vis = vis || [x0, y0, x0 + w, y0 + h];
    function hit(a, b, m) { return a[0] < b[2] + m && a[2] > b[0] - m && a[1] < b[3] + m && a[3] > b[1] - m; }
    detects.forEach(function (d) {
      if (tv < d.a || tv >= d.b) return;
      var r = d.it.fn ? d.it.fn(x0, y0, w, h) : itemBoxPx(d.it, x0, y0, w, h, 5 * scale);
      if (!r) return;
      var raw = r.raw || (r[2] - r[0]) * (r[3] - r[1]), bot = lab && r[0] < lab[2] ? lab[1] - 3 * scale : vis[3];
      r = [Math.max(r[0], vis[0]), Math.max(r[1], vis[1]), Math.min(r[2], vis[2]), Math.min(r[3], bot)];
      if (r[2] - r[0] < 8 * scale || r[3] - r[1] < 8 * scale || (r[2] - r[0]) * (r[3] - r[1]) < .35 * raw) return;
      var k = clamp((tv - d.a) / .2, 0, 1), col = d.color || ORANGE, L = Math.min(18 * scale, (r[2] - r[0]) / 3, (r[3] - r[1]) / 3);
      X.globalAlpha = k; X.strokeStyle = col; X.lineWidth = 2.5 * scale; X.strokeRect(r[0], r[1], r[2] - r[0], r[3] - r[1]);
      X.lineWidth = 5 * scale; X.beginPath();
      [[r[0], r[1], 1, 1], [r[2], r[1], -1, 1], [r[0], r[3], 1, -1], [r[2], r[3], -1, -1]].forEach(function (c) { X.moveTo(c[0] + c[2] * L, c[1]); X.lineTo(c[0], c[1]); X.lineTo(c[0], c[1] + c[3] * L); });
      X.stroke();
      if (d.text) {
        X.font = '600 ' + 17 * scale + 'px ' + F.c;
        var tw = X.measureText(d.text).width, lh = 22 * scale, tx = Math.min(r[0], x0 + w - tw - 14 * scale), ty = r[1] - 24 * scale, b = function (y) { return [tx, y, tx + tw + 12 * scale, y + lh]; };
        var free = function (y) { return y >= vis[1] && y + lh <= vis[3] && !(avoid && hit(b(y), avoid, 6 * scale)) && !(lab && hit(b(y), lab, 0)); };
        if (!free(ty)) ty = free(r[3] + 2 * scale) ? r[3] + 2 * scale : r[1] + 2 * scale;  // under the frame, or inside its top edge
        var box = b(ty);
        if (!done.some(function (q) { return q.text === d.text && hit(q.box, box, 4 * scale); })) {
          X.fillStyle = col; X.fillRect(tx, ty, tw + 12 * scale, lh);
          X.fillStyle = INK; X.textAlign = 'left'; X.textBaseline = 'middle'; X.fillText(d.text, tx + 6 * scale, ty + 11.5 * scale);
          done.push({text: d.text, box: box});
        }
      }
      X.globalAlpha = 1;
    });
  }
  function phasesBottom(tv, y) {  // lower edge of the status panel that drawPhases draws from y
    var h = 40 * U, yy = y + h + 10 * U, cur = null;
    phases.forEach(function (p) { if (tv >= p.a && tv < p.b) cur = p.name; });
    if (cur === 'Recover') yy += h + 10 * U;
    ticks.forEach(function (c) { if (tv >= c.a && tv < c.b) yy += h + 8 * U; });
    return yy;
  }
  function drawPhases(tv, x, y, w) {
    var names = ['Perceive', 'Decide', 'Act', 'Verify'], cur = null, gap = 8 * U, cw = (w - 3 * gap) / 4, h = 40 * U;
    phases.forEach(function (p) { if (tv >= p.a && tv < p.b) cur = p.name; });
    names.forEach(function (n, i) {
      var on = n === cur, cx = x + i * (cw + gap);
      X.globalAlpha = on ? 1 : .96; rr(cx, y, cw, h, h / 2); X.fillStyle = on ? ORANGE : INK; X.fill();
      X.globalAlpha = 1; X.font = (on ? '700 ' : '500 ') + 21 * U + 'px ' + F.c; X.fillStyle = on ? INK : '#aab7c4'; X.textAlign = 'center'; X.textBaseline = 'middle';
      X.fillText(n, cx + cw / 2, y + h / 2 + 1 * U);
    });
    var yy = y + h + 10 * U;
    if (cur === 'Recover') {
      rr(x, yy, w, h, h / 2); X.fillStyle = '#ffd23f'; X.fill();
      X.font = '700 ' + 21 * U + 'px ' + F.c; X.fillStyle = INK; X.textAlign = 'center'; X.fillText('Recover', x + w / 2, yy + h / 2 + 1 * U);
      yy += h + 10 * U;
    }
    ticks.forEach(function (c) {
      if (tv < c.a || tv >= c.b) return;
      var k = Math.min(clamp((tv - c.a) / .25, 0, 1), clamp((c.b - tv) / .25, 0, 1));
      X.globalAlpha = k * .95; rr(x, yy, w, h, 8 * U); X.fillStyle = '#12351f'; X.fill();
      X.globalAlpha = k; X.strokeStyle = '#49d17d'; X.lineWidth = 2 * U; X.stroke();
      X.lineWidth = 4.5 * U; X.lineCap = 'round'; X.lineJoin = 'round'; tickPath(x + 26 * U, yy + h / 2, 13 * U); X.stroke(); X.lineCap = 'butt'; X.lineJoin = 'miter';
      X.font = '600 ' + 22 * U + 'px ' + F.c; X.fillStyle = '#eafff1'; X.textAlign = 'left'; X.fillText(c.text, x + 50 * U, yy + h / 2 + 1 * U);
      X.globalAlpha = 1;
      yy += h + 8 * U;
    });
  }
  // ---- cards (dark background, orange accent, project font)
  function cardBase() {
    X.fillStyle = '#0b1622'; X.fillRect(0, 0, W, H);
    var g = X.createLinearGradient(0, 0, W, H); g.addColorStop(0, 'rgba(255,149,0,.07)'); g.addColorStop(.6, 'rgba(255,149,0,0)');
    X.fillStyle = g; X.fillRect(0, 0, W, H);
    X.fillStyle = ORANGE; X.fillRect(0, H - 10 * U, W, 10 * U);
  }
  K.cards = {
    title: function (l1, l2, small) {
      K.cardText = l1 + ' ' + l2;
      return function (u) {
        cardBase();
        var k = smooth(clamp(u / .18, 0, 1)), x = (PORTRAIT ? 80 : 190) * U, y = H * .43, maxW = W - x - 120 * U;
        font(700, PORTRAIT ? 64 : 84, 'h');
        var a = wrap(l1, maxW), b = wrap(l2, maxW), lh = (PORTRAIT ? 78 : 100) * U, n = a.length + b.length, y0 = y - n * lh / 2 + lh / 2;
        X.globalAlpha = k; X.fillStyle = ORANGE; X.fillRect(x - 44 * U, y0 - lh * .42, 12 * U, n * lh - lh * .16);
        X.textAlign = 'left'; X.textBaseline = 'middle';
        a.forEach(function (l, i) { X.fillStyle = '#fff'; X.fillText(l, x + (1 - k) * 16 * U, y0 + i * lh); });
        b.forEach(function (l, i) { X.fillStyle = ORANGE; X.fillText(l, x + (1 - k) * 16 * U, y0 + (a.length + i) * lh); });
        if (small) { font(500, 30, 'c'); X.fillStyle = '#9fb0bf'; X.fillText(small, x, y0 + n * lh + 6 * U); }
        X.globalAlpha = 1;
      };
    },
    roadmap: function () {
      return function (u) {
        cardBase();
        var k = smooth(clamp(u / .12, 0, 1)), x = (PORTRAIT ? 80 : 190) * U, maxW = W - x - (PORTRAIT ? 80 : 200) * U, y = H * (PORTRAIT ? .2 : .2);
        X.globalAlpha = k; X.textAlign = 'left'; X.textBaseline = 'middle';
        font(500, 28, 'c'); X.fillStyle = ORANGE; X.fillText('OPENAMROBOT 2.0', x, y - 62 * U);
        font(700, PORTRAIT ? 54 : 66, 'h'); X.fillStyle = '#fff';
        var hd = wrap('Next on the roadmap, in design', maxW);
        hd.forEach(function (l, i) { X.fillText(l, x, y + i * 74 * U); });
        y += hd.length * 74 * U + 50 * U;
        ['Four steered wheels at the corners: sideways and diagonal moves, turns on the spot. No more turning in the aisle to face the shelf.',
          'A longer lift: cases from the floor or a pallet, shelves up to about 1.9 m.'].forEach(function (t) {
          font(500, PORTRAIT ? 36 : 40, 'h');
          var ls = wrap(t, maxW - 50 * U);
          X.fillStyle = ORANGE; X.fillRect(x, y - 12 * U, 22 * U, 22 * U);
          X.fillStyle = '#fff';
          ls.forEach(function (l, i) { X.fillText(l, x + 50 * U, y + i * 54 * U); });
          y += ls.length * 54 * U + 44 * U;
        });
        font(500, 28, 'c'); X.fillStyle = '#9fb0bf';
        wrap('The videos show the current robot with differential drive and the current lift.', maxW).forEach(function (l, i) { X.fillText(l, x, y + 20 * U + i * 36 * U); });
        X.globalAlpha = 1;
      };
    },
    opening: function () {
      return function (u) {
        cardBase();
        var k = smooth(clamp(u / .15, 0, 1)), x = (PORTRAIT ? 80 : 190) * U, maxW = W - x - 120 * U, y = H * .42;
        var a = null, lh = 96 * U;
        (PORTRAIT ? [62] : [80, 74, 68, 62]).some(function (px) { font(700, px, 'h'); a = wrap('Shelves ready. Orders picked. Existing stores.', maxW); return a.length === 1; });  // one line where it fits
        X.globalAlpha = k; X.fillStyle = ORANGE; X.fillRect(x - 44 * U, y - lh * .42, 12 * U, a.length * lh + 60 * U);
        X.fillStyle = '#fff'; X.textAlign = 'left'; X.textBaseline = 'middle';
        a.forEach(function (l, i) { X.fillText(l, x, y + i * lh); });
        font(600, PORTRAIT ? 40 : 48, 'h'); X.fillStyle = ORANGE;
        X.fillText('One robot. Three grocery workflows.', x, y + a.length * lh + 14 * U);
        X.globalAlpha = 1;
      };
    },
    end: function (logo) {
      return function (u) {
        cardBase();
        var k = smooth(clamp(u / .12, 0, 1)), cx = W / 2, y = H * .28;
        X.globalAlpha = k;
        if (logo.emblem) { var eh = 150 * U, ew = eh * logo.emblem.width / logo.emblem.height; X.drawImage(logo.emblem, cx - ew / 2, y - eh / 2, ew, eh); }
        if (logo.word) { var ww = 380 * U, wh = ww * logo.word.height / logo.word.width; X.drawImage(logo.word, cx - ww / 2, y + 100 * U, ww, wh); }
        X.textAlign = 'center'; X.textBaseline = 'middle';
        font(700, PORTRAIT ? 52 : 64, 'h'); X.fillStyle = '#fff';
        var ls = wrap('Start with one site and one workflow.', W - 160 * U);
        ls.forEach(function (l, i) { X.fillText(l, cx, H * .62 + i * 76 * U); });
        font(600, 50, 'h'); X.fillStyle = ORANGE; X.fillText('botshare.ai/validate', cx, H * .62 + ls.length * 76 * U + 24 * U);
        X.globalAlpha = 1; X.textAlign = 'left';
      };
    }};

  // ================================================================= frame
  function shotAt(tv) { var i = shots.length - 1; while (i > 0 && shots[i].v0 > tv) i--; return shots[i]; }
  function drawFrame(tv, o) {
    o = o || {};
    var sh = shotAt(tv), u = clamp((tv - sh.v0) / sh.dur, 0, 1), t = sh.t0 + (tv - sh.v0) * sh.speed, st = {t: t, shot: sh, u: u};
    comp.width = W; comp.height = H;
    X = comp.getContext('2d');
    if (sh.card) sh.card(u, tv - sh.v0);
    else {
      applyState(t);
      var v = sh.cam(u, t, tv - sh.v0), head = v === 'head', inset = sh.inset && !head && OVERLAYS && !o.clean;
      var iw = Math.round(INSET.w * U), ih = Math.round(INSET.h * U), ix = W - Math.round(INSET.m * U) - iw, iy = Math.round(INSET.m * U);
      if (PORTRAIT) { ix = W - Math.round(28 * U) - iw; iy = Math.round(120 * U); }
      if (inset) {  // head camera view, rendered from the head camera frame into a corner of the canvas first
        var rw = Math.min(W, iw * 2), rh = Math.round(rw * 9 / 16);
        setHeadCamera(16 / 9);
        renderer.setRenderTarget(null);
        renderer.setViewport(0, 0, rw, rh); renderer.setScissor(0, 0, rw, rh); renderer.setScissorTest(true);
        renderer.render(scene, camera);
        renderer.setScissorTest(false); renderer.setViewport(0, 0, W, H);
        insetC.width = iw; insetC.height = ih;
        IX = insetC.getContext('2d'); IX.imageSmoothingQuality = 'high';
        IX.drawImage(renderer.domElement, 0, H - rh, rw, rh, 0, 0, iw, ih);
      }
      setCamera(v);
      sim.render();
      X.drawImage(renderer.domElement, 0, 0);
      if (OVERLAYS && !o.clean) {
        OV.forEach(function (e) {
          if (tv < e.a || tv >= e.b) return;
          var k = e.f ? Math.min(clamp((tv - e.a) / e.f, 0, 1), clamp((e.b - tv) / e.f, 0, 1)) : 1;
          X.save(); e.draw(smooth(k), tv, st); X.restore(); X.globalAlpha = 1;
        });
        if (head) {  // full-screen head camera shot: label, detection frames, phases
          drawDetect(tv, 0, 0, W, H, 2.2 * U, [12 * U, 12 * U, W - 12 * U, H - 12 * U], null, [W - 50 * U - INSET.w * U, 30 * U, W, phasesBottom(tv, 110 * U)]);
          X.strokeStyle = ORANGE; X.lineWidth = 6 * U; X.strokeRect(3 * U, 3 * U, W - 6 * U, H - 6 * U);
          font(600, 30, 'c');
          var lt = 'Head camera view, simulated', lw = X.measureText(lt).width;
          rr(W - lw - 44 * U - 40 * U, 40 * U, lw + 44 * U, 54 * U, 8 * U); X.fillStyle = ORANGE; X.fill();
          X.fillStyle = INK; X.textAlign = 'left'; X.textBaseline = 'middle'; X.fillText(lt, W - lw - 22 * U - 40 * U, 68 * U);
          drawPhases(tv, W - 40 * U - INSET.w * U, 110 * U, INSET.w * U);
        } else if (inset) {
          X.drawImage(insetC, ix, iy);
          setHeadCamera(16 / 9);
          X.save(); X.beginPath(); X.rect(ix, iy, iw, ih); X.clip();
          font(600, 19, 'c');
          var labW = X.measureText('Head camera view, simulated').width + 22 * U;
          drawDetect(tv, ix, iy, iw, ih, U, [ix + 5 * U, iy + 5 * U, ix + iw - 5 * U, iy + ih - 5 * U], [ix, iy + ih - 30 * U, ix + labW, iy + ih]);
          X.restore();
          X.strokeStyle = ORANGE; X.lineWidth = 3 * U; X.strokeRect(ix, iy, iw, ih);
          font(600, 19, 'c');
          var t2 = 'Head camera view, simulated', w2 = X.measureText(t2).width;
          X.fillStyle = ORANGE; X.fillRect(ix - 1.5 * U, iy + ih - 30 * U, w2 + 22 * U, 31.5 * U);
          X.fillStyle = INK; X.textAlign = 'left'; X.textBaseline = 'middle'; X.fillText(t2, ix + 9 * U, iy + ih - 14 * U);
          drawPhases(tv, ix, iy + ih + 12 * U, iw);
          setCamera(v);
        }
      }
    }
    if (sh.fadeIn && tv - sh.v0 < sh.fadeIn) { X.globalAlpha = 1 - (tv - sh.v0) / sh.fadeIn; X.fillStyle = '#0b1622'; X.fillRect(0, 0, W, H); X.globalAlpha = 1; }
    if (CAPTION && !o.clean) captionBox(sh.capSpeed || sh.speed);
    return st;
  }
  K.drawFrame = drawFrame;

  // ================================================================= collision check (every Nth frame)
  // Arms: the joint spheres of the page's analysis against the robot's own boxes and the site's boxes (robot frame).
  K.collisionCheck = function (every) {
    var out = {frames: 0, hits: [], every: every || 10}, n = Math.round(K.duration * FPS);
    for (var f = 0; f < n; f += out.every) {
      var tv = f / FPS, sh = shotAt(tv);
      if (sh.card) continue;
      var t = sh.t0 + (tv - sh.v0) * sh.speed, b = applyState(t);
      out.frames++;
      // the robot's own boxes in the robot frame (page check); the site in the world frame, so that a turning robot is checked exactly
      var obs = robot.selfBoxes(robot.sh, robot.bpX).filter(function (o) { return !K.noTotes || o.name.indexOf('tote') < 0; }).map(function (o) { return {name: o.name, box: o.box}; });
      var site = colliders.filter(function (c) {
        if (c.arm === false || (c.until !== undefined && t > c.until) || (c.from !== undefined && t < c.from)) return false;
        return !(c.box.max.x < b.x - 1.3 || c.box.min.x > b.x + 1.3 || c.box.max.y < b.y - 1.3 || c.box.min.y > b.y + 1.3);
      });
      ['left', 'right'].forEach(function (s) {
        var r = an.collide(s, robot.arm[s].q, robot.sh, robot.bpX, obs, false);
        r.hits.forEach(function (h) { if (h.d < -.004) out.hits.push({frame: f, t: +t.toFixed(2), arm: s, part: h.part, obstacle: h.obstacle, depth_mm: +(-h.d * 1000).toFixed(1)}); });
        var F = robot.fk(s, robot.arm[s].q, robot.sh, robot.bpX, true), P = function (m) { return new T.Vector3().setFromMatrixPosition(m); };
        var sh0 = P(F.frames[1]), el = P(F.frames[3]), wr = P(F.frames[5]), fl = P(F.frames[6]), tc = F.tcp.clone();
        var pts = [[sh0.clone().lerp(el, .5), .045, 'upper arm'], [el, .045, 'elbow'], [el.clone().lerp(wr, .5), .04, 'forearm'], [wr, .04, 'wrist'], [fl, .038, 'flange'], [fl.clone().lerp(tc, .5), .035, 'gripper body'], [tc, .014, 'jaws']];
        pts.forEach(function (pt) {
          pt[0].applyMatrix4(robot.g.matrixWorld);
          site.forEach(function (c) {
            var d = c.box.distanceToPoint(pt[0]) - pt[1];
            if (d < -.004) out.hits.push({frame: f, t: +t.toFixed(2), arm: s, part: pt[2], obstacle: c.name, depth_mm: +(-d * 1000).toFixed(1)});
          });
        });
      });
      // base footprint against the site (corners of the base outline)
      var foot = [[M.DIMS.X1 + .035, M.DIMS.HW], [M.DIMS.X1 + .035, -M.DIMS.HW], [M.DIMS.X0 - .04, M.DIMS.HW], [M.DIMS.X0 - .04, -M.DIMS.HW], [M.DIMS.X1 + .035, 0], [0, M.DIMS.HW], [0, -M.DIMS.HW], [M.DIMS.X0 - .04, 0]];
      foot.forEach(function (c) {
        var w = K.toWorld([c[0], c[1], .15], b);
        colliders.forEach(function (cl) { if (cl.floor !== false && cl.box.min.z < .3 && w[0] > cl.box.min.x && w[0] < cl.box.max.x && w[1] > cl.box.min.y && w[1] < cl.box.max.y) out.hits.push({frame: f, t: +t.toFixed(2), arm: 'base', part: 'outline', obstacle: cl.name, depth_mm: 0}); });
      });
    }
    return out;
  };

  function start() {
    I4 = new T.Matrix4(); tmpM = new T.Matrix4(); pw = new T.Matrix4(); pv = new T.Vector3(); headM = new T.Matrix4();
    // camera axes (x right, y up, z back) from the head camera frame (x forward, y left, z up)
    headBasis = new T.Matrix4().makeBasis(new T.Vector3(0, -1, 0), new T.Vector3(0, 0, 1), new T.Vector3(-1, 0, 0));
    K.T = T; K.sim = sim; K.robot = robot; K.an = an; K.scene = scene; K.M = M; K.simStep = step; K.camera = camera; K.renderer = renderer;
    K.world = new T.Group(); K.world.name = 'grocery_site'; scene.add(K.world);
    K.dyn = new T.Group(); K.dyn.name = 'grocery_moving'; scene.add(K.dyn);
    K.CARDS = CARDS;
    var def = window.__groceryScenes[SCENE];
    if (!def) { err('no scene ' + SCENE); return; }
    def(K);
    if (tl.lift) { bake(); applyState(0); }
    var last = shots[shots.length - 1];
    K.duration = last.v0 + last.dur;
    var frames = Math.round(K.duration * FPS);
    window.__store = {fps: FPS, speed: 1, T: K.duration, frames: frames, w: W, h: H, cam: 'grocery ' + SCENE, scene: SCENE, errors: G.errors,
      shots: shots.map(function (s) { return {name: s.name, v0: +s.v0.toFixed(3), dur: s.dur, t0: +s.t0.toFixed(2), speed: s.speed, card: !!s.card, inset: !!s.inset}; }), marks: marks,
      ik: {calls: ikLog.n, fresh: ikLog.fresh, logged: ikLog.rec ? ikLog.rec.length / 10 : 0, firstFresh: ikLog.stale}, routes: K.routes};
    window.__renderFrame = function (n, fmt) { drawFrame((n + .5) / FPS); return fmt === 'jpeg' ? comp.toDataURL('image/jpeg', .9) : comp.toDataURL('image/png'); };
    window.__renderAt = function (tv, cam, fmt) { drawFrame(tv); return fmt === 'jpeg' ? comp.toDataURL('image/jpeg', .9) : comp.toDataURL('image/png'); };
    // development and evidence helpers
    G.still = function (t, cam, speed) {  // a still of sim time t from a free camera (no texts)
      comp.width = W; comp.height = H; X = comp.getContext('2d');
      applyState(t); setCamera(cam); sim.render(); X.drawImage(renderer.domElement, 0, 0);
      return comp.toDataURL('image/png');
    };
    G.collisions = function (every) { return K.collisionCheck(every); };
    G.info = function () { return window.__store; };
    G.ikLog = function () {  // the IK log of this run, as a data URL (saved as model/grocery_ik_<scene>.bin)
      var u = new Uint8Array(new Float32Array(ikLog.out).buffer), s = '';
      for (var i = 0; i < u.length; i += 32768) s += String.fromCharCode.apply(null, u.subarray(i, i + 32768));
      return 'data:application/octet-stream;base64,' + btoa(s);
    };
    window.__captionOverlay = function () { comp.width = W; comp.height = H; X = comp.getContext('2d'); captionBox(1); return comp.toDataURL('image/png'); };
    window.__frameReady = true;
  }

  // ================================================================= boot
  function boot() {
    sim = window.__sim;
    T = sim.THREE; robot = sim.robot; an = sim.an; scene = sim.scene; renderer = sim.renderer; camera = sim.camera; M = window.OAMR_MODEL;
    if (sim.S.tiles) document.getElementById('b-tiles').click();
    ['b-frames', 'b-labels'].forEach(function (id) { var e = document.getElementById(id); if (e && e.getAttribute('aria-pressed') === 'true') e.click(); });
    sim.S.playing = false;
    scene.children.forEach(function (c) { if (c.name === 'store' || c.name === 'helpers' || c.isRectAreaLight) c.visible = false; });
    var fonts = ['500 20px "Barlow"', '600 20px "Barlow"', '700 20px "Barlow"', '500 20px "Barlow Semi Condensed"', '600 20px "Barlow Semi Condensed"',
      '700 20px "Barlow Semi Condensed"', '500 20px "IBM Plex Mono"'].map(function (f) { return document.fonts.load(f); });
    var model = MODEL === 'step46' ? fetch('model/oamr2_rev46_issue6_A1.glb').then(function (r) { if (!r.ok) throw new Error('GLB ' + r.status); return r.arrayBuffer(); })
      .then(function (b) { buildStep(parseGLB(b)); return step.logoReady; }) : Promise.resolve();
    var iklog = (SCENE === 'X' || SCENE === 'M' ? Promise.resolve(null) : fetch('model/grocery_ik_' + SCENE.toLowerCase() + '.bin')).then(function (r) { return r && r.ok ? r.arrayBuffer() : null; }).then(function (b) { if (b && b.byteLength % 40 === 0) K.ikLog.rec = new Float32Array(b); }).catch(function () {});
    Promise.all(fonts.concat([model, iklog])).then(start).catch(function (e) { err(String(e && e.stack || e)); });
  }
  (function wait() {
    var c = window.__sim && window.__sim.renderer.domElement;
    if (!c || c.width !== W || c.height !== H || !window.__groceryScenes || !window.__groceryScenes._ready) { setTimeout(wait, 50); return; }
    boot();
  })();
})();

/* SPDX-License-Identifier: MIT
 * Grocery workflow video C: supermarket aisle before opening, morning readiness item by item. Three priority
 * shelves: cartons (handover between the arms), PET bottles (one lands crooked: recover once), and a shelf
 * with a misplaced item and a true stockout that is reported as an exception.
 * Simulation visualization; engine model/grocery.js, site kit model/grocery_scenes.js.
 */
(function () {
  'use strict';
  var S = window.__groceryScenes, k = S._kit;
  S.C = function (K) {
    k.set(K);
    var T = K.T, PI = Math.PI, ZS = [.16, .52, .86, 1.2, 1.54], FLOOR = k.TOTE_FLOOR, D = .6, CR = k.COVER + k.RISER, TT = k.TOTE, YC = 4.6;
    // ------------------------------------------------------------- site: full-range supermarket aisle, warm light
    k.lights({hemi: .95, key: 1.55, keyColor: '#ffe0b8', sky: '#fff0d8', area: .8, areaColor: '#ffd6a0', cx: 5, cy: 4.6, r: 8.5, exposure: .98, bg: '#241f1a', fills: [[-6, -2, 6, .45, '#ffe9d2'], [6, 3, 6, .4, '#ffe9d2'], [0, -7, 5, .3, '#fff0de']]});
    k.room({x0: 0, y0: -2, x1: 12, y1: 9.2, h: 3.2, floor: '#c5beb2', joint: '#b3ab9e', tile: 3, wall: '#ebe5da', lamp: '#ffe8c8', lampRows: [[1.3, -1.1, 8.3], [3.75, -1.1, 8.3], [6.05, -1.1, 8.3], [8.6, -1.1, 8.3], [10.8, -1.1, 8.3]]});
    k.marks([[3.1, 1.75, 3.1, 7.45, .05], [4.4, 1.75, 4.4, 7.45, .05], [5.4, 1.75, 5.4, 7.45, .05], [6.7, 1.75, 6.7, 7.45, .05]]);
    var b = new K.Batch(), row = function (name, x, yaw) { return k.shelf(b, {name: name, x: x, y: YC, yaw: yaw, len: 6.0, levels: ZS}); };
    var R0 = row('shelf row 0', 1.5, 0), R1 = row('shelf row 1', 3.0, PI), R2 = row('shelf row 2', 4.5, 0), R3 = row('shelf row 3', 5.3, PI), R4 = row('shelf row 4', 6.8, 0), R5 = row('shelf row 5', 7.6, PI), R6 = row('shelf row 6', 9.1, 0);
    k.rollCage(b, 10.6, 1.2, 0); k.crateStack(b, 11.2, 8.4, 3); k.pallet(b, 10.4, 7.6, 0);
    k.dock(b, 3.3, 9.07, 0);  // the robot's charging dock with power, at the end of the aisle
    k.cartonBox(b, 10.25, 7.5, .144, .5, .4, .32, 0); k.cartonBox(b, 10.6, 7.75, .144, .5, .4, .32, .1);
    b.build(K.world);
    [R0, R3, R4, R5, R6].forEach(function (sh, si) { ZS.forEach(function (z, zi) { k.fillPeople(sh, z, si * 5 + zi * 3 + 1); }); });
    [R1, R2].forEach(function (sh, si) { [.16, 1.54].forEach(function (z, zi) { k.fillPeople(sh, z, 3 + si * 4 + zi * 5); }); });
    // robot zone, middle shelves (0.5 to 1.4 m): single products in facings 17 mm apart, cartons narrow side out
    function facing(sh, z, y0, y1, name, o) {
      var f = k.fill(sh, z, y0, y1, name, o || {});
      f.get = function (i, r) { return f.filter(function (e) { return e.i === i && e.r === (r || 0); })[0]; };
      return f;
    }
    function fillLine(sh, z, list) { list.forEach(function (l) { facing(sh, z, l[0], l[1], l[2]); }); }
    var front = function (i) { return function (li, r) { return r === 0 && i.indexOf(li) >= 0; }; };
    // row 2, level 0.86: the three priority facings
    var mu = facing(R2, .86, -2.1, -1.5, 'muesli', {skip: front([3, 4])});                 // shelf 1: two carton facings show gaps
    var wa = facing(R2, .86, -.6, 0, 'water', {skip: front([3, 4])});                      // shelf 2: two PET bottle facings show gaps
    var pe = facing(R2, .86, 1.0, 1.5, 'peas', {skip: front([1])});                        // shelf 3: a misplaced can stands in the peas facing
    var co = facing(R2, .86, 1.56, 2.02, 'corn', {skip: function () { return true; }});    // shelf 3: a true stockout
    fillLine(R2, .86, [[-2.95, -2.16, 'tea'], [-1.44, -.66, 'apple'], [.06, .94, 'beans'], [2.08, 2.95, 'soup']]);
    fillLine(R2, .52, [[-2.95, -1.9, 'rice'], [-1.84, -.9, 'pasta'], [-.84, .2, 'oats'], [.26, 1.3, 'cocoa'], [1.36, 2.95, 'tea']]);
    fillLine(R2, 1.2, [[-2.95, -1.7, 'cocoa'], [-1.64, -.5, 'corn'], [-.44, .8, 'pasta'], [.86, 2.0, 'muesli'], [2.06, 2.95, 'rice']]);
    fillLine(R1, .52, [[-2.95, -1.8, 'apple'], [-1.74, -.6, 'water'], [-.54, .7, 'muesli'], [.76, 1.9, 'rice'], [1.96, 2.95, 'oats']]);
    fillLine(R1, .86, [[-2.95, -2.0, 'soup'], [-1.94, -.8, 'beans'], [-.74, .4, 'tea'], [.46, 1.7, 'peas'], [1.76, 2.95, 'cocoa']]);
    fillLine(R1, 1.2, [[-2.95, -1.6, 'pasta'], [-1.54, -.3, 'oats'], [-.24, 1.0, 'corn'], [1.06, 2.2, 'apple'], [2.26, 2.95, 'tea']]);
    var soup = K.product('soup'), mis = pe.get(1, 0);
    soup.at(mis.w[0], mis.w[1], mis.w[2], R2.yaw);
    K.buildStock(K.world);
    // a member of staff works at the far end of the aisle
    var staff = k.figure({x: 3.9, y: 8.4, yaw: 0, top: '#7a6a5c', vest: '#efe9df'});
    staff.key('carry', -1e3, .1, 1); staff.key('hz', -1e3, .1, 1.1, 1.1); staff.key('hx', -1e3, .1, .36, .36);

    // ------------------------------------------------------------- robot fit: standard layout, stock tote left, empty tote right, a 120 mm riser under each
    k.hidePageTotes(); k.risers();
    var stockT = k.tote('#2f5f9e', 'Stock'), spare = k.tote('#7a8794', null);
    stockT.position.set(TT.X, TT.Y, CR); spare.position.set(TT.X, -TT.Y, CR); K.robot.g.add(stockT); K.robot.g.add(spare);
    function stock(name, lx, ly) { var it = K.product(name); it.on(stockT, lx, ly, TT.A, PI / 2); it.rest = {frame: 'base', p: [TT.X + lx, TT.Y + ly, FLOOR], yaw: PI / 2}; return it; }
    var c1 = stock('muesli', .12, -.04), c2 = stock('muesli', .04, -.04), b1 = stock('water', -.06, .04), b2 = stock('water', -.06, -.05);
    var gap = function (e, name) { var p = K.PT[K.VAR[name].type], it = new K.Item(new T.Object3D(), {kind: 'slot', name: 'gap'}); it.size = [p.d, p.w, p.h]; it.at(e.w[0], e.w[1], e.w[2], 0); return it; };
    var yS = function (e, dy) { return e.w[1] + dy; };
    var m4 = mu.get(4, 0), m3 = mu.get(3, 0), w4 = wa.get(4, 0), w3 = wa.get(3, 0), y1 = yS(m4, .06), y2 = yS(w4, .06), y3 = yS(mis, .32), XA = 3.75, XS = 4.512 - D;

    // ------------------------------------------------------------- timeline
    K.init({x: XA, y: 1.3, yaw: PI / 2, hp: 14});
    K.wait(['B'], 1.0);
    function toStop(y, name) {  // along the aisle, turn on the spot to face the shelf, close in
      K.drive(y - K.basePose().y, .7);
      K.mark(name + '_0');
      K.turn(-PI / 2, .7);
      K.mark(name + '_faced');
      K.head(K.now() - 2, 33, 1.5);
      K.drive(XS - XA, .2);
      K.sync();
      K.mark(name);
    }
    function leave(name) {  // back off, turn back, ready to drive on
      K.stow('L'); K.stow('R');
      K.sync();
      K.mark(name);
      K.head(K.now(), 14, 1.2);
      K.drive(-(XS - XA), .2);
      K.turn(PI / 2, .7);
    }
    function m0() { return K.marks.watch; }
    // shelf 1, cartons: the left arm takes a carton from the stock tote while the right arm sets the previous one into the facing
    toStop(y1, 's1');
    K.wait(['B', 'Z', 'L', 'R'], 1.2);
    var r1 = k.restock(c1, m4.w), r2 = k.restock(c2, m3.w);
    leave('s1Done');
    // shelf 2, PET bottles: the second one lands slightly crooked; recover once, then verify
    toStop(y2, 's2');
    K.wait(['B', 'Z', 'L', 'R'], 1.0);
    var r3 = k.restock(b1, w4.w), r4 = k.restock(b2, w3.w), tp = r4.place, RB = K.PT.bottle.w / 2;
    // released a little off the vertical, the bottle tips against its neighbour (17 mm away): first with the opening jaw, then free
    var lean = function (deg) { var a = deg * PI / 180; return {p: [w3.w[0], w3.w[1] - RB + RB * Math.cos(a), w3.w[2] + RB * Math.sin(a)], quat: new T.Quaternion().setFromAxisAngle(new T.Vector3(1, 0, 0), a)}; };
    K.moveItem(b2, tp + .14, tp + .42, lean(3.2));
    K.moveItem(b2, tp + .8, tp + 1.1, lean(6.4), {ease: function (u) { return u * u; }});
    K.stow('L');
    K.armRoute('R', r4.watch, {label: 'back to check'});  // the arms clear the view of the head camera
    K.sync(['L', 'R']);
    K.mark('watch');
    K.wait(['L', 'R'], 1.8);
    K.mark('crooked', m0() + .2);
    var rc = k.recover('R', b2, w3.w, {at: [w3.w[0], w3.w[1] - .006, w3.w[2]], roll: r4.roll});
    leave('s2Done');
    // shelf 3: a misplaced item goes to the right tote; the empty facing is a true stockout and is reported
    // the robot checks the shelf from the middle of the aisle; the right arm comes up before the robot closes in
    K.drive(y3 - K.basePose().y, .7);
    K.mark('s3_0');
    K.turn(-PI / 2, .7);
    K.mark('s3_faced');
    K.head(K.now() - 2, 33, 1.5);
    K.sync();
    K.wait(['B', 'Z', 'L', 'R'], 2.2);
    K.mark('s3_arm');
    K.wait(['B'], 2.4);
    K.drive(XS - XA, .2);
    K.mark('s3', K.tl.c.B);
    var pk = k.pickPlace('R', soup, [.205, -.115, FLOOR], {waitUntil: K.tl.c.B + .2});
    K.stow('L'); K.stow('R');
    K.sync();
    K.mark('s3Done');
    K.wait(['B', 'Z', 'L', 'R'], 6);
    K.mark('reported');
    K.head(K.now(), 14, 1.2);
    K.drive(-(XS - XA), .2);
    K.sync();
    K.mark('end');
    K.wait(['B'], 16);

    // the member of staff leaves the aisle while the robot works and comes back with the handheld at the end
    var ts = staff.go(K.marks.s1_0 - 3.5, 6.1, 8.5, null, .9);
    ts = staff.go(K.marks.reported - 1, 4.05, 8.7, null, .9);
    staff.turn(ts, -PI / 2, .6);

    // ------------------------------------------------------------- shots
    var m = K.marks, rb = function (t) { var p = K.baseAt(t); return [p.x, p.y, .28]; }, p1 = [XS, y1], p2 = [XS, y2], p3 = [XS, y3];
    function fit(o) { o.speed = Math.max(1, Math.round((o.t1 - o.t0) / o.dur * 10) / 10); o.dur = Math.round((o.t1 - o.t0) / o.speed * 24) / 24; return K.shot(o); }
    K.shot({name: 'title card', dur: 2, card: K.cards.title('Supermarket.', 'Morning readiness, item by item.'), capSpeed: 1});
    var s1 = fit({name: 'establishing: the aisle before opening; the robot arrives with the stock tote left and an empty tote right', dur: 3.5, t0: 0, t1: m.s1_0 - 1.2, inset: true,
      cam: K.camMove([4.75, -1.5, 2.85, 3.85, 3.3, .6, 54], [4.6, -1.2, 2.75, 3.85, 3.5, .6, 52])});
    var s2 = fit({name: 'close, head camera and base front camera in view: the robot stops and turns on the spot to face the first gap', dur: 4, t0: m.s1_0 - 1.2, t1: m.s1 + .8, inset: true,
      cam: K.camMove([3.4, y1 + 2.1, 1.45, 3.85, y1, .78, 42], [3.55, y1 + 1.85, 1.35, 3.9, y1, .8, 42])});
    var s3 = fit({name: 'close: the left arm takes a carton from the stock tote while the right arm sets the previous one into the facing', dur: 7.5, t0: r1.grasp - 1.5, t1: r2.place + 2, inset: true,
      cam: K.camMove([4.0, y1 + 1.8, 1.62, 4.25, y1, .8, 38], [4.08, y1 + 1.5, 1.5, 4.25, y1 - .02, .8, 38])});
    var s4 = fit({name: 'tracking: turn back, drive on, turn to the second shelf', dur: 3.5, t0: m.s1Done + .3, t1: m.s2, inset: true, cam: K.camTrack([-.3, -3.0, 2.1, .1, .1, .8, 44], [-.6, -2.0, 1.55, .35, 0, .9, 44])});
    var s5 = fit({name: 'PET bottles: handover between the arms, the first bottle goes into its facing', dur: 4.5, t0: r3.hand - 2, t1: r4.place - .7, inset: true,
      cam: K.camMove([3.25, y2 + 1.5, 1.8, 4.3, y2 - .05, .64, 42], [3.4, y2 + 1.35, 1.7, 4.3, y2 - .05, .64, 42])});
    var s6 = fit({name: 'head camera, full screen: the second bottle is released and tips against its neighbour; the arm clears the view and the check finds it', dur: 2.8, t0: r4.place - .7, t1: m.crooked + 1.4, cam: K.camHead()});
    var s7 = fit({name: 'recover: regrip and correct once, then verify', dur: 5, t0: m.crooked + 1.4, t1: rc.place + 2.0, inset: true,
      cam: K.camMove([4.06, y2 + .86, 1.46, 4.38, y2 + .05, 1.16, 41], [4.1, y2 + .78, 1.42, 4.38, y2 + .05, 1.16, 40])});
    var s8 = fit({name: 'shelf 3: the camera view finds a misplaced item; the right arm moves it to the right tote', dur: 6, t0: m.s3_faced + .4, t1: pk.place + 1.8, inset: true,
      cam: K.camMove([3.2, y3 - 2.0, 1.85, 4.15, y3 - .2, .68, 47], [3.3, y3 - 1.8, 1.75, 4.15, y3 - .2, .68, 47])});
    var s9 = K.shot({name: 'the empty facing is a true stockout: reported as an exception, the item appears on the staff handheld', dur: 4, t0: m.s3Done + .6, speed: 1, inset: true,
      cam: K.camMove([3.05, y3 + .66, 1.38, 4.55, y3 + .4, 1.14, 42], [3.15, y3 + .62, 1.36, 4.55, y3 + .4, 1.14, 42])});
    var s10 = K.shot({name: 'final slow pan along the aisle', dur: 5, t0: m.end + 4, speed: 1, inset: true, cam: K.camMove([3.3, 1.9, 1.7, 4.6, 4.4, .95, 50], [3.3, 3.1, 1.7, 4.6, 5.9, .95, 50], K.smooth)});
    if (K.CARDS !== 'noroadmap') K.shot({name: 'roadmap card', dur: 4, card: K.cards.roadmap(), capSpeed: 1});

    // ------------------------------------------------------------- on-screen texts
    K.clock(s1.v0, s10.v0, '06:15', 'Before opening'); K.clock(s10.v0, s10.v0 + s10.dur, '06:55', 'Before opening');
    K.event(s1.v0 + .4, 3.4, 'Priority shelves to restore: 3');
    K.note(s2.v0 + .3, 3, 'Differential drive today.\nFour-wheel steering is in development.', function (t) { var p = K.baseAt(t); return [p.x, p.y + .27, .2]; }, 150, -60);  // the side of the base that faces the camera
    K.lower(s3.v0 + .5, 4.5, 'Cartons, cans and PET bottles first.');
    K.lower(s5.v0 + .3, 4.0, 'Today: robot products on the middle shelves, 0.5 to 1.4 m.');
    K.lower(s8.v0 + .6, 4.5, 'Fragile, loose, chilled and fresh goods stay with people.');
    K.event(s9.v0 + .3, 3.6, 'Exception reported: true stockout', true);
    K.handheld(s9.v0 + 1.0, s9.v0 + s9.dur, 'Staff handheld', '1 open exception', ['True stockout: lentils, can', 'Aisle 1, bay 5, middle shelf', 'Reported by the robot just now'], {left: true});
    K.event(s10.v0 + .5, 4.2, 'Shelves ready at opening. 1 open exception reported.');
    // head camera view: phase chip in the deck's words, detection frames, a verification tick per facing
    var g4 = gap(m4, 'muesli'), g3 = gap(m3, 'muesli'), h4 = gap(w4, 'water'), h3 = gap(w3, 'water'), ce = co.get(2, 0), so = new K.Item(new T.Object3D(), {kind: 'slot', name: 'empty facing'});
    so.size = [.3, .44, .13]; so.at(ce.w[0] + .1, ce.w[1], ce.w[2], 0);
    K.phase(s1.v0, K.vt(s2, m.s1_faced), 'Perceive'); K.phase(K.vt(s2, m.s1_faced), s3.v0, 'Decide'); K.phase(s3.v0, K.vt(s3, r2.place + .4), 'Act'); K.phase(K.vt(s3, r2.place + .4), s4.v0, 'Verify');
    K.phase(s4.v0, K.vt(s4, m.s2_faced), 'Perceive'); K.phase(K.vt(s4, m.s2_faced), s5.v0, 'Decide'); K.phase(s5.v0, K.vt(s6, r4.place + .5), 'Act');
    K.phase(K.vt(s6, r4.place + .5), K.vt(s6, m.crooked), 'Verify'); K.phase(K.vt(s6, m.crooked), K.vt(s7, rc.place + .3), 'Recover'); K.phase(K.vt(s7, rc.place + .3), s8.v0, 'Verify');
    K.phase(s8.v0, s8.v0 + .9, 'Perceive'); K.phase(s8.v0 + .9, K.vt(s8, m.s3_arm), 'Decide'); K.phase(K.vt(s8, m.s3_arm), K.vt(s8, pk.place + .4), 'Act'); K.phase(K.vt(s8, pk.place + .4), s9.v0 + 1.2, 'Verify'); K.phase(s9.v0 + 1.2, s10.v0 + s10.dur, 'Verify');
    K.detect(K.vt(s2, m.s1_faced), K.vt(s3, r1.place - .8), g4, 'gap'); K.detect(K.vt(s2, m.s1_faced), K.vt(s3, r2.place - .8), g3, 'gap');
    K.tick(K.vt(s3, r1.place + .5), s4.v0, 'Muesli, facing 1: restored'); K.tick(K.vt(s3, r2.place + .5), s4.v0, 'Muesli, facing 2: restored');
    K.detect(K.vt(s4, m.s2_faced) - 1.7, K.vt(s5, r3.place - .8), h4, 'gap'); K.detect(K.vt(s4, m.s2_faced) - 1.7, K.vt(s5, r4.place - 1), h3, 'gap');
    K.tick(K.vt(s5, r3.place + .5), s8.v0, 'Water, facing 1: restored');
    K.detect(K.vt(s6, m.crooked), K.vt(s7, rc.grasp), b2, 'crooked: recover', '#ff5b5b');
    K.tick(K.vt(s7, rc.place + .6), s8.v0, 'Water, facing 2: restored');
    K.detect(s8.v0 + .4, Math.max(K.vt(s8, pk.grasp), s8.v0 + 3.45), soup, 'misplaced item', '#ff5b5b');
    K.detect(s8.v0 + .7, s9.v0 + s9.dur, so, 'true stockout', '#ff5b5b');
    K.tick(K.vt(s8, pk.place + .4), s9.v0 + 1.2, 'Misplaced item: in the right tote');
    K.tick(s9.v0 + 1.2, s10.v0 + s10.dur, 'Exception reported');
    K.C = {s: [s1, s2, s3, s4, s5, s6, s7, s8, s9, s10], r: [r1, r2, r3, r4], rc: rc, pk: pk, pts: [p1, p2, p3]};
    void R0; void R1; void R3; void R4; void R5; void R6;
  };
  S._ready = true;
})();

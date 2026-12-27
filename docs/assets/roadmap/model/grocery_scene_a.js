/* SPDX-License-Identifier: MIT
 * Grocery workflow video A: compact fulfilment hub. Part 1 replenishment of a pick face from reserve stock,
 * part 2 order picking into the totes "Order A" and "Order B", then the totes go to consolidation.
 * Simulation visualization; engine model/grocery.js, site kit model/grocery_scenes.js.
 */
(function () {
  'use strict';
  var S = window.__groceryScenes, k = S._kit;
  S.A = function (K) {
    k.set(K);
    var PI = Math.PI, ZS = [.16, .52, .86, 1.2, 1.54], FLOOR = k.TOTE_FLOOR, D = .6, CR = k.COVER + k.RISER, TT = k.TOTE;
    // ------------------------------------------------------------- site: compact dark store
    k.lights({hemi: 1.15, key: 2.0, cx: 6, cy: 4.6, r: 8.5, exposure: 1.0, bg: '#20252b', fills: [[-6, -2, 6, .55], [6, 3, 6, .5], [0, -7, 5, .35]]});
    k.room({x0: 0, y0: 0, x1: 12, y1: 9.2, h: 3.2, floor: '#b7bbbf', joint: '#a6aaaf', tile: 3, wall: '#e2e5e8', lampRows: [[1.3, .9, 8.3], [3.75, .9, 8.3], [6.05, .9, 8.3], [8.6, .9, 8.3], [10.8, .9, 8.3]]});
    k.marks([[.55, 2.0, 2.2, 2.0], [.55, .5, .55, 2.0], [2.2, .5, 2.2, 2.0], [3.1, 2.25, 3.1, 6.75, .05], [4.4, 2.25, 4.4, 6.75, .05], [5.4, 2.25, 5.4, 6.75, .05], [6.7, 2.25, 6.7, 6.75, .05],
      [1.2, 8.3, 6.8, 8.3, .05], [7.1, 1.0, 10.1, 1.0, .05]]);
    k.marks([[.75, .7, 1.05, 1.0], [.95, .7, 1.25, 1.0], [1.15, .7, 1.45, 1.0], [1.35, .7, 1.65, 1.0], [1.55, .7, 1.85, 1.0]], '#e8c21f');
    var b = new K.Batch();
    var R1 = k.shelf(b, {name: 'shelf row 1', x: 3.0, y: 4.5, yaw: PI, len: 4.2, levels: ZS}), R2 = k.shelf(b, {name: 'shelf row 2', x: 4.5, y: 4.5, yaw: 0, len: 4.2, levels: ZS}),
      R3 = k.shelf(b, {name: 'shelf row 3', x: 5.3, y: 4.5, yaw: PI, len: 4.2, levels: ZS}), R4 = k.shelf(b, {name: 'shelf row 4', x: 6.8, y: 4.5, yaw: 0, len: 4.2, levels: ZS});
    var RR = k.shelf(b, {name: 'reserve rack', x: 4.0, y: 8.4, yaw: PI / 2, len: 5.2, depth: .62, levels: [CR, 1.12, 1.66, 2.16], top: 2.62, frame: '#2f5f9e', board: '#c9ccd0'});
    k.dock(b, 1.3, .3, 0);
    k.bench(b, 8.6, .55, PI, 2.6);
    k.rollCage(b, 11.35, 3.5, 0); k.rollCage(b, 11.35, 4.5, 0); k.rollCage(b, 10.9, 6.4, PI / 2);
    k.pallet(b, 9.2, 7.9, 0);
    k.cartonBox(b, 9.0, 7.75, .144, .5, .4, .32, 0); k.cartonBox(b, 9.5, 8.05, .144, .5, .4, .32, .1); k.cartonBox(b, 9.2, 7.9, .466, .5, .4, .32, .05);
    k.crateStack(b, 11.2, 8.4, 4); k.crateStack(b, 10.4, 8.4, 2, '#2c7a6e');
    k.cartonBox(b, 9.3, .5, .86, .32, .24, .2, .2); k.cartonBox(b, 9.65, .62, .86, .26, .2, .14, -.1);
    // reserve rack: dense stock in totes and cartons
    [1.12, 1.66, 2.16].forEach(function (z, zi) {
      for (var i = 0; i < 9; i++) {
        var ly = -2.3 + i * .575, w = RR.W(.3, ly, z);
        if ((i + zi) % 3 === 0) k.cartonBox(b, w[0], w[1], z, .44, .5, .3, 0, '#b99a6b');
        else { b.push(w[0], w[1], z, PI / 2); var m = K.mat(['#3a6ea5', '#7a8794', '#2c7a6e'][(i + zi) % 3], .6); b.box(m, 0, 0, .1, .52, .36, .2); b.box(K.mat('#16181a', .6), .262, 0, .15, .004, .12, .03); b.pop(); }
      }
    });
    [-2.2, -1.55, -.2, .95, 1.6, 2.25].forEach(function (ly, i) { var w = RR.W(.3, ly, CR); b.push(w[0], w[1], CR, PI / 2).box(K.mat(i % 2 ? '#7a8794' : '#3a6ea5', .6), 0, 0, .1, .52, .36, .2).pop(); });
    b.build(K.world);
    // shelves outside the robot's tasks
    [R3, R4].forEach(function (sh, si) { ZS.forEach(function (z, zi) { k.fillPeople(sh, z, si * 5 + zi * 3); }); });
    [R1, R2].forEach(function (sh, si) { [.16, 1.54].forEach(function (z, zi) { k.fillPeople(sh, z, 2 + si * 4 + zi * 5); }); });
    // robot zone, middle shelves (0.5 to 1.4 m): facings 17 mm apart, cartons narrow side out
    function facing(sh, z, y0, y1, name, o) {
      var f = k.fill(sh, z, y0, y1, name, o || {});
      f.forEach(function (e) { if (e.dyn) e.item = K.product(name).at(e.w[0], e.w[1], e.w[2], sh.yaw); });
      f.get = function (i, r) { return f.filter(function (e) { return e.i === i && e.r === (r || 0); })[0]; };
      f.dyn = f.filter(function (e) { return e.dyn; });
      return f;
    }
    // row 2 (the robot faces +x): the pick face of part 1 (oats, almost empty) and the PET bottles of stop 2
    var pf = facing(R2, .86, .62, 1.065, 'oats', {skip: function (i, r) { return r > 0 || i < 4; }});
    facing(R2, .86, 1.13, 2.05, 'tea'); facing(R2, .86, .12, .56, 'cocoa'); facing(R2, .86, -2.05, -1.2, 'pasta');
    var wat = facing(R2, .86, -1.14, .06, 'water', {dyn: [-.4, -.8]});
    facing(R2, .52, -2.05, -.9, 'soup'); facing(R2, .52, -.84, .2, 'rice'); facing(R2, .52, .26, 1.1, 'peas'); facing(R2, .52, 1.16, 2.05, 'muesli');
    facing(R2, 1.2, -2.05, -.6, 'cocoa'); facing(R2, 1.2, -.54, .5, 'corn'); facing(R2, 1.2, .56, 2.05, 'pasta');
    // row 1 (the robot faces -x): stop 1 of part 2
    var rice = facing(R1, .52, -1.14, -.3, 'rice', {dyn: [-1.0]}), pasta = facing(R1, .52, -2.05, -1.26, 'pasta', {dyn: [-1.4]});
    var corn = facing(R1, .86, -1.14, -.3, 'corn', {dyn: [-1.0]}), beans = facing(R1, .86, -2.05, -1.26, 'beans', {dyn: [-1.4]});
    facing(R1, .86, -.24, .8, 'tea'); facing(R1, .86, .86, 2.05, 'soup'); facing(R1, .52, -.24, .9, 'oats'); facing(R1, .52, .96, 2.05, 'apple');
    facing(R1, 1.2, -2.05, -.7, 'muesli'); facing(R1, 1.2, -.64, .6, 'peas'); facing(R1, 1.2, .66, 2.05, 'beans');
    K.buildStock(K.world);

    // ------------------------------------------------------------- robot fit: standard layout, a 120 mm riser under each tote
    k.hidePageTotes(); k.risers();
    var stock = k.toteItem('#2f5f9e', 'Stock');
    var stockW = RR.W(.195, 4.0 - 3.578, CR);
    stock.at(stockW[0], stockW[1], stockW[2], PI / 2);
    var plain = k.tote('#7a8794', null), toteA = k.tote('#2f5f9e', 'Order A'), toteB = k.tote('#2c7a6e', 'Order B');
    [[plain, -1], [toteA, 1], [toteB, -1]].forEach(function (t) { t[0].position.set(TT.X, t[1] * TT.Y, CR); K.robot.g.add(t[0]); });
    // prepared stock: four cartons across the tote, a hand's width free in the middle and along the outer wall
    var cartons = [.12, .04, -.04, -.12].map(function (lx) { var c = K.product('oats'); c.on(stock.obj, lx, -.04, TT.A, PI / 2); c.lx = lx; return c; });

    // ------------------------------------------------------------- part 1, 06:00: replenish a pick face from reserve stock
    K.init({x: 1.3, y: 1.5, yaw: PI / 2, hp: 14});
    K.wait(['B'], 1.0);
    K.path([['l', 5.25], ['a', .75, -PI / 2], ['l', 1.7]], .8);
    K.mark('atRack0');
    K.turn(PI / 2, .7);
    K.mark('facedRack');
    K.head(K.now() - 2, 42, 1.5);
    K.drive(.4465, .25);
    K.sync();
    K.mark('docked');
    // the left arm draws the prepared stock tote from the rack level onto the left riser (same height, hand on the outer rim)
    var zr = CR + TT.H - .014, yo = TT.Y + TT.W / 2 - .002, tc = K.toRobot(stock.rest.p)[0], gx = -.06;
    var rim = function (x, dz) { return K.hand([x + gx, yo, zr + (dz || 0)], 60, 0, 1); };
    K.armInto('L', rim(tc), rim(tc).a.map(function (v) { return -v * .09; }), {label: 'onto tote rim', pre: k.opened('L', .004), min: .01});
    K.grip('L', .012, .35);
    K.mark('toteGrip');
    K.attach(stock, 'L', K.now() - .05);
    K.armLine('L', rim(TT.X), {v: .12, label: 'draw tote'});
    K.attach(stock, 'base', K.now() + .1, {p: [TT.X, TT.Y, CR], yaw: 0});
    K.grip('L', .03, .35);
    K.armLine('L', rim(TT.X, .1), {v: .2, label: 'off rim', soft: true});
    K.mark('toteOn');
    K.stow('L'); K.stow('R');
    K.sync();
    K.mark('leaveRack');
    K.head(K.now(), 14, 1.5);
    K.drive(-.4465, .3);
    K.turn(-PI, .8);
    K.drive(7.5 - 5.401, .7);
    K.mark('atFace0');
    K.turn(PI / 2, .7);
    K.mark('facedFace');
    K.head(K.now() - 2, 33, 1.5);
    K.drive(4.512 - D - 3.75, .2);
    K.sync();
    K.mark('atFace');
    // fill the facing with both arms: the left arm takes a carton from the stock tote while the right arm sets the previous one into the facing
    var lanes = [3, 2, 1, 0].map(function (i) { return pf.get(i, 0); }), rs = [];
    cartons.forEach(function (c, i) {
      c.rest = {frame: 'base', p: [TT.X + c.lx, TT.Y - .04, FLOOR], yaw: PI / 2};
      rs.push(k.restock(c, lanes[i].w));
    });
    K.stow('L'); K.stow('R');
    K.sync();
    K.mark('faceFull', rs[3].place + .6);
    K.mark('end1');

    // ------------------------------------------------------------- part 2, 11:00: order picking with both arms
    K.wait(['B', 'Z', 'L', 'R'], 30);
    var T2 = K.now();
    K.jump(3.75, 7.4, -PI / 2);
    K.sync();
    K.vis(stock.obj, T2, false); K.vis(plain, T2, false); K.vis(toteA, 0, false); K.vis(toteB, 0, false); K.vis(toteA, T2, true); K.vis(toteB, T2, true);
    K.head(T2, 14, .1);
    K.mark('T2', T2);
    K.wait(['B'], 1.0);
    K.drive(1.7, .7);
    K.mark('atStop1_0');
    K.turn(-PI / 2, .7);
    K.mark('facedStop1');
    K.head(K.now() - 2, 33, 1.5);
    K.drive(3.75 - (3.0 - .012 + D), .2);
    K.sync();
    K.mark('atStop1');
    var slot = function (side, n) { var s = side === 'L' ? 1 : -1; return [[.31, s * .142, FLOOR], [.205, s * .115, FLOOR], [.11, s * .15, FLOOR]][n]; };
    var iR = rice.dyn[0].item, iB = beans.dyn[0].item, iC = corn.dyn[0].item, iP = pasta.dyn[0].item;
    var pkL1 = k.pickPlace('L', iR, slot('L', 0)), pkR1 = k.pickPlace('R', iB, slot('R', 1));
    K.mark('round1', Math.max(K.tl.c.L, K.tl.c.R));
    var pkL2 = k.pickPlace('L', iC, slot('L', 1)), pkR2 = k.pickPlace('R', iP, slot('R', 0));
    K.stow('L'); K.stow('R');
    K.sync();
    K.mark('leaveStop1');
    K.head(K.now(), 14, 1.2);
    K.drive(-.162, .2);
    K.turn(PI / 2, .7);
    var wL = wat.dyn.filter(function (e) { return e.l[1] > -.6; })[0], wR = wat.dyn.filter(function (e) { return e.l[1] < -.6; })[0], yStop2 = (wL.w[1] + wR.w[1]) / 2;
    K.drive(K.basePose().y - yStop2, .6);
    K.mark('atStop2_0');
    K.turn(PI / 2, .7);
    K.head(K.now() - 2, 33, 1.5);
    K.drive(.162, .2);
    K.sync();
    K.mark('atStop2');
    var pkL3 = k.pickPlace('L', wL.item, slot('L', 2)), pkR3 = k.pickPlace('R', wR.item, slot('R', 2));
    K.stow('L'); K.stow('R');
    K.sync();
    K.mark('picked');
    K.head(K.now(), 14, 1.2);
    K.drive(-.162, .2);
    K.turn(-PI / 2, .7);
    K.path([['l', K.basePose().y - 2.4], ['a', .75, PI / 2], ['l', 3.7]], .8);
    K.mark('atBench0');
    K.turn(-PI / 2, .7);
    K.drive(1.65 - (.9 + .06 + .4235), .2);
    K.sync();
    K.mark('atBench');
    K.head(K.marks.atBench0, 38, 2);
    K.wait(['B'], 14);
    // the picker: works the other aisle with a trolley, then brings the picked items to consolidation and adds them to the order
    var picker = k.figure({x: 6.05, y: 6.3, yaw: -PI / 2, top: '#6b7f72', vest: '#e9ecef'}), trolley = new K.Item(k.trolley('#7a8794'), {kind: 'trolley', name: 'picker trolley'});
    trolley.on(picker.obj, .62, 0, 0, 0);
    picker.key('carry', -1e3, .1, 1); picker.key('hz', -1e3, .1, .98, .98); picker.key('hx', -1e3, .1, .3, .3);
    var bagA = new K.Item(k.bag(), {kind: 'bag', name: 'picker bag'}); bagA.size = [.13, .09, .19];
    bagA.on(trolley.obj, .1, 0, .634, PI / 2);
    var bagB = new K.Item(k.bag('#d2b48c'), {kind: 'bag', name: 'picker bag 2'}); bagB.on(trolley.obj, -.12, -.04, .634, .3);
    var m = K.marks, tPark = m.atBench - 3, tLeave = tPark - 7.2, stops = [5.7, 5.0, 4.4, 3.7, 3.1], dwell = (tLeave - (T2 + 2) - 4.6) / stops.length, tp = T2 + 2;
    stops.forEach(function (y) { tp = picker.go(tp, 6.05, y, -PI / 2, .7) + dwell; });
    tp = picker.go(tLeave, 6.05, 2.05, -PI / 2, .9);
    tp = picker.go(tp, 9.9, 2.0, null, .9);
    tp = picker.turn(tp, -PI / 2, .7);
    K.mark('pickerParked', tp);
    var tb = Math.max(tp + .4, m.atBench + .6), spot = K.toWorld([.2, .232, FLOOR], K.baseAt(m.atBench + 1));
    picker.key('hx', tb, .6, .72); picker.key('hz', tb, .6, .854);
    K.attach(bagA, picker.hand, tb + .7, {p: [0, 0, -.2], yaw: PI / 2});
    picker.key('hz', tb + .8, .6, 1.02); picker.key('hx', tb + .8, .6, .45);
    K.attach(trolley, 'world', tb + 1.3);
    tp = picker.go(tb + 1.5, spot[0] + .55, spot[1], null, .8);
    tp = picker.turn(tp, PI, .6);
    picker.key('hx', tp, .5, .55); picker.key('hz', tp + .3, .9, .64);
    K.attach(bagA, 'base', tp + 1.25, {p: [.2, .232, FLOOR], yaw: 0});
    picker.key('hz', tp + 1.5, .7, 1.0); picker.key('hx', tp + 1.5, .7, .36); picker.key('carry', tp + 1.7, .8, 0);
    K.mark('bagIn', tp + 1.25);
    void R3; void R4; void pkL2; void pkR1; void bagB;

    // ------------------------------------------------------------- shots
    var rb = function (t) { var p = K.baseAt(t); return [p.x, p.y, 1.45]; };
    K.shot({name: 'title card', dur: 2, card: K.cards.title('Compact fulfilment hub.', 'Keep your pickers picking.'), capSpeed: 3});
    var s1 = K.shot({name: 'establishing: hub, robot leaves the dock for the reserve rack', dur: 4.5, t0: 0, speed: 3, inset: true, cam: K.camMove([1.9, .35, 3.0, 3.6, 6.4, .4, 60], [2.2, .6, 2.9, 3.7, 6.6, .4, 58])});
    var s2 = K.shot({name: 'turn to face the rack; the left arm draws the stock tote onto its riser', dur: 7, t0: m.atRack0 - 1.5, speed: 3.5, inset: true,
      cam: K.camMove([1.7, 7.05, 2.0, 3.6, 8.0, .75, 42], [2.35, 7.25, 1.55, 3.55, 8.15, .7, 38], K.smooth)});
    var s3 = K.shot({name: 'tracking: drive to the pick face; head camera and base front camera in view', dur: 4.5, t0: m.leaveRack + 1, speed: 4.5, inset: true, cam: K.camTrack([-.35, -2.9, 2.1, 0, .2, .75, 44], [-.55, -1.75, 1.45, .05, .1, .85, 44])});
    var s4 = K.shot({name: 'close: left arm takes a carton, right arm sets the previous one into the facing', dur: 7, t0: rs[0].grasp - 2, speed: 3, inset: true,
      cam: K.camMove([4.05, 6.95, 1.55, 4.3, 5.42, .88, 36], [4.12, 6.65, 1.42, 4.3, 5.4, .86, 36])});
    var s5 = K.shot({name: 'head camera: a carton goes into the facing', dur: 2.5, t0: rs[2].place - 3.2, speed: 1.5, cam: K.camHead()});
    var s6 = K.shot({name: 'wide: the pick face is full', dur: 3.5, t0: rs[3].place - 4.5, speed: 3, inset: true, cam: K.camMove([3.2, 6.6, 1.75, 4.5, 5.25, .9, 38], [3.3, 6.35, 1.6, 4.5, 5.25, .9, 36])});
    var s7 = K.shot({name: 'wide from above: lunch peak, order split, robot and picker in their aisles', dur: 6, t0: T2 + .5, speed: 3, inset: true, cam: K.camMove([4.9, .6, 3.05, 4.9, 4.9, .3, 62], [4.9, 1.0, 3.05, 4.9, 5.1, .3, 60])});
    var s8 = K.shot({name: 'close along the shelf: both arms pick into Order A and Order B', dur: 7, t0: m.atStop1 - .5, speed: 3, inset: true,
      cam: K.camMove([3.2, 4.45, 1.25, 3.3, 5.72, .78, 44], [3.28, 4.7, 1.15, 3.3, 5.7, .76, 44])});
    var s9 = K.shot({name: 'tracking: turn back, drive on, turn to the next shelf stop, PET bottles', dur: 5.3, t0: m.leaveStop1 + .5, speed: 7, inset: true, cam: K.camTrack([-.3, -3.0, 2.1, .1, .1, .8, 44], [-.6, -2.0, 1.55, .35, 0, .9, 44])});
    var s10 = K.shot({name: 'final wide: totes to consolidation, the picker\'s items join', dur: 5.5, t0: m.atBench - 12, speed: 4, inset: true, cam: K.camMove([8.2, 4.5, 2.4, 8.75, 1.0, .8, 44], [8.5, 3.9, 2.1, 8.75, 1.0, .8, 44])});
    if (K.CARDS !== 'noroadmap') K.shot({name: 'roadmap card', dur: 4, card: K.cards.roadmap(), capSpeed: 4});

    // ------------------------------------------------------------- on-screen texts
    K.clock(s1.v0, s6.v0 + s6.dur, '06:00', 'Replenish');
    K.clock(s7.v0, s10.v0 + s10.dur, '11:00', 'Lunch peak');
    K.event(s1.v0 + .4, 2.3, 'A pick face is almost empty');
    K.event(s1.v0 + 2.7, 3.5, 'Robot: refill it from reserve stock', true);
    K.note(K.vt(s2, m.atRack0), 3, 'Differential drive today.\nFour-wheel steering is in development.', rb, -640, 10);
    K.lower(s3.v0 + .3, 7.2, 'Your systems decide what needs to happen. The robot performs the physical task.');
    K.lower(s8.v0 + .4, 5.6, 'The robot picks eligible products; people handle the rest and the exceptions.');
    K.lower(s10.v0 + 1.9, 3.5, 'The same robot changes role by the hour.');
    K.panel(s7.v0 + .4, s7.v0 + 5.8, 'Order: 8 items', [{head: true, text: 'ROBOT-ELIGIBLE: 3'}, {text: 'Rice, carton', hi: true}, {text: 'Sweetcorn, can', hi: true}, {text: 'Water, PET bottle', hi: true},
      {head: true, text: 'FOR THE PICKER: 5', color: '#9fd0ff'}, {text: 'Bread', dim: true}, {text: 'Eggs', dim: true}, {text: 'Tomatoes', dim: true}, {text: 'Yoghurt', dim: true}, {text: 'Crisps', dim: true}], {w: 470});
    K.event(s9.v0 + s9.dur - 1.7, 3.2, 'An order is picked');
    K.event(s10.v0 + 1.6, 3.6, 'Robot: move the tote to consolidation', true);
    // head camera view: phases, detection frames, verification
    K.phase(s1.v0, K.vt(s2, m.docked - 1), 'Perceive'); K.phase(K.vt(s2, m.docked - 1), K.vt(s2, m.docked + .8), 'Decide'); K.phase(K.vt(s2, m.docked + .8), s3.v0, 'Act');
    K.detect(K.vt(s2, m.docked - 1.5), K.vt(s2, m.toteGrip), stock, 'stock tote');
    K.phase(s3.v0, s3.v0 + 3.6, 'Perceive'); K.phase(s3.v0 + 3.6, s4.v0 + .5, 'Decide'); K.phase(s4.v0 + .5, K.vt(s6, m.faceFull), 'Act'); K.phase(K.vt(s6, m.faceFull), s7.v0, 'Verify');
    cartons.forEach(function (c, i) { [s4, s5, s6].forEach(function (sh) { var a = K.vt(sh, rs[i].grasp - 2.5), e = K.vt(sh, rs[i].grasp + .2); if (e > a + .1) K.detect(a, e, c, 'carton'); }); });
    K.tick(K.vt(s6, m.faceFull), s6.v0 + s6.dur, 'Pick face full');
    K.phase(s7.v0, s7.v0 + 4.4, 'Perceive'); K.phase(s7.v0 + 4.4, s8.v0 + .3, 'Decide'); K.phase(s8.v0 + .3, s9.v0 + .6, 'Act'); K.phase(s9.v0 + .6, K.vt(s9, m.atStop2), 'Perceive'); K.phase(K.vt(s9, m.atStop2), s10.v0, 'Act');
    K.phase(s10.v0, s10.v0 + 1.6, 'Verify'); K.phase(s10.v0 + 1.6, s10.v0 + 5.5, 'Act');
    [[iR, pkL1, 'carton'], [iB, pkR1, 'can'], [iC, pkL2, 'can'], [iP, pkR2, 'carton']].forEach(function (q) { K.detect(K.vt(s8, q[1].grasp - 3.5), K.vt(s8, q[1].grasp + .3), q[0], q[2]); });
    [[wL.item, pkL3], [wR.item, pkR3]].forEach(function (q) { K.detect(K.vt(s9, q[1].grasp - 4), K.vt(s9, q[1].grasp + .3), q[0], 'PET bottle'); });
    K.tick(s10.v0 + .1, s10.v0 + 1.6, 'Order A: 3 of 3 robot items');
    K.A = {s: [s1, s2, s3, s4, s5, s6, s7, s8, s9, s10], picker: picker, bagA: bagA, pf: pf, rs: rs, pk: [pkL1, pkR1, pkL2, pkR2, pkL3, pkR3]};
  };
})();

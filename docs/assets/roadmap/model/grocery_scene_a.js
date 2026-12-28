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
    k.dock(b, 6.95, .13, PI);  // the robot's charging dock with power, at the south wall beside the packing bench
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
    // robot zone, middle shelves (0.5 to 1.4 m): facings 17 mm apart, cartons narrow side out; the facings in which the arms
    // work (WG) are 35 mm apart, and the place behind a product that an arm takes is free
    var WG = .035;
    function facing(sh, z, y0, y1, name, o) {
      var f = k.fill(sh, z, y0, y1, name, o || {});
      f.forEach(function (e) { if (e.dyn) e.item = K.product(name).at(e.w[0], e.w[1], e.w[2], sh.yaw); });
      f.get = function (i, r) { return f.filter(function (e) { return e.i === i && e.r === (r || 0); })[0]; };
      f.dyn = f.filter(function (e) { return e.dyn; });
      return f;
    }
    // row 2 (the robot faces +x): the pick face of part 1 (oats, almost empty) and the PET bottles of stop 2
    var pf = facing(R2, .86, .593, 1.1284, 'oats', {gap: WG, skip: function (i, r) { return r > 0 || i < 4; }});
    facing(R2, .86, 1.19, 2.05, 'tea'); facing(R2, .86, .12, .56, 'cocoa'); facing(R2, .86, -2.05, -1.2, 'pasta');
    var wat = facing(R2, .86, -1.071, .0329, 'water', {gap: .03775, free: true, dyn: [-.4, -.8]});
    facing(R2, .52, -2.05, -.9, 'soup'); facing(R2, .52, -.84, .2, 'rice'); facing(R2, .52, .26, 1.1, 'peas'); facing(R2, .52, 1.16, 2.05, 'muesli');
    facing(R2, 1.2, -2.05, -.6, 'cocoa'); facing(R2, 1.2, -.54, .5, 'corn'); facing(R2, 1.2, .56, 2.05, 'pasta');
    // row 1 (the robot faces -x): stop 1 of part 2
    var rice = facing(R1, .52, -1.153, -.3326, 'rice', {gap: WG, free: true, dyn: [-1.0]}), pasta = facing(R1, .52, -1.9855, -1.2601, 'pasta', {gap: WG, free: true, dyn: [-1.4]});
    var corn = facing(R1, .86, -1.1345, -.3051, 'corn', {gap: WG, free: true, dyn: [-1.0]}), beans = facing(R1, .86, -2.0065, -1.2851, 'beans', {gap: WG, free: true, dyn: [-1.4]});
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
    K.head(K.now() - 2, 52, 1.5);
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
    K.stow('L'); k.stowLine(rs[3].B);  // the hand leaves the shelf front on a straight line before the arm folds
    K.sync();
    K.mark('faceFull', rs[3].place + .6);
    K.drive(-.25, .3);  // back off a little so the head camera sees the whole facing for the check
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
    K.head(K.now() - 2, 46, 1.5);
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
    K.path([['l', K.basePose().y - 2.4], ['a', .75, PI / 2], ['l', 3.0]], .8);
    K.mark('atBench0');
    K.turn(-PI / 2, .7);
    var DB = 1.65 - (.9 + .21 + .4235);  // the front of the base stops 0.21 m from the bench edge: the grippers stay clear of the bench legs
    K.drive(DB, .2 * DB / .2665);        // same duration as before, so the picker's timeline does not move
    K.sync();
    K.mark('atBench');
    K.head(K.marks.atBench0, 38, 2);
    K.wait(['B'], 14);
    // the picker: works the other aisle with a trolley, then brings the picked items to consolidation and adds them to the order
    var picker = k.figure({x: 6.05, y: 6.3, yaw: -PI / 2, top: '#6b7f72', vest: '#e9ecef'}), trolley = new K.Item(k.trolley('#7a8794'), {kind: 'trolley', name: 'picker trolley'});
    // the picker's shift starts with part 2: figure and trolley are not in the hub at 06:00
    K.vis(picker.obj, 0, false); K.vis(trolley.obj, 0, false); K.vis(picker.obj, T2, true); K.vis(trolley.obj, T2, true);
    trolley.on(picker.obj, .62, 0, 0, 0);
    picker.key('carry', -1e3, .1, 1); picker.key('hz', -1e3, .1, .98, .98); picker.key('hx', -1e3, .1, .3, .3);
    var bagA = new K.Item(k.bag(), {kind: 'bag', name: 'picker bag'}); bagA.size = [.13, .09, .19];
    bagA.on(trolley.obj, .1, 0, .634, PI / 2);
    var bagB = new K.Item(k.bag('#d2b48c'), {kind: 'bag', name: 'picker bag 2'}); bagB.on(trolley.obj, -.12, 0, .634, PI / 2);
    var m = K.marks, tPark = m.atBench - 15.5, tLeave = tPark - 7.2, stops = [5.8, 5.3, 4.8, 4.3, 3.8, 3.3], tp = T2 + 1.5;
    function shelfPick(t, yaw) {  // leave the trolley, turn to the shelf, take a product, put it into the trolley tote
      K.attach(trolley, 'world', t);
      t = picker.turn(t + .1, yaw, .7);
      picker.key('hx', t, .5, .56); picker.key('hz', t, .5, 1.28);
      picker.key('hx', t + 1.0, .5, .32); picker.key('hz', t + 1.0, .5, 1.02);
      t = picker.turn(t + 1.6, -PI / 2, .7);
      K.attach(trolley, picker.obj, t, {p: [.62, 0, 0], yaw: 0});
      picker.key('hx', t + .1, .4, .5); picker.key('hz', t + .1, .4, .86);
      picker.key('hx', t + .8, .4, .3); picker.key('hz', t + .8, .4, .98);
      return t + 1.4;
    }
    var cyc = (tLeave - tp) / stops.length;
    stops.forEach(function (y, i) { var t0 = tp + i * cyc, t = picker.go(t0, 6.05, y, -PI / 2, .7); t = shelfPick(t + .4, i % 2 ? 0 : PI); if (t + 4.6 < t0 + cyc - .8) shelfPick(t + .6, i % 2 ? PI : 0); });
    tp = picker.go(tLeave, 6.05, 2.05, -PI / 2, .9);
    tp = picker.go(tp, 9.85, 2.05, null, .9);
    tp = picker.turn(tp, -PI / 2, 1.4);
    K.mark('pickerParked', tp);
    // the picker's items join the totes at the bench: two bags from the trolley onto the bench top, at the end of the bench
    // away from the robot (the robot stops 1.6 m and more, centre to centre, from where the picker stands)
    function bagToBench(bag, t, x, hx) {
      picker.key('hx', t, .6, hx); picker.key('hz', t, .6, .854);
      K.attach(bag, picker.hand, t + .7, {p: [0, 0, -.2], yaw: PI / 2});
      picker.key('hz', t + .8, .6, 1.1); picker.key('hx', t + .8, .6, .45);
      var a = picker.go(t + 1.5, x, 1.5, null, .8);
      a = picker.turn(a, -PI / 2, 1.2);
      picker.key('hx', a, .5, .68); picker.key('hz', a + .2, .6, 1.085);
      K.attach(bag, 'world', a + 1.0, {p: [x, .82, .86], yaw: 0});
      picker.key('hx', a + 1.2, .6, .36); picker.key('hz', a + 1.2, .6, 1.0);
      return a + 1.9;
    }
    K.attach(trolley, 'world', tp + .3);
    tp = bagToBench(bagB, tp + .5, 9.42, .5);
    tp = picker.go(tp, 9.85, 2.05, null, .8);
    tp = picker.turn(tp, -PI / 2, 1.2);
    tp = bagToBench(bagA, Math.max(tp + .3, m.atBench - 2), 9.1, .72);
    picker.key('carry', tp, .8, 0);
    K.mark('bagIn', tp - .9);
    void R3; void R4; void pkL2; void pkR1;

    // ------------------------------------------------------------- shots
    var rb = function (t) { var p = K.baseAt(t); return [p.x, p.y, .28]; };
    K.shot({name: 'title card', dur: 2, card: K.cards.title('Compact fulfilment hub.', 'Keep your pickers picking.'), capSpeed: 1});
    var s1 = K.shot({name: 'establishing: hub, the robot drives to the reserve rack', dur: 4.5, t0: 8.4, speed: 1, inset: true, cam: K.camMove([1.9, .35, 3.0, 3.3, 6.4, .4, 60], [2.1, .5, 2.95, 3.3, 6.6, .4, 58])});
    var s2 = K.shot({name: 'turn to face the rack; the left arm draws the stock tote onto its riser', dur: 6.5, t0: m.atRack0 - 1.5, speed: 3.5, inset: true,
      cam: K.camMove([1.7, 7.05, 2.0, 3.85, 8.05, .8, 42], [2.35, 7.25, 1.55, 3.8, 8.0, .86, 40], K.smooth)});
    var s3 = K.shot({name: 'tracking: drive to the pick face; head camera and base front camera in view', dur: 4.5, t0: m.leaveRack + 1, speed: 4.5, inset: true, cam: K.camTrack([-.35, -2.9, 2.1, 0, .2, .75, 44], [-.55, -1.75, 1.45, .05, .1, .85, 44])});
    var s4 = K.shot({name: 'close: left arm takes a carton, right arm sets the previous one into the facing', dur: 7, t0: rs[0].grasp - 2, speed: 3, inset: true,
      cam: K.camMove([4.05, 6.95, 1.55, 4.3, 5.42, .88, 36], [4.12, 6.65, 1.42, 4.3, 5.4, .86, 36])});
    var s5 = K.shot({name: 'head camera: a carton goes into the facing', dur: 2.5, t0: rs[2].place - 3.2, speed: 1.5, cam: K.camHead()});
    var s6 = K.shot({name: 'wide: the pick face is full', dur: 5, t0: rs[3].place - 3, speed: 3, inset: true, cam: K.camMove([3.4, 3.35, 1.8, 4.2, 5.4, .9, 40], [3.45, 3.55, 1.72, 4.2, 5.4, .9, 40])});
    var s7 = K.shot({name: 'wide from above: lunch peak, order split, robot and picker in their aisles', dur: 5.375, t0: T2 + .5, speed: (m.atStop1 - 1 - T2) / 5.375, inset: true, cam: K.camMove([4.9, .6, 3.05, 4.9, 4.9, .3, 62], [4.9, 1.0, 3.05, 4.9, 5.1, .3, 60])});
    var s8 = K.shot({name: 'from above and behind: both arms pick into Order A and Order B', dur: 7, t0: m.atStop1 - .5, speed: 3, inset: true,
      cam: K.camMove([4.95, 5.72, 2.8, 3.4, 5.72, .8, 44], [4.8, 5.72, 2.68, 3.4, 5.72, .8, 44])});
    var s9 = K.shot({name: 'tracking: drive on, turn to the next shelf stop, PET bottles, turn back', dur: 5, t0: m.atStop2_0 - 4, speed: 7.4, inset: true, cam: K.camTrack([-.3, -3.0, 2.1, .1, .1, .8, 44], [-.6, -2.0, 1.55, .35, 0, .9, 44])});
    var s10 = K.shot({name: 'final wide: totes to consolidation, the picker\'s items join at the bench', dur: 6.5, t0: m.atBench0 - 5, speed: 2.5, inset: true, cam: K.camMove([5.2, 2.9, 3.1, 8.05, 1.5, .35, 56], [5.2, 2.9, 3.1, 8.45, 1.42, 1.0, 53], function (u) { return K.smooth(Math.min(1, 2.4 * u)); })});
    if (K.CARDS !== 'noroadmap') K.shot({name: 'roadmap card', dur: 4, card: K.cards.roadmap(), capSpeed: 1});

    // ------------------------------------------------------------- on-screen texts
    K.clock(s1.v0, s6.v0 + s6.dur, '06:00', 'Replenish');
    K.clock(s7.v0, s10.v0 + s10.dur, '11:00', 'Lunch peak');
    K.event(s1.v0 + .2, 3.05, 'A pick face is almost empty');
    K.event(s1.v0 + 3.4, 3.3, 'Robot: refill it from reserve stock', true);
    K.note(K.vt(s2, m.atRack0), 3, 'Differential drive today.\nFour-wheel steering is in development.', rb, -760, -40);
    K.lower(s3.v0 + .3, 4.0, 'Your systems decide what needs to happen. The robot performs the physical task.');
    K.lower(s9.v0 + .2, 3.6, 'The robot picks eligible products; people handle the rest and the exceptions.');
    K.lower(s10.v0 + 2.6, 3.8, 'The same robot changes role by the hour.');
    K.panel(s7.v0 + .3, s7.v0 + 5.25, 'Order: 8 items', [{head: true, text: 'ROBOT-ELIGIBLE: 3'}, {text: 'Rice, carton', hi: true}, {text: 'Sweetcorn, can', hi: true}, {text: 'Water, PET bottle', hi: true},
      {head: true, text: 'FOR THE PICKER: 5', color: '#9fd0ff'}, {text: 'Bread', dim: true}, {text: 'Eggs', dim: true}, {text: 'Tomatoes', dim: true}, {text: 'Yoghurt', dim: true}, {text: 'Crisps', dim: true}], {w: 470});
    // the order is picked when the last bottle stands in its tote; the instruction follows while the robot is on its way
    var a1 = K.vt(s9, Math.max(pkL3.place, pkR3.place) + .5), a2 = a1 + 3.1;
    K.event(a1, 3.0, 'An order is picked');
    K.event(a2, 3.1, 'Robot: move the tote to consolidation', true);
    // head camera view: phases, detection frames, verification
    K.phase(s1.v0, K.vt(s2, m.docked - 1), 'Perceive'); K.phase(K.vt(s2, m.docked - 1), K.vt(s2, m.docked + .8), 'Decide'); K.phase(K.vt(s2, m.docked + .8), s3.v0, 'Act');
    K.detect(K.vt(s2, m.toteGrip + 2.2) - 3.1, K.vt(s2, m.toteGrip + 2.2), stock, 'stock tote');
    K.phase(s3.v0, s3.v0 + 3.6, 'Perceive'); K.phase(s3.v0 + 3.6, s4.v0 + .5, 'Decide'); K.phase(s4.v0 + .5, K.vt(s6, m.faceFull + 2.9), 'Act'); K.phase(K.vt(s6, m.faceFull + 2.9), s7.v0, 'Verify');
    // a frame stays for 3 s where the shot allows it (it is drawn only while the object is in the head camera view)
    function span(sh, t0, t1) {
      var a = K.vt(sh, t0), e = K.vt(sh, t1); if (e < a + .1) return null;
      a = Math.max(sh.v0 + .1, Math.min(a, e - 3.2));
      return [a, Math.max(e, Math.min(a + 3.2, sh.v0 + sh.dur))];  // after the grasp the frame follows the product in the gripper
    }
    cartons.forEach(function (c, i) { [s4, s5, s6].forEach(function (sh) { var q = span(sh, rs[i].grasp - 2.5, rs[i].grasp + .2); if (q) K.detect(q[0], q[1], c, 'carton'); }); });
    K.tick(Math.min(K.vt(s6, m.faceFull + 2.9), s6.v0 + s6.dur - 3.02), s6.v0 + s6.dur, 'Pick face full');
    K.phase(s7.v0, s7.v0 + 3.9, 'Perceive'); K.phase(s7.v0 + 3.9, s8.v0 + .3, 'Decide'); K.phase(s8.v0 + .3, s9.v0 + .3, 'Act'); K.phase(s9.v0 + .3, K.vt(s9, m.atStop2), 'Perceive'); K.phase(K.vt(s9, m.atStop2), a1, 'Act');
    K.phase(a1, a2, 'Verify'); K.phase(a2, s10.v0 + s10.dur, 'Act');
    [[iR, pkL1, 'carton'], [iB, pkR1, 'can'], [iC, pkL2, 'can'], [iP, pkR2, 'carton']].forEach(function (q) { var d = span(s8, q[1].grasp - 3.5, q[1].grasp + .3); if (d) K.detect(d[0], d[1], q[0], q[2]); });
    [[wL.item, pkL3], [wR.item, pkR3]].forEach(function (q) { var d = span(s9, q[1].grasp - 4, q[1].grasp + .3); if (d) K.detect(d[0], d[1], q[0], 'PET bottle'); });
    K.tick(a1 + .1, a1 + 3.3, 'Order A: 3 of 3 robot items'); K.tick(a1 + .3, a1 + 3.3, 'Order B: 3 of 3 robot items');
    K.A = {s: [s1, s2, s3, s4, s5, s6, s7, s8, s9, s10], picker: picker, bagA: bagA, pf: pf, rs: rs, pk: [pkL1, pkR1, pkL2, pkR2, pkL3, pkR3]};
  };
})();

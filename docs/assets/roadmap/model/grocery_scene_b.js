/* SPDX-License-Identifier: MIT
 * Grocery workflow video B: discount store before opening, shelf-ready case exchange in eight steps.
 * The robot carries two light cases on a case carrier (concept, not part of hardware rev 4.6 issue 6) and handles
 * every case with both arms: one gripper on each side wall of the case.
 * Simulation visualization; engine model/grocery.js, site kit model/grocery_scenes.js.
 */
(function () {
  'use strict';
  var S = window.__groceryScenes, k = S._kit;
  S.B = function (K) {
    k.set(K);
    var T = K.T, PI = Math.PI, ZB = [.16, .52, 1.2, 1.62];
    // the shelf-ready case: 300 x 200 x 220 mm, open (low) front, six cartons with the narrow side out
    var CL = .30, CW = .20, CH = .22, CT = .006, PITCH_Y = CW + .017;
    // the case carrier (concept): plate top 355 mm above the floor, two case positions, 120 mm free centre channel
    var PZ = .355, CYL = .16, XC = .34, XS = .385, XF = .64, GX = .18, HW = CW / 2 - CT / 2, PB = 60, ZT = PZ + CH - .015;
    var card = K.mat('#b58d5c', .9), cardIn = K.mat('#c9a573', .9), CASES = ['oats', 'tea', 'cocoa', 'pasta', 'muesli', 'rice'];
    function caseGeo(b, name, o) {  // origin: bottom centre; local x: length (open front at -x), y: width
      o = o || {};
      var v = name ? K.VAR[name] : null, body = v ? K.mat(v.bg, .7) : null, band = v ? K.mat(v.band, .65) : null;
      b.box(card, 0, 0, CT / 2, CL, CW, CT);
      b.box(card, 0, CW / 2 - CT / 2, CH / 2, CL, CT, CH).box(card, 0, -CW / 2 + CT / 2, CH / 2, CL, CT, CH);
      b.box(card, CL / 2 - CT / 2, 0, CH / 2, CT, CW - 2 * CT, CH);
      b.box(card, -CL / 2 + CT / 2, 0, .03, CT, CW - 2 * CT, .06);
      b.box(cardIn, 0, 0, CT + .0006, CL - 2 * CT, CW - 2 * CT, .001);
      if (band) b.box(band, -CL / 2 - .0006, 0, .03, .001, CW - .03, .034);
      if (v && !o.empty) [-.062, 0, .062].forEach(function (y) { [-.078, .066].forEach(function (x, r) {
        b.box(body, x, y, CT + .075, .12, .058, .15);
        b.box(band, x - .035, y, CT + .15 + .0004, .034, .058, .0008);
        if (r === 0) b.box(band, x - .0605, y, CT + .1, .001, .058, .038);
      }); });
      if (o.damaged) {  // a crushed corner and a torn side
        b.push(-CL / 2 + .05, CW / 2 - .02, CH - .05, .5).box(K.mat('#7a5a34', .95), 0, 0, 0, .13, .05, .1).pop();
        b.box(K.mat('#5d4428', .95), -.02, CW / 2 + .0006, CH / 2, .16, .001, .09);
      }
    }
    function caseItem(name, o) {
      var g = new T.Group(), b = new K.Batch();
      caseGeo(b, name, o); b.build(g);
      var it = new K.Item(g, {kind: 'case', name: (o && o.label) || ('case ' + (name || 'empty'))});
      it.size = [CL, CW, CH]; it.caseEmpty = !!(o && o.empty);
      return it;
    }
    // ------------------------------------------------------------- site: discount store before opening, reduced lights
    k.lights({hemi: .42, key: .6, keyColor: '#dfe9ff', area: .3, areaColor: '#e6efff', cx: 5, cy: 5.6, r: 8.5, exposure: .62, bg: '#12161b', fills: [[-6, -2, 6, .24], [6, 3, 6, .2]]});
    k.room({x0: 0, y0: 0, x1: 11, y1: 9.2, h: 3.2, floor: '#a9adb1', joint: '#989ca1', tile: 3, wall: '#d5d9dd', lampRows: [[3.75, .9, 8.3], [8.6, .9, 8.3]], lampSkip: function (ri, i) { return (ri + i) % 2 === 1; }, lampOn: 1.1});
    k.marks([[3.1, 2.25, 3.1, 6.75, .05], [4.4, 2.25, 4.4, 6.75, .05], [5.4, 2.25, 5.4, 6.75, .05], [6.7, 2.25, 6.7, 6.75, .05], [2.9, 8.2, 5.4, 8.2, .05], [1.4, 7.0, 2.9, 7.0, .05]]);
    var b = new K.Batch();
    var R1 = k.shelf(b, {name: 'shelf row 1', x: 3.0, y: 4.5, yaw: PI, len: 4.2, levels: ZB}), R2 = k.shelf(b, {name: 'shelf row 2', x: 4.5, y: 4.5, yaw: 0, len: 4.2, levels: ZB}),
      R3 = k.shelf(b, {name: 'shelf row 3', x: 5.3, y: 4.5, yaw: PI, len: 4.2, levels: ZB}), R4 = k.shelf(b, {name: 'shelf row 4', x: 6.8, y: 4.5, yaw: 0, len: 4.2, levels: ZB});
    var R0 = k.shelf(b, {name: 'shelf row 0', x: 1.5, y: 4.0, yaw: 0, len: 4.2, levels: ZB}), R5 = k.shelf(b, {name: 'shelf row 5', x: 8.3, y: 4.5, yaw: PI, len: 4.2, levels: ZB});
    // goods in open-front shelf-ready cases, 17 mm apart; one middle-shelf position of row 2 holds an empty tray. Beside that
    // position the gap is 45 mm (GW) on both sides, so that the outer finger of each gripper fits between the cases
    var LY = function (i) { return -1.845 + i * PITCH_Y; }, TI = 9, TZ = .52, GW = .045, slotW = R2.W(.013 + CL / 2, LY(TI), TZ), fixed = [];
    [R0, R1, R2, R3, R4, R5].forEach(function (sh, si) {
      ZB.forEach(function (z, zi) {
        for (var i = 0; i < 18; i++) {
          if (sh === R2 && zi === 1 && i === TI) continue;
          var wide = sh === R2 && zi === 1 ? (i < TI ? -1 : 1) * (GW - .017) : 0;
          var w = sh.W(.013 + CL / 2, LY(i) + wide, z), name = sh === R2 && zi === 1 && Math.abs(i - TI) <= 2 ? 'oats' : CASES[(Math.floor(i / 3) + si * 2 + zi) % CASES.length];
          b.push(w[0], w[1], z, sh.yaw); caseGeo(b, name); b.pop(); fixed.push([w[0], w[1], z, sh.yaw]);
        }
      });
    });
    // staging area near the back room door: an opened pallet, the roll cage with prepared light cases, the cardboard collection container
    // The roll cage stands with its open long side to the aisle: 800 mm wide, 720 mm deep. The robot takes the case at
    // x = 3.75, and with the 720 mm side to the aisle the right wall of the cage (x = 3.98) was 0.23 m from the centre line of
    // the robot: the outer finger of the right gripper went through it. Now that wall is at x = 4.06; the left wall and the front are where they were.
    var CGW = .8, CGD = .72, CGX = 3.26 + CGW / 2, CGY = 8.3 + CGD / 2, ZC = .42, ZU = 1.15, BINX = 5.35, BINF = 8.4, YT = slotW[1];
    k.rollCage(b, CGX, CGY, 0, {open: 'front', w: CGW, d: CGD});
    b.cbox('roll cage level', K.mat('#8e959c', .5, .5), CGX, CGY, ZC - .01, CGW - .02, CGD - .02, .02).cbox('roll cage level', K.mat('#8e959c', .5, .5), CGX, CGY, ZU - .01, CGW - .02, CGD - .02, .02);
    [[3.49, 8.62, .19, 'tea'], [3.75, 8.62, .19, 'cocoa'], [3.75, 8.63, ZU, 'pasta']].forEach(function (c) { b.push(c[0], c[1], c[2], PI / 2); caseGeo(b, c[3]); b.pop(); fixed.push([c[0], c[1], c[2], PI / 2]); });
    k.pallet(b, 2.1, 8.35, 0);
    k.dock(b, 6.2, 9.07, 0);  // the robot's charging dock with power, at the north wall
    [[1.75, 8.15, .144, 'rice'], [2.05, 8.5, .144, 'muesli'], [2.45, 8.2, .144, 'tea'], [1.8, 8.55, .144, 'cocoa'], [2.0, 8.3, .364, 'rice']].forEach(function (c, i) { b.push(c[0], c[1], c[2], PI / 2 + (i % 2 ? .06 : -.04)); caseGeo(b, c[3]); b.pop(); });
    b.box(K.mat('#cfd8dc', .3, 0), 2.62, 8.62, .2, .5, .34, .012);  // the removed stretch film
    // back room door in the north wall
    b.box(K.mat('#4b5661', .7), .95, 9.17, 1.05, 1.1, .05, 2.1).box(K.mat('#2b3139', .6), .95, 9.14, 1.05, .04, .03, 2.1).box(K.mat('#c9ced3', .4, .6), 1.38, 9.13, 1.05, .03, .04, .16);
    // cardboard collection container, flattened cardboard inside. Its front (0.33 m) is lower than the carrier plate (0.355 m):
    // the tray on the carrier reaches over it when the robot stands at the container
    var bin = K.mat('#6a7a59', .8), bw = .8, bd = .7;
    b.push(BINX, BINF + bd / 2, 0, 0);
    b.cbox('collection container', bin, 0, -bd / 2 + .004, .165, bw, .008, .33).cbox('collection container', bin, 0, bd / 2 - .004, .31, bw, .008, .62);
    b.cbox('collection container', bin, -bw / 2 + .004, 0, .31, .008, bd, .62).cbox('collection container', bin, bw / 2 - .004, 0, .31, .008, bd, .62);
    b.box(K.mat('#3d4636', .8), 0, 0, .02, bw, bd, .04);
    for (var ci = 0; ci < 6; ci++) b.push(.03 * (ci % 3 - 1), .02 * (ci % 2), .05 + ci * .024, .08 * (ci % 3 - 1)).box(ci % 2 ? card : cardIn, 0, 0, 0, .66, .56, .02).pop();
    b.box(K.mat('#f4f5f6', .6), 0, -bd / 2 - .0006, .2, .3, .001, .1).box(K.mat('#3d4636', .6), 0, -bd / 2 - .0012, .2, .2, .001, .03);
    b.pop();
    b.build(K.world);

    // ------------------------------------------------------------- robot fit: the case carrier (concept), no risers
    K.noTotes = true; k.hidePageTotes();
    (function carrier() {
      var g = new T.Group(), cb = new K.Batch(), alu = K.M.classMaterial(T, 'satin_aluminium', 0xC9CDD2), or = K.mat('#ff9500', .55), th = .008, x0 = .12, x1 = .40, yo = .275, yc = .045, lip = .014;
      [1, -1].forEach(function (s) {
        cb.box(alu, (x0 + x1) / 2, s * (yo + yc) / 2, PZ - th / 2, x1 - x0, yo - yc, th);
        cb.box(or, (x0 + x1) / 2, s * (yo - .002), PZ + lip / 2, x1 - x0, .004, lip).box(or, x0 + .002, s * (yo + yc) / 2, PZ + lip / 2, .004, yo - yc, lip);
        [[x0 + .03, .2], [x1 - .1, .2], [x0 + .03, yc + .03], [x1 - .1, yc + .03]].forEach(function (p) {  // on the flat top of the cover (chamfered beyond x 0.32 and y 0.22 m)
          cb.cyl(alu, p[0], s * p[1], (k.COVER + PZ - th) / 2, .011, PZ - th - k.COVER, 'z', 12); });
      });
      cb.box(alu, (.195 + x1) / 2, 0, PZ - th / 2, x1 - .195, 2 * yc, th);
      cb.build(g); K.robot.g.add(g);
    })();
    // the three cases that move, and the case the team stages in step 1
    // the damaged case stands 0.16 m deeper on the roll cage level than the case the robot takes, clear of that case's way out
    var BD = .16;
    var nc = caseItem('oats', {label: 'case, oats'}), bad = caseItem('oats', {damaged: true, label: 'damaged case'}), tray = caseItem('oats', {empty: true, label: 'empty tray'}), up = caseItem('tea');
    nc.at(3.75, 8.313 + CL / 2, ZC, PI / 2); bad.at(3.44, 8.313 + CL / 2 + BD, ZC, PI / 2 + .05); tray.at(slotW[0], slotW[1], TZ, 0);
    var slot = new K.Item(new T.Object3D(), {kind: 'slot', name: 'free space'}); slot.size = [CL, CW, CH]; slot.at(slotW[0], slotW[1], TZ, 0);

    // ------------------------------------------------------------- two-arm handling: one gripper on each side wall
    function hz(dz) { return ZT + (K.tl.lift.end() - .99) + (dz || 0); }
    function hnd(side, x, cy, dz) { var s = side === 'L' ? 1 : -1; return K.hand([x, cy + s * HW, hz(dz)], PB, 0, 1); }
    function both(x, cy, dz, o) { return K.dual(hnd('L', x, cy, dz), hnd('R', x, cy, dz), o || {v: .12}); }
    function ready(o) {  // travel pose: each hand over its own case position
      K.sync(['L', 'R']);
      K.armGoal('L', hnd('L', XC + .04, CYL, .1), o || {label: 'ready'}); K.armGoal('R', hnd('R', XC + .04, -CYL, .1), o || {label: 'ready'});
      K.sync(['L', 'R']);
    }
    function grasp(x, cy, far, label, d, pre) {  // d: hands raised by d against the shoulders (far reach)
      // pre: the hands first go on straight lines to a point at this x, at the height of the approach, and from there
      // straight to the place over the side walls, so that no finger swings through a neighbouring case
      var ax = far ? -.04 : .06;
      d = d || 0;
      K.sync(['L', 'R']);
      if (pre) { both(pre, cy, d + .07, {v: .16, label: 'in front of ' + label}); both(x + ax, cy, d + .07, {v: .14, label: 'over ' + label}); }
      else { K.armGoal('L', hnd('L', x + ax, cy, d + .07), {label: 'over ' + label}); K.armGoal('R', hnd('R', x + ax, cy, d + .07), {label: 'over ' + label}); }
      K.sync(['L', 'R']);
      K.grip('L', .03, .3, K.tl.c.L - .6); K.grip('R', .03, .3, K.tl.c.R - .6);
      both(x, cy, d, {v: .09, label: 'onto the side walls of ' + label});
      K.grip('L', .008, .35); K.grip('R', .008, .35); K.sync(['L', 'R']);
      return K.now();
    }
    function release(x, cy, far, d) {
      K.sync(['L', 'R']);
      K.grip('L', .03, .3); K.grip('R', .03, .3); K.sync(['L', 'R']);
      both(x + (far ? -.04 : .06), cy, (d || 0) + .07, {v: .14, label: 'off the side walls'});
    }
    function liftTo(sh) { K.sync(); K.lift(sh); K.sync(); }
    var LC = .99 + ZC - PZ, LS = .99 + TZ - PZ, LO = .99 + CH + .03, LB = .99 + .47 - PZ;  // lift: cage level, shelf level, over a case on the carrier, over the container front
    // Far reach. The cases on the carrier reach 33 mm past the front of the base. The robot therefore stops DS (shelf) and
    // DC (roll cage) further back than the base alone would need, so that these cases stay in front of the shelf board and
    // of the cage level. The hands then work FS or FC higher against the shoulders (the lift stands lower by the same
    // amount), which is what lets the arms reach that far. A case is pulled back to XS before it moves sideways: there its
    // front is out of the row of cases on the shelf and its rear end is still in front of the lift column.
    var DS = .06, DC = .02, FS = .08, FC = .06, XFS = XF + DS, XFC = XF + DC, XP = .46;  // XP: hands in front of the shelf, 6 cm before the fronts of the cases

    // ------------------------------------------------------------- timeline
    K.init({x: 5.75, y: 7.45, yaw: PI, hp: 2});  // waits 2.26 m (centre to centre) from where the team stages the last case, head camera level
    K.wait(['B'], 7.3);
    // step 3: find the case
    K.path([['l', 2.0]], .6);
    K.mark('atCage0');
    K.turn(-PI / 2, .7);
    K.mark('facedCage');
    K.head(K.now() - 2.5, 46, 1.5);
    K.sync(['Z'], K.marks.atCage0); K.lift(LC - FC);
    K.drive(.4035 - DC, .25);
    K.sync();
    K.mark('docked');
    K.wait(['B', 'Z', 'L', 'R'], 1.5);
    // step 4: bring it to the shelf. Both arms lift the case and set it on the left carrier position
    grasp(XFC, 0, true, 'the case', FC);
    K.mark('caseGrip');
    K.attach(nc, 'L', K.now() - .05);
    liftTo(LC - FC + .03);
    both(XS, 0, FC); both(XS, CYL, FC); both(XC, CYL, FC, {v: .1});
    liftTo(.99);
    both(XC, CYL, 0, {v: .08, label: 'down onto the carrier'});
    K.attach(nc, 'base', K.now(), {p: [XC - GX + CL / 2, CYL, PZ], yaw: 0});
    release(XC, CYL, false); ready();
    K.sync();
    K.mark('caseOn');
    K.head(K.now(), 14, 1.2);
    K.drive(-(.4035 - DC), .3);
    K.turn(-PI, .7);
    K.path([['l', 7.45 - YT]], .8);
    K.mark('atShelf0');
    K.turn(PI / 2, .7);
    K.mark('facedShelf');
    K.head(K.now() - 2, 58, 1.5);
    K.sync(['Z'], K.marks.atShelf0 - 5); K.lift(LS - FS);
    K.drive(.3035 - DS, .25);
    K.sync();
    K.mark('atShelf');
    K.wait(['B', 'Z', 'L', 'R'], 1.0);
    // step 5: prepare the shelf. Both arms pull the empty tray out and set it on the right carrier position
    grasp(XFS, 0, true, 'the empty tray', FS, XP);
    K.mark('trayGrip');
    K.attach(tray, 'L', K.now() - .05);
    liftTo(LO - FS);
    both(XS, 0, FS); both(XS, -CYL, FS); both(XC, -CYL, FS, {v: .1});
    liftTo(.99);
    both(XC, -CYL, 0, {v: .08, label: 'down onto the carrier'});
    K.attach(tray, 'base', K.now(), {p: [XC - GX + CL / 2, -CYL, PZ], yaw: 0});
    release(XC, -CYL, false);
    K.mark('trayOn');
    // step 6: place the case. Both arms grip the new case (the right gripper works through the centre channel), the lift raises it
    grasp(XC, CYL, false, 'the new case', 0, XC + .06);
    K.mark('caseGrip2');
    K.attach(nc, 'L', K.now() - .05);
    both(XC, CYL, FS, {v: .08, label: 'up from the carrier'});
    liftTo(LO - FS);
    K.mark('caseUp');
    both(XS, CYL, FS, {v: .1}); both(XS, 0, FS); both(XFS, 0, FS, {v: .1});
    K.mark('caseIn');
    liftTo(LS - FS);
    K.attach(nc, 'world', K.now(), {p: slotW, yaw: 0});
    K.mark('casePlaced');
    release(XFS, 0, true, FS); both(XP, 0, FS + .07, {v: .16, label: 'back out of the shelf'}); ready();
    K.sync();
    K.mark('handsOff');
    // step 7: verify. The robot backs off a little so that the head camera sees the whole position
    K.drive(-(.2 - DS), .2);
    K.head(K.now() - 1.5, 42, 1.2);
    K.sync();
    K.wait(['B', 'Z', 'L', 'R'], 5);
    K.mark('verified');
    // step 8: clear and hand over. The empty tray goes to the collection container
    K.head(K.now(), 14, 1.2);
    K.sync(['Z'], K.now()); K.lift(.99);
    K.drive(-.1035, .3);
    K.turn(PI / 2, .7);
    K.mark('leaveShelf', K.marks.verified);
    K.path([['l', 6.75 - YT], ['a', .55, -PI / 2], ['l', BINX - 4.85], ['a', .55, PI / 2], ['l', BINF - .01 - .4265 - 7.85]], .7);
    K.sync();
    K.mark('atBin');
    K.head(K.now() - 2, 56, 1.5);
    grasp(XC, -CYL, false, 'the empty tray');
    K.attach(tray, 'L', K.now() - .05);
    liftTo(LB);
    both(XS, -CYL, 0, {v: .1}); both(XS, 0, 0); both(XF, 0, 0);
    K.mark('overBin');
    K.grip('L', .03, .25); K.grip('R', .03, .25); K.sync(['L', 'R']);
    var td = K.now();
    K.attach(tray, 'world', td);
    K.moveItem(tray, td, td + .3, {p: [BINX + .02, BINF + .008 + .02 + CL / 2 + .03, .2], yaw: PI / 2 + .1}, {ease: function (u) { return u * u; }});
    K.mark('dropped', td + .3);
    K.wait(['L', 'R'], .7);
    both(XF - .04, 0, .07, {v: .1, label: 'back from the container'}); ready();
    liftTo(.99);
    K.stow('L'); K.stow('R'); K.sync(['L', 'R']);
    K.mark('end');
    K.sync();
    K.head(K.now(), 14, 1.2);
    K.drive(-.5, .3);
    K.turn(PI / 2, .7);
    K.mark('turnedHome');
    K.path([['l', BINX - 3.75]], .6);
    K.mark('home');
    K.wait(['B'], 14);

    // ------------------------------------------------------------- the team: staging in step 1, the damaged case in step 8
    var m = K.marks, staff = k.figure({x: 2.55, y: 7.5, yaw: 0, top: '#5f6f80', vest: '#e4e7ea'});
    up.on(staff.hand, .02, 0, -.11, 0);
    staff.key('carry', -1e3, .1, 1); staff.key('hz', -1e3, .1, 1.1, 1.1); staff.key('hx', -1e3, .1, .34, .34);
    var ts = staff.go(.2, 2.95, 7.55, null, .8);  // clear of the pallet corner
    ts = staff.go(ts, 3.49, 7.78, null, .8);
    ts = staff.turn(ts, PI / 2, .5);
    staff.key('hx', ts, .7, .66); staff.key('hz', ts, .7, ZU + .13);
    K.attach(up, 'world', ts + .9, {p: [3.49, 8.313 + CL / 2 + .11, ZU], yaw: PI / 2}, {quiet: true, settle: .25});
    staff.key('hx', ts + 1.2, .6, .36); staff.key('hz', ts + 1.2, .6, 1.0); staff.key('carry', ts + 1.4, .6, 0);
    ts = staff.go(ts + 1.9, 2.95, 7.5, null, .9);  // round the pallet to the back room door, not across it
    ts = staff.go(ts, 1.15, 7.45, null, .9);
    ts = staff.go(ts, .95, 8.5, null, .9);
    ts = staff.turn(ts, -.5, .8);
    K.mark('staged', ts);
    // step 8: the damaged case goes to the team
    var tx = m.atBin + .8;
    ts = staff.go(tx, 1.15, 7.45, null, .9);
    ts = staff.go(ts, 2.95, 7.5, null, .9);
    ts = staff.go(ts, 3.44, 7.74 + BD - .01, null, .9);
    ts = staff.turn(ts, PI / 2, .5);
    staff.key('carry', ts, .6, 1); staff.key('hx', ts, .8, .64); staff.key('hz', ts, .8, ZC + .15);
    K.attach(bad, staff.hand, ts + 1.0, {p: [.1, 0, -.13], yaw: 0}, {quiet: true, settle: .3});
    staff.key('hx', ts + 1.2, .7, .36); staff.key('hz', ts + 1.2, .7, 1.0);
    K.mark('handedOver', ts + 1.2);
    ts = staff.turn(ts + 1.8, -PI / 4, .6);  // turns away from the roll cage with the case, then takes it to the back room door
    ts = staff.turn(Math.max(ts + 4, m.overBin - 1.5), PI, .6);  // after the cut to the head camera
    ts = staff.go(ts, 2.95, 7.5, null, .8);
    ts = staff.go(ts, 1.15, 7.45, null, .8);
    staff.go(ts, .95, 8.5, null, .8);

    // ------------------------------------------------------------- shots
    var rb = function (t) { var p = K.baseAt(t); return [p.x, p.y, .28]; }, cr = function (t) { return K.toWorld([.3, 0, PZ + .02], K.baseAt(t)); };
    // a shot from t0 to t1 in about o.dur seconds: the speed factor is rounded to one decimal (the caption shows it), the duration follows
    function fit(o) { o.speed = Math.max(1, Math.round((o.t1 - o.t0) / o.dur * 10) / 10); o.dur = Math.round((o.t1 - o.t0) / o.speed * 24) / 24; return K.shot(o); }
    K.shot({name: 'title card', dur: 2, card: K.cards.title('Your store, ready before opening.', 'Shelf-ready case exchange.'), capSpeed: 1});
    function fitN(o, frames) { o.dur = frames / 24; o.speed = (o.t1 - o.t0) / o.dur; return K.shot(o); }  // a given number of frames (review fixes: a cut moves, later frames keep their place)
    // steps 1 and 2 are one establishing move without a cut (two entries because the speed factor changes; the caption follows)
    var est = K.camMove([6.3, 5.0, 3.0, 4.3, 7.9, .7, 56], [6.15, 5.4, 2.9, 4.2, 7.9, .7, 56]);
    var s1 = K.shot({name: '1 Receive and prepare: the team finishes staging and steps away (establishing)', dur: 3, t0: .3, speed: 2.5, inset: true, cam: function (u) { return est(u / 2); }});
    var s2 = K.shot({name: '2 Create the task list: your systems; the establishing move continues without a cut, the robot drives to the roll cage', dur: 3, t0: 7.8, speed: 1, inset: true, cam: function (u) { return est(.5 + u / 2); }});
    var s3 = fitN({name: '3 Find the case: the robot turns to face the roll cage', t0: 10.8, t1: m.docked + 1.2, inset: true, cam: K.camMove([5.75, 6.25, 2.6, 4.05, 7.75, .8, 50], [5.55, 6.35, 2.45, 3.75, 8.0, .9, 50])}, 110);
    var s4 = fit({name: '4 Bring it to the shelf: both arms set the case on the left carrier position (close)', dur: 6, t0: m.docked + 1.2, t1: m.caseOn + .5, inset: true,
      cam: K.camMove([1.9, 7.3, 2.9, 3.7, 8.0, .8, 42], [2.05, 7.45, 2.75, 3.7, 8.0, .8, 42])});
    var s4b = fit({name: 'tracking: turn, drive to the product zone, turn to face the shelf; head and base cameras in view', dur: 4.5, t0: m.caseOn + .5, t1: m.atShelf, inset: true,
      cam: K.camTrack([.15, -3.1, 1.9, 0, 0, .75, 44], [-.35, -2.3, 1.45, .05, 0, .8, 44])});
    var s5 = fit({name: '5 Prepare the shelf: both arms pull the empty tray onto the right carrier position; the camera moves from the side to above and behind the robot', dur: 6, t0: m.atShelf, t1: m.trayOn, inset: true,
      cam: function (u) { var e = K.smooth(Math.min(1, Math.max(0, (u - .15) / .6))), l = function (a, b) { return a + (b - a) * e; }, az = l(62, 23) * PI / 180, el = l(44, 56) * PI / 180, r = l(2.3, 2.38), h = r * Math.cos(el);
        return [4.05 - h * Math.cos(az), 4.6 - h * Math.sin(az), 1.0 + r * Math.sin(el), l(4.2, 4.09), 4.6, l(.9, .97), l(44, 36.5)]; }});  // slow quarter orbit from the side to above and behind: the reach is seen from the side, then both arms and both grippers on the tray
    var s6 = fit({name: '6 Place the case: one gripper through the centre channel, the lift raises the case and sets it into the position', dur: 7, t0: m.trayOn, t1: m.casePlaced + 1.5, inset: true,
      cam: K.camMove([3.0, 6.1, 1.95, 4.3, 4.65, .95, 44], [3.15, 5.85, 1.8, 4.3, 4.65, .95, 44])});
    var s7 = K.shot({name: '7 Verify: product, quantity and position', dur: 3.5, t0: m.handsOff - 1, speed: 2, inset: true, cam: K.camMove([3.05, 2.95, 1.75, 4.3, 4.6, .75, 44], [3.15, 3.1, 1.7, 4.3, 4.6, .75, 44])});
    // step 8 starts in the same camera move, without a cut: the camera of the verify shot rises and follows the robot as it turns back and drives on
    var s8 = fitN({name: '8 Clear and hand over: the robot turns back and drives on with the empty tray; the verify camera follows without a cut', t0: m.handsOff + 6, t1: m.atBin - 4.6, inset: true,
      cam: function (u, t) { var p = K.baseAt(t), e = K.smooth(u), l = function (a, b) { return a + (b - a) * e; }; return [l(3.15, 3.6), l(3.1, 3.5), l(1.7, 2.35), l(4.3, p.x + .1), l(4.6, p.y + .25), l(.75, .8), l(44, 34)]; }}, 69);
    var s8b = fitN({name: 'the robot stops at the collection container; both arms lift the tray over it; the damaged case is handed to the team', t0: m.atBin - 4.6, t1: m.overBin - 2.5, inset: true,
      cam: K.camMove([7.4, 5.6, 3.0, 4.3, 7.47, .95, 45], [7.25, 5.75, 2.9, 4.3, 7.47, .95, 45])}, 137);
    var s8c = fit({name: 'head camera: both arms drop the tray into the collection container', dur: 2.5, t0: m.overBin - 2.5, t1: m.dropped + 2.4, cam: K.camHead()});
    var s9 = K.shot({name: 'final wide: the shelf is complete; the robot returns to the head of the aisle', dur: 3.5, t0: m.turnedHome + 1, speed: 1.4, inset: true, cam: K.camMove([3.2, 2.2, 1.7, 4.6, 6.0, .8, 46], [3.2, 2.7, 1.65, 4.6, 6.0, .8, 46], K.smooth)});
    if (K.CARDS !== 'noroadmap') K.shot({name: 'roadmap card', dur: 4, card: K.cards.roadmap(), capSpeed: 1});

    // ------------------------------------------------------------- on-screen texts
    var e8 = s8c.v0 + s8c.dur;
    K.clock(s1.v0, s9.v0, '05:10', 'Before opening'); K.clock(s9.v0, s9.v0 + s9.dur, '05:40', 'Before opening');
    K.step(s1.v0, s2.v0, 1, 'Receive and prepare', 'your team');
    K.step(s2.v0, s3.v0, 2, 'Create the task list', 'your systems');
    K.step(s3.v0, s4.v0, 3, 'Find the case');
    K.step(s4.v0, s5.v0, 4, 'Bring it to the shelf');
    K.step(s5.v0, s6.v0, 5, 'Prepare the shelf');
    K.step(s6.v0, s7.v0, 6, 'Place the case');
    K.step(s7.v0, s8.v0, 7, 'Verify');
    K.step(s8.v0, e8, 8, 'Clear and hand over');
    K.panel(s2.v0 - .15, s3.v0 - .05, 'Task list', [
      {text: 'Aisle 1, bay 2: replace case, oats', hi: true, tag: 'next'},
      {text: 'Aisle 1, bay 3: replace case, tea', dim: true},
      {text: 'Aisle 2, bay 1: replace case, rice', dim: true},
      {text: 'Aisle 2, bay 4: replace case, cocoa', dim: true}], {w: 640, y: 540});
    K.note(s4.v0 + .4, 3, 'Case carrier for two cases: concept.', function (t) { return K.toWorld([.26, .275, PZ + .005], K.baseAt(t)); }, -480, 30);  // points at the outer lip of the plate, clear of the case that arrives from the roll cage
    K.note(s4b.v0 + s4b.dur - 3.05, 3, 'Differential drive today.\nFour-wheel steering is in development.', rb, -640, -120);
    K.lower(s4.v0 + 2.4, 3.4, 'Replace the case, not every single product.');
    K.lower(s6.v0 + .4, 4.2, 'Prepared light cases first. Two-arm handling towards 10 to 12 kg is an engineering target.');
    K.lower(s8b.v0 + 1.3, 3.5, 'We measure the complete process, not just the robot\'s speed.');
    K.event(s8b.v0 + 2.6, 3.1, '1 open exception: damaged case, handed to the team');  // starts when the head of the staff figure has passed the place of the box
    // head camera view: phase chip, detection frames, ticks
    K.phase(s1.v0, K.vt(s3, m.facedCage), 'Perceive'); K.phase(K.vt(s3, m.facedCage), s4.v0, 'Decide'); K.phase(s4.v0, K.vt(s4b, m.atShelf0), 'Act');
    K.phase(K.vt(s4b, m.atShelf0), s5.v0, 'Perceive'); K.phase(s5.v0, s7.v0, 'Act'); K.phase(s7.v0, s8.v0, 'Verify'); K.phase(s8.v0, K.vt(s8c, m.dropped + 1.5), 'Act'); K.phase(K.vt(s8c, m.dropped + 1.5), s9.v0 + s9.dur, 'Verify');
    K.detect(K.vt(s3, m.facedCage - 1), K.vt(s4, m.caseGrip), nc, 'case: oats');
    K.detect(K.vt(s3, m.facedCage - .5), K.vt(s4, m.caseGrip), bad, 'damaged', '#ff5b5b');
    K.detect(K.vt(s4b, m.facedShelf), Math.max(K.vt(s5, m.trayGrip), K.vt(s4b, m.facedShelf) + 3.1), tray, 'empty tray');
    K.detect(K.vt(s5, m.trayGrip + 14), s6.v0 + 1.5, slot, 'free space');
    K.tick(K.vt(s5, m.trayGrip + 16), s6.v0 + 1.5, 'Free space: checked');
    K.detect(s7.v0 + .5, s7.v0 + s7.dur, nc, 'case: oats');
    K.tick(s7.v0 + .9, s7.v0 + s7.dur, 'Product: oats'); K.tick(s7.v0 + 1.5, s7.v0 + s7.dur, 'Quantity: 6'); K.tick(s7.v0 + 2.1, s7.v0 + s7.dur, 'Position: correct');
    K.tick(K.vt(s8c, m.dropped + 1.5), s9.v0 + s9.dur, 'Empty tray: cleared');
    K.B = {s: [s1, s2, s3, s4, s4b, s5, s6, s7, s8, s8b, s8c, s9], nc: nc, tray: tray, bad: bad, staff: staff, cases: fixed, dims: {PZ: PZ, CL: CL, CW: CW, CH: CH, CT: CT, XC: XC, X0: XC - GX, X1: XC - GX + CL, XF: XF, XFS: XFS, XFC: XFC, pitch: PB, channel: 2 * (CYL - CW / 2)}};
    void R1; void R3; void R4; void R5; void R0;
  };
})();

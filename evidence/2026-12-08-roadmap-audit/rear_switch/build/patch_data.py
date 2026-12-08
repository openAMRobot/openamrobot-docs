# Data edits for the rear-panel on/off switch (8 Dec 2026). Each replacement asserts its count.
import json, sys, math
R = sys.argv[1]; M = R + '/docs/assets/roadmap/model'
def rw(path, fn, **kw):
    raw = open(path, 'rb').read(); new = fn(raw)
    assert new != raw, path
    open(path, 'wb').write(new)
def rep(raw, a, b, n=1):
    a, b = a.encode('utf-8'), b.encode('utf-8')
    assert raw.count(a) == n, (a[:80], raw.count(a)); return raw.replace(a, b)
Y, Z = 0.0, 0.1671
NAME = 'On/off switch on the rear panel: lockable battery disconnect QS1'
PURPOSE = ('On/off switch of the robot on the rear panel: the lockable battery disconnect QS1 of BOM 7.17-F (row PWR-004, Blue Sea BS-6004B, 300 A, '
           'key lock in OFF). Drawn at the horizontal centre of the rear panel, 167.1 mm above the floor, knob and key outside '
           '(owner statement of 8 Dec 2026). The CAD of 6 Dec 2026 shows the switch body, its 57 mm panel opening and its four screws 26.0 mm '
           'to the left of the centre line; the rear panel and the rear insert are drawn here with that seat on the centre line.')
SOURCE = ('simplified envelope with the outer dimensions of the switch body in the full-robot CAD of 6 Dec 2026: 68 x 68 mm body behind the rear '
          'insert, 51 mm collar through the insert and the panel, 49 mm knob with its grip 24 mm proud of the panel; supplier geometry is not '
          'published: 76x68x68 mm')
POS = ('owner statement of 8 Dec 2026: horizontal centre of the rear panel; height (167.1 mm above the floor) and depth from the switch body of '
       'the full-robot CAD of 6 Dec 2026, which has it 26.0 mm to the left of the centre line; stud positions on the back not confirmed')
PRIMS = [
    {"t": "box", "s": [0.041, 0.068, 0.068], "p": [-0.3585, Y, Z], "c": "#3b3f46", "n": "switch_body"},
    {"t": "cyl", "r": 0.0255, "h": 0.013, "p": [-0.3845, Y, Z], "ax": "x", "c": "#2b2e33", "n": "switch_collar"},
    {"t": "cyl", "r": 0.0245, "h": 0.013, "p": [-0.3975, Y, Z], "ax": "x", "c": "#23262b", "n": "switch_knob"},
    {"t": "box", "s": [0.011, 0.047, 0.02], "p": [-0.4085, Y, Z], "c": "#8a9099", "n": "switch_grip"},
]
P02 = [[-0.156, -0.07, 0.183], [-0.216, -0.07, 0.183], [-0.272, -0.014, 0.183], [-0.338, -0.014, 0.183]]
T004 = [-0.297, -0.014, 0.183]
def length(p): return sum(math.dist(p[i], p[i + 1]) for i in range(len(p) - 1))
L = length(P02)
# ---- placement.json
def placement(raw):
    d = json.loads(raw.decode('utf-8'))
    c = [c for c in d['components'] if c['id'] == 'rz_disc'][0]
    assert c['class'] == 'provisional'
    c.update(name=NAME, purpose=PURPOSE, source=SOURCE, position_source=POS)
    c['class'] = 'envelope'; c['geometry'] = 'envelope'
    c.pop('provisional_label')
    d['geometry']['rz_disc'] = {"group": "base", "prims": PRIMS}
    t = [q for q in d['geometry']['harness_bat_base']['prims'] if q.get('cid') == 'CBL-P02']; assert len(t) == 1
    assert t[0]['pts'] == [[-0.156, -0.07, 0.183], [-0.306, -0.07, 0.183]]; t[0]['pts'] = P02
    f = d['geometry']['harness_fittings_base']['prims']
    i = [k for k, q in enumerate(f) if q.get('n') == 'T004']; assert len(i) == 1; i = i[0]
    assert f[i]['p'] == [-0.281, -0.07, 0.183] and f[i + 1]['t'] == 'cyl' and f[i + 1]['p'] == [-0.2818, -0.0713, 0.2077]
    f[i]['p'] = T004; f[i + 1]['p'] = [round(T004[0] - 0.0008, 4), round(T004[1] - 0.0013, 4), 0.2077]
    assert 'Edited by hand on 8 Dec 2026' not in d['about']
    d['about'] += ' Edited by hand on 8 Dec 2026 (on/off switch rz_disc on the rear panel centre line, owner statement of 8 Dec 2026; CBL-P02 ends at its new place; build.py not rerun).'
    return json.dumps(d, ensure_ascii=False).encode('utf-8')
rw(M + '/placement.json', placement)
# ---- harness_routes.json
def harness(raw):
    d = json.loads(raw.decode('utf-8'))
    c = [c for c in d['cables'] if c['id'] == 'CBL-P02']; assert len(c) == 1; s = c[0]['sections']; assert len(s) == 1
    assert s[0]['pts'] == [[-0.156, -0.07, 0.183], [-0.306, -0.07, 0.183]]
    s[0]['pts'] = P02; s[0]['t45'] = [1]; s[0].pop('support')
    s[0]['edited'] = '8 Dec 2026, by hand: ends at the on/off switch on the rear panel centre line (owner statement of 8 Dec 2026); support distances not recomputed'
    assert d['base_routes_raw']['CBL-P02'] == [[-0.156, -0.07, 0.183], [-0.306, -0.07, 0.183]]; d['base_routes_raw']['CBL-P02'] = P02
    t = [t for t in d['ties'] if t['id'] == 'T004']; assert len(t) == 1 and t[0]['p'] == [-0.281, -0.07, 0.183]; t[0]['p'] = T004
    assert 'Edited by hand on 8 Dec 2026' not in d['about']
    d['about'] += ' Edited by hand on 8 Dec 2026: CBL-P02 and tie T004 follow the on/off switch (rz_disc) to the rear panel centre line; harness.py not rerun.'
    return json.dumps(d, ensure_ascii=False).encode('utf-8')
rw(M + '/harness_routes.json', harness)
# ---- cable_list.csv (CRLF kept: byte replacement inside the one row)
import sys as _s
_s.path.insert(0, R + '/scripts')
def cable(raw):
    a = raw.index(b'CBL-P02,'); b = raw.index(b'\r\n', a); row = raw[a:b]
    old = b'between the trays > rear zone,0.15,0.165,60,straight,'
    assert row.count(old) == 1
    rad = 95.6
    new = ('between the trays > rear zone,%.3f,%.3f,60,%.1f,' % (L, L * 1.1, rad)).encode()
    row2 = row.replace(old, new)
    assert row2.count(b',0.043,rz_f0,rz_disc,') == 1; row2 = row2.replace(b',0.043,rz_f0,rz_disc,', (',%.3f,rz_f0,rz_disc,' % (0.043 / 0.165 * L * 1.1)).encode())
    assert row2.count(b'"[-0.306, -0.07, 0.183]"') == 1; row2 = row2.replace(b'"[-0.306, -0.07, 0.183]"', b'"[-0.338, -0.014, 0.183]"')
    return raw[:a] + row2 + raw[b:]
rw(M + '/cable_list.csv', cable)
print('CBL-P02 length', round(L, 4), 'with margin', round(L * 1.1, 4))
# ---- bom_coverage.csv row PWR-004
OLDSRC = '"67 mm face, 64 mm behind the panel (owner report rev 2, verify): 64x67x67 mm","rear power owner report rev 2 (rear_power.py): through the rear panel at y -56, key outside, both M10 studs facing into the robot (S1 from F0 at z 183, S2 to BUS+ at z 202)"'
rw(M + '/bom_coverage.csv', lambda raw: rep(rep(raw, OLDSRC, '"%s","%s"' % (SOURCE, POS)), ',Power,y,provisional,"simplified envelope', ',Power,y,envelope,"simplified envelope'))
# ---- generator inputs kept in step (build.py is not rerun)
OLDP = 'name: Lockable battery disconnect QS1 BS-6004B, bom: PWR-004, part: Blue Sea BS-6004B, dims: [64, 67, 67], pos: [-0.338, -0.056, 0.1915], cls: provisional, domain: BAT, mass: 0.35, geom: "67 mm face, 64 mm behind the panel (owner report rev 2, verify)", pos_src: "rear power owner report rev 2 (rear_power.py): through the rear panel at y -56, key outside, both M10 studs facing into the robot (S1 from F0 at z 183, S2 to BUS+ at z 202)"}'
NEWP = 'name: "%s", bom: PWR-004, part: Blue Sea BS-6004B, dims: [76, 68, 68], pos: [-0.376, 0.0, 0.1671], cls: envelope, domain: BAT, mass: 0.35, geom: "%s", pos_src: "%s"}  # 8 Dec 2026: on the rear panel centre line (owner statement); placement.json was edited by hand to match, with a four-primitive envelope' % (NAME, SOURCE[:-len(": 76x68x68 mm")], POS)
rw(R + '/scripts/roadmap_model/parts.yaml', lambda raw: rep(raw, OLDP, NEWP))
rw(R + '/scripts/roadmap_model/link_map.yaml', lambda raw: rep(raw, 'rz_disc: {attach: base_link, offset_m: [-0.338, -0.056, 0.0935]}', 'rz_disc: {attach: base_link, offset_m: [-0.376, 0.0, 0.0691]}'))
rw(M + '/parity_report.csv', lambda raw: rep(raw, '"offset [-0.338, -0.056, 0.0935] m in base_link"', '"offset [-0.376, 0.0, 0.0691] m in base_link"'))
OLDM = "          component: rz_disc\n          mass_kg: 0.29\n          com_m:\n          - -0.338\n          - -0.056\n          - 0.1915\n          size_m:\n          - 0.064\n          - 0.067\n          - 0.067\n"
NEWM = "          component: rz_disc\n          mass_kg: 0.29\n          com_m:\n          - -0.376\n          - 0.0\n          - 0.1671\n          size_m:\n          - 0.076\n          - 0.068\n          - 0.068\n"
def mass(raw):
    crlf = b'\r\n' in raw
    o, n = (OLDM.replace('\n', '\r\n'), NEWM.replace('\n', '\r\n')) if crlf else (OLDM, NEWM)
    return rep(raw, o, n)
rw(M + '/mass_export.yaml', mass)
print('ok')

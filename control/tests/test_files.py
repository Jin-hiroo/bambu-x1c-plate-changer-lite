"""The file check: what is let through, what is refused, and that exactly the checked bytes are sent."""
import json, pytest
from kit import *
def test_file_is_copied_unchanged_and_bound_to_its_checksum(tmp_path):
    a = file3mf(tmp_path / 'a.gcode.3mf'); b = str(tmp_path / 'b.gcode.3mf'); m, d = G.take(a, b); assert open(a, 'rb').read() == open(b, 'rb').read() and m['x'] == [40, 140] and m['height'] == 20 and m['rest'] == 118
    name, raw = G.snapshot(b, d); assert name == 'Metadata/plate_1.gcode' and raw == open(a, 'rb').read()
    with open(b, 'ab') as f: f.write(b' ')
    with pytest.raises(Halt, match='changed'): G.snapshot(b, d)
    with pytest.raises(Halt, match='cannot be read'): G.snapshot(str(tmp_path / 'none'), d)
def test_what_was_checked_is_what_is_sent(tmp_path):
    """The owner's file changes after "add", and the queue's own copy is read only once before the upload."""
    w, q, r = make(tmp_path, 1); sent = []; up = w.upload; w.upload = lambda n, raw: (sent.append(raw), up(n, raw)); raw = open(tmp_path / 'p0.gcode.3mf', 'rb').read(); open(tmp_path / 'p0.gcode.3mf', 'wb').write(b'other'); assert r.run() == DONE and sent == [raw]
ALONE = dict(orca_pla_20mm=(20, 35, [0], 145, 118, ''), orca_petg_100mm_our_end=(100, 70, [0], 173, 171, ''), orca_petg_100mm_bambu_end=(100, 70, [0], 200, 198, 'down to Z200, allowed 173. Give the slicer our end code'), orca_by_object=(None, 35, [0], None, None, '"by object", allowed is only "by layer"'), orca_two_colours=(None, 35, [0, 1], None, None, 'needs 2 filaments, and no AMS'))
@pytest.mark.parametrize('name', ALONE)
def test_files_from_the_real_slicer(name):
    """Written by OrcaSlicer 2.5.4 with Bambu's own X1C profile."""
    h, b, t, deep, rest, why = ALONE[name]; m, p = G.problems(G.read_plate(H + '/real/%s.gcode.3mf' % name)[1]); assert (m['bed'], m['tools']) == (b, t) and h in (None, m['height']) and deep in (None, m['deep']) and rest in (None, m['rest']) and (p == [] if not why else why in '; '.join(p)), (m, p)
def test_two_colours_with_an_ams():
    m, p = G.problems(G.read_plate(H + '/real/orca_two_colours.gcode.3mf')[1], dict(G.LIMITS, slots=2)); assert p == [], p
def test_our_end_code_differs_only_in_the_depth_of_the_bed():
    a, b = (G.bare(open(f, encoding='utf8').read()) for f in (G.PROFILES + '/x1c_2025-10-31.end.gcode', G.OUR_END)); i = a.index('{if (max_layer_z + 100.0) < 250}'); assert a[i + 3:i + 7] == ['{else}', 'G1 Z250 F600', 'G1 Z248', '{endif}']
    assert b == a[:i] + ['{if (max_layer_z + 100.0) < 173}'] + a[i + 1:i + 4] + ['{if (max_layer_z + 10.0) < 173}', 'G1 Z173 F600', 'G1 Z171', '{else}', 'G1 Z250 F600', 'G1 Z248', '{endif}', '{endif}'] + a[i + 7:]
@pytest.mark.parametrize('z', [30, 72, 74, 160, 162, 164, 172, 180, 200, 240, 250])
def test_our_end_code_never_lifts_a_print_into_the_head(z):
    """The code stays in the slicer's profile, also for prints that never see the queue."""
    d, r = G.way(G.bare(end(z, True)), z); assert r >= z - 2.1 and d >= z and (z >= 163 or d <= 173)
@pytest.mark.parametrize('ours', [True, False])
@pytest.mark.parametrize('z', [.2, 20, 99.8, 100, 100.2, 160])
def test_both_end_codes_at_every_height(z, ours):
    m, p = G.problems(sliced(z=z, ours=ours)); assert p == [] or not ours and 'end_x1c_lite' in p[0] and m['deep'] > 173; assert not ours or m['deep'] <= 173 and m['rest'] <= 171, (m, p)
INNER = [('G1 Z200\n', 'down to Z200'), ('G91\nG1 Z190\nG90\n', 'down to Z'), ('G380 S2 Z250 F1200\n', 'G380'), ('G91\nG380 S2 Z22 F1200\nG90\n', 'G380'), ('G92 Z0\n', 'coordinates'), ('G92 X0 Y0\n', 'coordinates'), ('G92\n', 'coordinates'), ('G28\n', 'G28'), ('G28 Z\n', 'G28'), ('G29\n', 'G29'), ('M84\n', 'M84'), ('M18\n', 'M18'), ('M211 S0\n', 'M211'), ('M206 Z-5\n', 'M206'), ('M290 Z9\n', 'M290'), ('G53 G1 Z240\n', 'G53'),
    ('G0Z200\n', 'G0Z200'), ('g1 z200\n', 'g1 z200'), ('N5 G1 Z200\n', 'N5'), ('G1 Z2e2\n', 'followed'), ('G01 Z200\n', 'G01'), ('G1 Z 200\n', 'followed'), ('G1 X300\n', 'leaves the plate'), ('G91\nG1 Y200\nG90\n', 'leaves the plate'), ('G1 Z260\n', 'leaves the plate'), ('M1006 S1\n', 'M1006'), ('M190 S100\n', 'heated to 100'), ('G2 X100 Y100 I300 J0 E1\n', 'leaves the plate'), ('G1 X100 Y251 E1\n', 'Y 40.00 to 251.00'), ('G1 X247 Y100 E1\n', 'X 40.00 to 247.00')]
@pytest.mark.parametrize('extra,why', INNER)
def test_a_line_in_the_middle_that_moves_the_bed_too_low_or_cannot_be_followed(extra, why):
    try: o = '; '.join(G.problems(sliced(extra=extra))[1])
    except ValueError as e: o = str(e)
    assert why in o, o
EDGE = [('start', 'G28 X\n', ''), ('start', 'M975 S1\n', 'M975 S1\nG1 Z200\n'), ('start', 'G29.2 S0', 'G29.2 S1'), ('end', 'M17 S\n', 'M17 S\nG1 Z240 F900\n'), ('end', 'G1 Z120 F600', 'G1 Z218 F600'), ('end', 'G1 X65 Y245 F12000', 'G1 X65 Y45 F12000'), ('end', 'G1 E-0.8 F1800', 'G1 E-0.8 F1800\nG28')]
@pytest.mark.parametrize('n', range(len(EDGE)))
def test_a_changed_line_in_start_or_end_code_is_refused(n):
    part, a, b = EDGE[n]; assert a in REAL, 'the test looks for a line that is not there'; i = REAL.rfind(a) if part == 'end' else REAL.find(a)
    with pytest.raises(ValueError, match='unknown %s code|does not fit' % part): G.problems(REAL[:i] + b + REAL[i + len(a):])
@pytest.mark.parametrize('kw,word', [(dict(y=(2, 100)), 'Y 2.0'), (dict(y=(4.96, 100)), 'Y 4.96'), (dict(y=(20, 250.2)), 'Y 20'), (dict(x=(9, 100)), 'X 9.0'), (dict(x=(20, 246.3)), 'X 20'), (dict(z=160.2), '160.20 mm'), (dict(model='Bambu Lab X1'), 'X1 Carbon'), (dict(model='Bambu Lab P1S'), 'P1S'), (dict(nozzle='0.6'), '0.6'), (dict(nozzle='0.4,0.6'), '0.6'), (dict(e=9e4), 'weighs'), (dict(e=84e3), 'weighs'),
    (dict(order='by object'), 'by layer'), (dict(order=''), 'by layer'), (dict(kind='ABS'), 'ABS'), (dict(kind='PLA-CF'), 'PLA-CF'), (dict(kind=''), 'material'), (dict(extra='T0\nT1\n', kind='PLA;PC'), 'PC'), (dict(extra='T0\nT1\n', kind='PLA;PLA'), 'needs 2 filaments'), (dict(start='G28\nG1 X10 Y0 E9'), 'unknown start code'), (dict(start=''), 'unknown start code'),
    (dict(tail=end(20) + '\nG28\n'), 'unknown end code'), (dict(tail='M18\n'), 'unknown end code'), (dict(tail=end(10)), 'does not fit'), (dict(z=100., tail=end(20)), 'does not fit')])
def test_refused_files(tmp_path, kw, word):
    with pytest.raises(ValueError, match=word): G.take(file3mf(tmp_path / 'a.3mf', sliced(ours=True, **kw)), str(tmp_path / 'b.3mf'))
    assert os.listdir(tmp_path) == ['a.3mf']
@pytest.mark.parametrize('kind', G.TYPES)
def test_allowed_materials(kind): assert G.problems(sliced(kind=kind))[1] == []
def test_not_exactly_one_plate(tmp_path):
    p = tmp_path / 'two.3mf'
    for n in (0, 2):
        with zipfile.ZipFile(p, 'w') as z: [z.writestr('Metadata/plate_%d.gcode' % (i + 1), sliced()) for i in range(n)]
        with pytest.raises(ValueError, match='exactly one'): G.read_plate(str(p))
    p.write_bytes(b'PK rubbish')
    with pytest.raises(ValueError, match='damaged'): G.read_plate(str(p))
def test_the_beds_way():
    W = lambda t, z=100.: G.way(t.split('\n'), z)
    assert W('G1 Z50') == (100, 50) and W('G91\nG1 Z90\nG1 Z-20') == (190, 170) and W('G1 Z180\nG28') == (180, 0) and W('G91\nG380 S3 Z-20 F9\nG1 Z5') == (105, 105) and W('G91\nG380 S2 Z30 F9') == (130, 130) and W('G28 X', 90) == (90, 90) and W('G92 E0') == (100, 100)
    for t in ('G90\nG380 Z50', 'G92 Z0', 'G92 E0 Z3'):
        with pytest.raises(ValueError): W(t)
def test_a_newer_profile_can_be_added(tmp_path):
    t = sliced(tail=end(20) + '\nM106 S0\n')
    with pytest.raises(ValueError, match='end code'): G.problems(t)
    for e, add in (('start', ''), ('end', '\nM106 S0\n')): open(tmp_path / ('new.%s.gcode' % e), 'w').write(open(G.PROFILES + '/x1c_2025-10-31.%s.gcode' % e, encoding='utf8').read() + add)
    m, p = G.problems(t, folder=str(tmp_path)); assert p == [] and m['profile'] == 'new'
    d = tmp_path / 'deep'; d.mkdir(); open(d / 'deep.start.gcode', 'w').write('G28\nG1 Z200\n'); open(d / 'deep.end.gcode', 'w').write('M18\n'); assert 'down to Z200' in '; '.join(G.problems(sliced(start='G28\nG1 Z200', tail='M18'), folder=str(d))[1])      # also in a new profile the bed's way is followed
def test_arc_counts_with_its_reach():
    m = G.problems(sliced(x=(100, 100.001), y=(100, 100), extra='G1 X100 Y155\nG3 X100 Y155 I0 J5 E1\n'))[0]; assert m['y'][1] == pytest.approx(165, abs=.2) and m['x'][0] == pytest.approx(95, abs=.2)
def test_limits_are_asked_again_and_a_changed_hold_means_checking_again():
    m = G.problems(sliced())[0]; assert G.over(m) == [] and all(G.over(m, dict(G.LIMITS, **{k: v})) for k, v in dict(grams=-1, z=5., file=110., hold=90., bed=20., x=(50., 246.)).items())

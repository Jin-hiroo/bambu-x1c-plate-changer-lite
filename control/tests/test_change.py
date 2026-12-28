"""One plate change: every proof of docs/DESIGN.md ("must be proven") is taken away once, alone. Then nothing further may move and nothing may start."""
import re, pytest
from kit import *
from x1cqueue.change import Z, Change, heights, look, steps, unchanged
def test_good_change(tmp_path):
    w, q, r = make(tmp_path, 0); o = record(w, q); w.person = careful(w); c = change(w, q); a = c.confirm()
    assert o == [('clear', 'Z175.0'), ('hook', 'in'), ('hang', 'Z200.0'), ('grip', 'grip'), ('peel', 'Z245.0'), ('out', 'out'), ('show', 'Z175.0'), ('low', 'Z245.0'), ('feed', 'in'), ('lay', 'Z216.0'), ('park', 'park'), ('up', 'Z100.0')]
    assert w.bed == 'clean' and w.Z == 100 and abs(w.x - P) < 3 and w.rail == q.d['rail'] == 1 and w.blanks == q.d['blanks'] == 8 and w.log == ['rail 1', 'fed'] and a['park']['on'] and not a['left']['on'] and [k for _, k, _ in w.asked] == ['bare', 'clean']
def test_a_second_change_finds_a_plate_at_the_first_place(tmp_path):
    w, q, r = make(tmp_path, 0); change(w, q); assert w.first; change(w, q); assert w.rail == 2 and w.first and not bad(w)
force = lambda n, v: lambda w: w.force.__setitem__(n, v)
pulse = lambda n, d=.3: lambda w: w.pulse.__setitem__(n, w.t + d)
fault = lambda n, v=1: lambda w: w.fault.__setitem__(n, v)
def gap(n, d=.3):
    """The switch opens for a moment."""
    def f(w): w.force[n] = False; w.late.append((w.t + d, lambda: w.force.pop(n)))
    return f
REST = [(force('park', False), 'not parked'), (force('in', True), 'not parked'), (force('out', True), 'not parked'), (force('left', True), '"left" is pressed'), (force('right', True), '"right" is pressed'), (force('full', True), 'track is full'),
    (lambda w: w.v.update(home_flag=3), 'Z is not homed'), (lambda w: w.v.pop('home_flag'), 'Z is not homed'), (lambda w: w.v.update(bed_temper=45.5), None), (lambda w: w.v.pop('bed_temper'), 'too warm'), (lambda w: w.store.set(blanks=0), 'no blanks'), (lambda w: w.store.set(rail=3), 'track is full'),
    (lambda w: w.v.update(gcode_state='RUNNING'), 'busy'), (lambda w: w.v.update(print_error=9), 'error 9'), (fault('net'), 'does not answer'), (fault('silent'), 'no status')]
@pytest.mark.parametrize('i', range(len(REST)))
def test_0_rest(tmp_path, i):
    do, why = REST[i]; w, q, r = make(tmp_path, 0); do(w); o = record(w, q)
    if why is None: w.v['bed_temper'] = 90.; why = 'too warm'
    with pytest.raises(Halt, match=why): change(w, q)
    still(w, o, 'begin'); assert o == [] and w.Z == 118
# phase, seconds after its begin, what goes wrong, reason
MISSING = [
    ('clear', 0, fault('deaf'), 'did not report the end'), ('clear', 1, pulse('left'), 'during the step "clear": left'),
    ('hook', 0, force('in', False), 'did not reach "in": blocked'), ('hook', 0, force('park', True), 'not felt at "in" alone'), ('hook', 1, pulse('left'), '"hook": left'), ('hook', 1, pulse('right'), '"hook": right'), ('hook', .4, pulse('in', 3), 'instead of 56'), ('hook', 0, fault('jam', 20), 'blocked'),
    ('hang', 0, fault('deaf'), 'did not report the end'), ('hang', 1, pulse('left'), '"hang": left'), ('hang', 1, gap('in'), '"hang": in'), ('grip', .1, pulse('left', 3), 'a plate pressed "left" or "right"'), ('grip', .1, pulse('right', 3), 'a plate pressed "left" or "right"'), ('grip', .1, force('park', True), '"park" or "out" is pressed'), ('grip', .1, force('out', True), '"park" or "out" is pressed'), ('grip', .1, gap('exit'), None),
    ('peel', 0, fault('deaf'), 'did not report the end'), ('hang', 0, fault('pawls'), 'pawls did not hold'), ('peel', 3, pulse('left'), 'pawls did not hold'), ('peel', 3, pulse('right'), 'pawls did not hold'), ('peel', 3, pulse('park'), '"peel": park'),
    ('out', 0, fault('jam', 200), 'did not reach "out": blocked'), ('out', 0, force('out', False), 'did not reach "out": blocked'), ('grip', 0, fault('teeth'), '"exit" is open'), ('out', 0, fault('slip', 150), '"exit" is open'), ('hang', 0, fault('stuck'), '"exit" is open'), ('out', 0, force('exit', False), '"exit" is open'),
    ('out', 3, pulse('exit'), None), ('out', 4, pulse('left'), 'a plate pressed "left" or "right"'), ('out', 4, pulse('right'), 'a plate pressed "left" or "right"'), ('out', 5, pulse('out', 9), 'instead of 317'), ('out', 0, force('in', True), 'not felt at "out" alone'),
    ('show', 0, fault('deaf'), 'did not report the end'), ('show', 2, pulse('left'), '"show": left'), ('show', 2, pulse('right'), '"show": right'), ('show', 2, gap('exit'), '"show": exit'), ('look', .1, pulse('left'), 'while the question was open'), ('look', .1, gap('exit'), 'while the question was open'),
    ('low', 0, fault('deaf'), 'did not report the end'), ('low', 2, pulse('left'), '"low": left'), ('low', 2, pulse('right'), '"low": right'), ('low', 2, gap('out'), '"low": out'),
    ('feed', 0, force('in', False), 'did not reach "in": blocked'), ('feed', 0, fault('feet'), 'no new plate'), ('feed', 0, force('left', False), 'crooked: the switch "left"'), ('feed', 0, force('right', False), 'crooked: the switch "right"'), ('feed', 0, fault('lame'), 'crooked'),
    ('feed', 3, force('left', True), 'just before the ladder'), ('feed', 3, pulse('right'), 'just before the ladder'), ('feed', 0, fault('jam', 100), 'blocked'), ('feed', 5, pulse('in', 9), 'instead of 324'), ('feed', 0, force('out', True), 'not felt at "in" alone'),
    ('lay', 0, fault('deaf'), 'did not report the end'), ('lay', 1, gap('left'), '"lay": left'), ('lay', 1, gap('right'), '"lay": right'), ('lay', 1, gap('in'), '"lay": in'),
    ('park', 0, force('park', False), 'did not reach "park": blocked'), ('park', 0, force('in', True), 'not felt at "park" alone'), ('park', 1, gap('left'), '"park": left'), ('park', 1, gap('right'), '"park": right'), ('park', .6, pulse('park', 9), 'instead of 56'),
    ('up', 0, fault('deaf'), 'did not report the end'), ('up', 0, fault('ledge'), '"right" is still pressed'), ('up', 0, force('left', True), '"left" is still pressed'), ('up', 0, fault('ledges'), 'did not go up with the bed'), ('up', 9, pulse('left'), 'was pressed once more'), ('up', 9, pulse('right'), 'was pressed once more'), ('up', 9, gap('park'), '"up": park')]
@pytest.mark.parametrize('i', range(len(MISSING)), ids=lambda i: '%s-%s-%d' % (MISSING[i][0], re.sub(r'\W+', '_', str(MISSING[i][3]))[:25], i))
def test_one_proof_is_missing(tmp_path, i):
    """Here somebody says ok to everything: the switches have to notice it alone."""
    phase, after, do, why = MISSING[i]; w, q, r = make(tmp_path, 0); o = record(w, q); inject(w, q, phase, lambda: do(w), after)
    if why is None:                                                   # exit pressed for a moment on the way, and then really: that is what the row of plates does. No reason to stop
        change(w, q); assert not bad(w); return
    with pytest.raises(Halt, match=why): change(w, q)
    last = {'"exit" is open': 'out', 'pawls did not hold': 'peel'}.get(why, phase); still(w, o, last); assert q.d['phase'] == last and (w.rail == q.d['rail'] or last == 'out')
@pytest.mark.parametrize('slow,ok', [(3, True), (12, False), (25, False)])
def test_the_grip_is_young_when_the_bed_goes_down_to_peel(tmp_path, slow, ok):
    """Astra, review 2: a printer that answers slowly let the grip run out, and the plate came off with nobody holding the ladder."""
    w, q, r = make(tmp_path, 0); o = record(w, q); f = w.fresh; n = []; aged = []
    def fresh(t=20):
        if q.d['phase'] != 'peel': return f(t)
        n.append(1); w.sleep(slow)
        if len(n) < 3: raise Away('late')
        return f(t)
    w.fresh = fresh; g = w.gcode; w.gcode = lambda t: (q.d['phase'] == 'peel' and 'G1 ' in t and aged.append(w.ch.motor()), g(t))[1]
    if ok: change(w, q); assert aged == [True] and not bad(w); return
    with pytest.raises(Halt, match='no longer holds'): change(w, q)
    still(w, o, 'peel'); assert not aged
def test_a_slow_disk_directly_before_the_peel(tmp_path):
    """Astra, review 3: the look for a "no" reads the disk. It took 61 s after the last look at the motor, and the bed went down to peel with a motor that had let go."""
    w, q, r = make(tmp_path, 0); o = record(w, q); h = q.heed; w.gcode, g, n = (lambda t: (q.d['phase'] == 'peel' and 'G1 ' in t and n.append(w.ch.motor()), g(t))[1]), w.gcode, []
    q.heed = lambda: (q.d['phase'] == 'peel' and w.sleep(61), h())[1]
    with pytest.raises(Halt, match='no longer holds'): change(w, q)
    still(w, o, 'peel'); assert not n
def test_a_peel_that_the_printer_carries_out_too_late(tmp_path):
    """Astra, review 3: sent in time, carried out 62 s later. The plate has come off with nobody holding the ladder, and may stand anywhere: nothing goes out."""
    w, q, r = make(tmp_path, 0); g = w.gcode
    w.gcode = lambda t: w.late.append((w.t + 62, lambda: g(t))) if q.d['phase'] == 'peel' else g(t)
    with pytest.raises(Halt, match='had already let go'): change(w, q)
    assert q.d['phase'] == 'peel' and q.d['move'] == 0 and w.x < 10 and not w.rail
def sticks(w, at):
    """The switch "in" is pressed as soon as the ladder is so near."""
    old = w.levels; w.levels = lambda: [w.x <= at] + old()[1:]
@pytest.mark.parametrize('at', [30., 12., 7., 4.4, .8])
def test_in_that_clicks_at_the_wrong_place_stops_before_the_strip_comes_down(tmp_path, at):
    """One switch fails alone: the ladder stops where the strip would come down onto its teeth. The counted way alone would let 12 mm pass."""
    w, q, r = make(tmp_path, 0); sticks(w, at); o = record(w, q)
    with pytest.raises(Halt, match='instead of 56|after "park" had let go'): change(w, q)
    still(w, o, 'hook'); assert o[-1] == ('hook', 'in') and w.Z == 175
@pytest.mark.parametrize('at', [1.8, 2.2, 3.4])
@pytest.mark.parametrize('x', [-2.4, 0., 2.4])
def test_where_the_ladder_was_parked_by_hand_does_not_matter(tmp_path, at, x):
    w, q, r = make(tmp_path, 0); sticks(w, at); w.x = P + x; change(w, q); assert not bad(w) and w.bed == 'clean'
def test_in_that_never_clicks_leaves_the_ladder_at_its_stop(tmp_path):
    from world import STOP
    w, q, r = make(tmp_path, 0); sticks(w, -99); o = record(w, q)
    with pytest.raises(Halt, match='blocked'): change(w, q)
    still(w, o, 'hook'); assert w.x == STOP
def test_in_that_stays_pressed_during_the_grip(tmp_path):
    """The teeth may not have moved at all: the plate would jump off the pawls."""
    w, q, r = make(tmp_path, 0); o = record(w, q); inject(w, q, 'grip', lambda: w.force.update({'in': True}))
    with pytest.raises(Halt, match='has not let go'): change(w, q)
    still(w, o, 'grip'); assert w.Z == 200
@pytest.mark.parametrize('phase', ['clear', 'hang', 'peel', 'show', 'low', 'lay', 'up'])
def test_another_program_gives_an_order_while_the_bed_moves(tmp_path, phase):
    """The true reason, and at once: not a minute and a half later "did not report the end"."""
    w, q, r = make(tmp_path, 0); t = []; o = record(w, q); g = w.other; inject(w, q, phase, lambda: (t.append(w.t), g('M400')), .3)
    with pytest.raises(Halt, match='another program has given'): change(w, q)
    assert w.t - t[0] < 3 and q.d['phase'] == phase; n = len(o); w.sleep(60); assert len(o) == n and not w.started
@pytest.mark.parametrize('phase,to', [('hook', 'in'), ('out', 'out'), ('feed', 'in')])
def test_a_ctrl_c_before_the_first_answer_of_the_board_stops_the_ladder(tmp_path, phase, to):
    """Astra, review 7: it was on its way, and only the board's own watch stopped it three seconds later."""
    w, q, r = make(tmp_path, 0); g = w.go; n = []
    def go(x):
        a = g(x)
        if x == to and q.d['phase'] == phase and not n: w.sleep(.04); n.append(w.x); raise KeyboardInterrupt
        return a
    w.go = go
    with pytest.raises(KeyboardInterrupt): change(w, q)
    assert w.ch.goal is None and abs(w.x - n[0]) < 2; w.sleep(10); assert abs(w.x - n[0]) < 2 and not bad(w)
UP = 'G90\nG1 Z175 F600\nM400\nM1002 gcode_claim_action : 17'
@pytest.mark.parametrize('after', [.1, 1, 4])
@pytest.mark.parametrize('phase', ['hook', 'out', 'feed', 'park'])
def test_another_program_moves_the_bed_while_the_ladder_goes(tmp_path, phase, after):
    """The printer's answer to the other program goes to everybody: the ladder stands within half a second, long before the bed has come up to it. Nobody can stop the bed. (At "park" it lies
    right under the new plate and lifts it against the ladder at once: only the rule that nobody else uses the printer helps there.)"""
    w, q, r = make(tmp_path, 0); t = []; o = record(w, q); g = w.other; inject(w, q, phase, lambda: (t.append((w.t, w.x)), g(UP)), after)
    with pytest.raises(Halt, match='another program has given the printer an order'): change(w, q)
    x = w.x; assert q.d['phase'] in (phase, ORDER[ORDER.index(phase) + 1]) and w.t - t[0][0] < 3 and abs(x - t[0][1]) < 15; n = len(o); w.sleep(60); assert w.x == x and len(o) == n and not w.started and not [l for l in bad(w) if 'same time' not in l and not (phase == 'park' and 'up against' in l)]
def test_somebody_moves_the_bed_at_the_screen_while_the_ladder_goes(tmp_path):
    """Nothing tells it before the bed has arrived. It stops then, and nothing starts; until then the bed pushes. That is why nobody may use the printer (docs/OPERATION.md)."""
    w, q, r = make(tmp_path, 0); inject(w, q, 'feed', lambda: w.other(UP, False), 1)
    with pytest.raises(Halt, match='something else has moved the printer|something moved'): change(w, q)
    n = len(w.log); w.sleep(60); assert not w.started and w.ch.goal is None
def test_exit_that_was_pressed_before_and_never_opens_proves_nothing(tmp_path):
    w, q, r = make(tmp_path, 0); w.force['exit'] = True; o = record(w, q)
    with pytest.raises(Halt, match='not pressed anew'): change(w, q)
    still(w, o, 'out')
@pytest.mark.parametrize('answer', ['no', 'nobody'])
@pytest.mark.parametrize('kind', ['bare', 'clean'])
def test_without_the_word_of_the_witness_nothing_goes_on(tmp_path, kind, answer):
    w, q, r = make(tmp_path, 0); o = record(w, q); w.person = lambda a: True if a['kind'] != kind else False if answer == 'no' else None; stop = [9e9]
    class Enough(Exception): pass
    def hook():
        if q.d['ask'] and q.d['ask']['kind'] == kind and stop[0] == 9e9: stop[0] = w.t + 5000
        if w.t > stop[0]: raise Enough
    w.hook = hook
    with pytest.raises((Halt, Enough)): change(w, q).confirm()
    assert len(o) == dict(bare=7, clean=12)[kind]; still(w, o, 'look')
@pytest.mark.parametrize('n', range(2))
def test_what_only_the_witness_can_see(tmp_path, n):
    """A loose part on the bed; a plate that hangs crooked although both switches have let go."""
    w, q, r = make(tmp_path, 0); o = record(w, q); w.person = careful(w); inject(w, q, 'show' if n == 0 else 'up', lambda: setattr(w, 'litter', True) if n == 0 else w.late.append((w.t + 14, lambda: setattr(w, 'bed', 'crooked'))))
    with pytest.raises(Halt, match='said no'): change(w, q).confirm()
    still(w, o, 'look'); assert ('fed' in w.log) == (n == 1)
def test_the_bed_never_goes_lower_to_clear_the_teeth_than_it_has_to():
    s = steps(Z); assert [re.findall(r'Z([\d.]+) F', v)[-1] for v in s.values()] == ['175.0', '200.0', '245.0', '175.0', '245.0', '216.0', '100.0'] and not re.search(r'G28|G1 [^Z]', ''.join(s.values()))
@pytest.mark.parametrize('rest,z', [(118, 118.), (165, 165.), (171, 171.), (None, 175.)])
def test_where_the_bed_goes_before_the_ladder_comes_in(tmp_path, rest, z):
    w, q, r = make(tmp_path, 0); w.sleep(1); w.Z = rest or 118.; w.bed = 'dirty'; o = record(w, q); exchange(q, w, w, 3, see=r._see, sleep=w.sleep, clock=w.clock, log=lambda m: None, z=rest); assert o[0] == ('clear', 'Z%.1f' % z) and not bad(w)
def test_heights_have_to_make_sense():
    assert heights(Z) == Z and heights(dict(Z, clear=174, file=181)); steps(Z)
    for k, v in dict(hold=10, clear=203, file=203, hang=214, lay=243, low=251).items():
        with pytest.raises(Halt, match='heights'): heights(dict(Z, **{k: v}))
def test_old_and_frozen_answers_prove_nothing():
    w = World(); w.sleep(1); g = lambda at: dict(w.state(), at=at); a = g(5.); assert unchanged(a, dict(a, at=5.01), ('left',)) and not unchanged(a, dict(a, at=6.), ('left',)); w.sleep(4); b = w.state()
    assert unchanged(a, dict(b, at=9.), ('left',)) and not unchanged(a, dict(b, at=20.), ('left',)); T = [0.]
    class B: state = lambda s: dict(b, age_ms=5000)
    with pytest.raises(Away, match='no longer looks'): look(B(), lambda d: T.__setitem__(0, T[0] + d), lambda: T[0], 5.)
    class S: state = lambda s: (T.__setitem__(0, T[0] + 3), dict(b, age_ms=0))[1]
    with pytest.raises(Away, match='too slowly'): look(S(), lambda d: None, lambda: T[0], 5.)
def test_a_clock_that_runs_wrong_by_half_a_percent():
    """The UNO has a resonator instead of a quartz. Somebody answers after an hour."""
    w = World(); w.sleep(1); a = dict(w.state(), at=0.); b = lambda f: dict(a, at=3600., uptime_ms=a['uptime_ms'] + 3600000 * f, **{n: dict(a[n], ms=a[n]['ms'] + 3600000 * f) for n in ('in', 'park', 'out', 'left', 'right', 'exit', 'full')})
    for f in (.995, 1., 1.005): assert unchanged(a, b(f))
    for f in (.98, 1.03): assert not unchanged(a, b(f))
def test_marker_of_an_interrupted_program_is_not_taken_for_ours(tmp_path):
    w, q, r = make(tmp_path, 0); w.Z = 100.; w.todo = [('Z', 200., 5.), ('mark', 200)]; w.moves('G90\nG1 Z100 F600', 'old', 'IDLE', w.sleep, w.clock); assert w.Z == 100 and not w.todo and w.t > 29
# ---- single commands
def test_the_bed_alone_moves_only_with_the_ladder_parked(tmp_path):
    w, q, r = make(tmp_path, 0); w.bed = None; w.sleep(1); B = lambda z: bed(q, w, z, Z, w, w.sleep, w.clock); no = lambda why: pytest.raises(Halt, match=why)
    for z in (10, 260):
        with no('from 20'): B(z)
    for z in (245, 100, 150): B(z); assert w.Z == z and not bad(w)
    for x in (0., 7., 120., 324.):
        w.x = x; w.sleep(1)
        with no('not parked'): B(100)
    w.x = P; w.sleep(1); w.v['home_flag'] = 3
    with no('not homed'): B(100)
def test_the_ladder_alone_on_a_table(tmp_path):
    w, q, r = make(tmp_path, 0); w.fault['silent'] = 1; w.Z = 245.; w.bed = None; w.sleep(1)
    o = ladder(q, w, ['in', 'grip', 'out', 'in', 'park'], w.sleep, w.clock); assert o['park'] and len(o['mm']) == 5

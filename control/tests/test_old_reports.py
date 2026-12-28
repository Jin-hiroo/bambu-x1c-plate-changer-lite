"""One report of the printer arrives late, after newer ones (Astra, review 4). All reports go the real way in, through Printer.feed. Whatever is settled by the printer's word has to be true at that moment."""
import json, pytest
from kit import *
from x1cqueue.printer import Printer, hands
from x1cqueue.runner import lowered, off
def wire(w, q):
    """w.old: [(when() -> bool, report or function that makes one)]: each comes once, in place of or before the present one. w.lies: what was settled although it was not so."""
    p = Printer('h', 's', 'c'); w.old = []; w.lies = []; w.past = []; tick = w.tick
    def say(d, msg=0): p.feed(json.dumps(dict(print=dict(d, command='push_status', msg=msg))).encode())
    def come():
        for x in list(w.old):
            if x[0](): w.old.remove(x); d = x[1]() if callable(x[1]) else x[1]; say(d, 1 if len(d) < 5 else 0); return True
        say(w.v)
    def fresh(t=20):
        if w.fault['silent']: w.sleep(t); raise Away('no status')
        n = p.full
        while p.full == n: come()
        return dict(p.whole)
    def report():
        if w.fault['silent']: return None
        come(); return dict(p.v)
    def remember():
        tick()
        if not w.past or w.t - w.past[-1][0] >= 1: w.past.append((w.t, dict(w.v)))
    moving, set_ = q.moving, q.set
    def told(mark):
        if not mark and q.d['move'] and not w.refused and w.todo: w.lies.append('end of a move at Z%.0f' % w.Z)
        moving(mark)
    def put(job=None, **k):
        if k.get('pending') == '' and q.d['pending'] and q.d['pending'] in w.started and not w.began: w.lies.append('a start that has not come')
        if k.get('job_status') == 'printed' and w.job: w.lies.append('printed, but still printing')
        set_(job, **k)
    w.tick = remember; w.fresh = fresh; w.report = report; q.moving = told; q.set = put; w.refused = False; w.began = False; return w
def ago(w, s): return lambda: next((dict(v) for t, v in reversed(w.past) if t <= w.t - s), dict(w.past[0][1]))
def world(tmp_path, n, **v):
    w, q, r = make(tmp_path, n); w.v.update(v); wire(w, q); w.person = careful(w); r = again(w, q); return w, q, r
def begins(w, d=1., mixed=0.):
    def start(n, e, j):
        w.started.append(j); w.began = False; w.late.append((w.t + d, lambda: (setattr(w, 'job', j), setattr(w, 't0', w.t), setattr(w, 'began', True)))); mixed and w.late.append((w.t + d - mixed, lambda: w.v.update(subtask_name=j)))
    w.start = start
@pytest.mark.parametrize('part', range(3))
@pytest.mark.parametrize('age', [4, 25, 130])
def test_one_old_report_at_any_moment_of_a_row(tmp_path, part, age):
    """Two prints and the change between them. The queue may stop for it (then it says so and nothing is broken), but nothing is settled that is not so."""
    for t in range(2 + 8 * part, 330, 24):
        w, q, r = world(tmp_path / str(t), 2); begins(w); w.old.append((lambda: w.t > t, ago(w, age))); o = r.run(); assert not w.lies and not bad(w) and set(plates(w)) <= {'clean'}, (t, o, w.lies)
        if o != DONE: assert not q.d['move'] or hands(w, *q.ordered()).startswith('HANDS OFF'), (t, o)
@pytest.mark.parametrize('piece', [dict(gcode_state='RUNNING'), dict(gcode_state='FINISH'), dict(gcode_state='FAILED'), dict(gcode_state='PREPARE'), dict(stg_cur=200), dict(stg_cur=201)])
def test_one_old_piece_at_any_moment_of_a_row(tmp_path, piece):
    for t in range(2, 330, 24):
        w, q, r = world(tmp_path / str(t), 2); begins(w, 20, 17); w.old.append((lambda: w.t > t, piece)); o = r.run(); assert not w.lies and not bad(w) and set(plates(w)) <= {'clean'}, (t, o, w.lies)
@pytest.mark.parametrize('before', ['FINISH', 'FAILED', 'IDLE'])
@pytest.mark.parametrize('old', ['RUNNING', 'PREPARE', 'FAILED', 'FINISH'])
def test_an_old_state_under_the_new_name_does_not_settle_the_start(tmp_path, before, old):
    w, q, r = world(tmp_path, 1, gcode_state=before); begins(w, 40, 37); n = []; w.old.append((lambda: w.v['subtask_name'] in w.started and not w.job and (n.append(1), len(n) > 5)[1], dict(gcode_state=old)))      # the new name has been told for some seconds
    assert r.run() == DONE and status(q) == ['printed'] and plates(w) == ['clean'] and not w.lies and not w.old and not bad(w)
@pytest.mark.parametrize('restart', [False, True])
def test_the_marker_of_the_move_before_the_last_does_not_end_a_move(tmp_path, restart):
    """An old report shows just the number that is expected now (six moves old, or left by an earlier program)."""
    w, q, r = world(tmp_path, 0); w.bed = None; bed(q, w, 100, sleep=w.sleep, clock=w.clock); a = dict(w.v); bed(q, w, 150, sleep=w.sleep, clock=w.clock); w.mark = 0 if restart else w.mark
    w.old.append((lambda: len(w.todo) > 1, lambda: dict(a, stg_cur=w.todo[-1][1]))); bed(q, w, 245, sleep=w.sleep, clock=w.clock); assert w.Z == 245 and not w.lies and not q.d['move'] and not w.old
def test_an_old_marker_does_not_settle_a_move_that_an_earlier_program_ordered(tmp_path):
    w, q, r = world(tmp_path, 0); q.set(move=203); a = dict(w.v, stg_cur=203); w.late.append((w.t + 60, lambda: (w.todo.append(('Z', 245., 10.)), w.todo.append(('mark', 203))))); w.old.append((lambda: True, a))
    assert hands(w, *q.ordered()).startswith('HANDS OFF'); w.old.append((lambda: True, a)); lowered(q, w, w.sleep, w.clock, w.log.append); assert w.Z == 245 and not w.todo and not q.d['move'] and w.t > 60
@pytest.mark.parametrize('n', [0, 1])
def test_off_is_not_believed_after_one_old_report(tmp_path, n):
    """Found by a reviewer: the printer was not switched off, but an old report says "not homed"."""
    w, q, r = world(tmp_path, 0); q.set(move=203); a = dict(w.v, home_flag=0); k = []; w.old.append((lambda: (k.append(1), len(k) > n)[1], a))
    with pytest.raises(Halt, match='still knows'): off(q, w)
    assert q.d['move'] == 203 and not w.old
@pytest.mark.parametrize('piece', [0, 1])
@pytest.mark.parametrize('at', [0, 1, 2, 3, 5, 30])
def test_one_old_busy_report_does_not_skip_the_question_after_a_restart(tmp_path, piece, at):
    """Astra, review 5: a print watched for a minute, "run" again an hour after its end, with a camera as the witness. One old RUNNING made it look as if it had just ended, and the plate left without "begin"."""
    w, q, r = world(tmp_path, 2); n = []; w.hook = lambda: w.job and w.t > w.t0 + 60 and not n and (n.append(dict(w.v)), q.refuse()); assert 'said no' in r.run() and n[0]['gcode_state'] == 'RUNNING'; w.sleep(4000); assert w.v['gcode_state'] == 'FINISH'
    q = Store(q.folder); w.store = q; w.asked.clear(); r = again(w, q); r.eyes = lambda k, p: (True, 'Astra: yes'); w.photo = lambda: b'x%d' % int(w.t * 10); k = []
    w.old.append((lambda: (k.append(1), len(k) > at)[1], dict(gcode_state='RUNNING') if piece else n[0])); w.person = lambda a: a['kind'] != 'begin'; o = r.run(); assert kinds(w) in (['begin'], []) and o != DONE and not w.sent and len(w.started) == 1 and w.Z == 118, (o, kinds(w))      # it asks, or it stops
def test_all_markers_take_their_turn(tmp_path):
    w, q, r = world(tmp_path, 0); w.bed = None; o = []; g = w.gcode; w.gcode = lambda t: (o.append(int(t.split()[-1])), g(t))
    for z in (100, 150, 100, 150, 100, 150, 100): bed(q, w, z, sleep=w.sleep, clock=w.clock)
    assert len(o) == 14 and all(len(set(o[i:i + 6])) == 6 for i in range(9))      # also those without a move
def test_a_printer_that_is_too_slow_does_not_ask_for_ever(tmp_path):
    w, q, r = make(tmp_path, 1); f = w.fresh; w.fresh = lambda t=20: (w.sleep(15), f(t))[1]; w.person = lambda a: None if w.t < w.asks.setdefault(a['id'], w.t + 30) else True; w.asks = {}
    o = r.run(); assert 'three times in a row' in o and '15 s' in o and not w.started and w.t < 1500 and not bad(w)
def test_at_rest_is_not_said_after_one_old_report(tmp_path):
    w, q, r = world(tmp_path, 0); w.v.update(gcode_state='RUNNING'); a = dict(w.v, gcode_state='FINISH'); w.old.append((lambda: True, a)); assert hands(w, *q.ordered()).startswith('HANDS OFF'); w.old.append((lambda: True, dict(gcode_state='IDLE'))); assert hands(w, *q.ordered()).startswith('HANDS OFF')

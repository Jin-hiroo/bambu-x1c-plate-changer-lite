"""A print starts only on a clean plate that has just been proven: everything that can go wrong around a start."""
import pytest
from kit import *
from x1cqueue.printer import Printer, hands
from x1cqueue.runner import off
def test_lost_answer_to_the_start_command(tmp_path):
    for never in (None, 1):
        w, q, r = make(tmp_path / str(never), 1); w.fault['never'] = never
        def start(*a): World.start(w, *a); raise Away('no answer')
        w.start = start; o = r.run(); assert len(w.started) == 1 and ('did not start' in o if never else o == DONE)
def test_a_refused_start_is_over(tmp_path):
    w, q, r = make(tmp_path); w.fault['never'] = 1
    def start(*a): World.start(w, *a); raise Halt('the printer refused: no')
    w.start = start; assert 'refused' in r.run() and q.d['pending'] == '' and status(q)[0] == 'failed' and len(w.started) == 1
def test_a_failed_change_stops_everything_and_keeps_its_reason(tmp_path):
    w, q, r = make(tmp_path); w.fault['pawls'] = 1; assert 'did not hold' in r.run() and len(w.started) == 1; w.person = lambda a: False; z = w.Z; assert 'did not hold' in r.run() and 'did not hold' in w.asked[-1][2] and len(w.started) == 1 and w.Z == z
def test_after_a_stop_a_person_puts_a_clean_plate_and_it_goes_on(tmp_path):
    w, q, r = make(tmp_path); w.person = careful(w); w.fault['pawls'] = 1; assert 'did not hold' in r.run(); w.fault['pawls'] = None; w.sleep(60); assert r.run() == DONE and plates(w) == ['clean'] * 3 and status(q) == ['printed'] * 3 and q.d['halt'] == ''
@pytest.mark.parametrize('what', [None, 'dirty', 'crooked'])
def test_nothing_waits_between_the_look_at_the_plate_and_the_start(tmp_path, what):
    """Somebody takes the plate away four seconds after the question. The order has gone out by then: no ten seconds in which that could happen unseen."""
    w, q, r = make(tmp_path, 2); on = []; go = w.start; w.start = lambda *a: (on.append(w.bed), go(*a)); w.person = careful(w); inject(w, q, 'look', lambda: setattr(w, 'bed', what), 4, n=3); assert r.run() == DONE and on == ['clean'] * 2
def test_a_no_after_the_ok_and_before_the_start_still_stops(tmp_path):
    w, q, r = make(tmp_path, 1); look = careful(w); put = q.set; w.person = look
    q.set = lambda *a, **k: (put(*a, **k), q.refuse() if k.get('job_status') == 'printing' else 0)[0]; assert 'said no' in r.run() and not w.started
@pytest.mark.parametrize('late', [0, 3, 10, 30])
def test_a_no_just_after_the_start_never_says_that_nothing_runs(tmp_path, late):
    """The order is out, the printer has not begun yet: hands off all the same. The question has said that only the printer's screen helps now."""
    from x1cqueue.eyes import PERSON
    assert 'SCREEN' in PERSON['clean'] and 'if anything changes, say no' not in PERSON['clean']
    w, q, r = make(tmp_path, 1); go = w.start; w.start = lambda *a: w.late.extend([(w.t + late, lambda: go(*a)), (w.t + 1.5, q.refuse)]); assert 'said no' in r.run() and q.d['note'].startswith('HANDS OFF') and status(q) == ['printing']
def test_after_a_stop_it_says_whether_the_printer_still_works(tmp_path):
    w, q, r = make(tmp_path / 'a', 2); inject(w, q, 'nothing', lambda: 0); n = []; w.hook = lambda: w.v['gcode_state'] == 'RUNNING' and not n and (n.append(1), q.refuse()); assert 'said no' in r.run() and w.job and q.d['note'].startswith('HANDS OFF. Only the queue has stopped, the printer has not (RUNNING)')
    w, q, r = make(tmp_path / 'b', 2); w.fault['pawls'] = 1; assert 'did not hold' in r.run() and q.d['note'].startswith('AT REST')
    w, q, r = make(tmp_path / 'c', 2); w.fault['silent'] = 1; r.PATIENCE = 100.; assert 'no status' in r.run() and q.d['note'].startswith('HANDS OFF. Nobody knows')
@pytest.mark.parametrize('what,word', [('cancel', 'failed'), ('error', 'ended with error 7')])
def test_a_print_that_did_not_end_well_stops_the_queue(tmp_path, what, word):
    w, q, r = make(tmp_path); w.fault[what] = 7; assert word in r.run() and len(w.started) == 1 and status(q)[0] == 'failed' and w.rail == 0 and not w.sent
def test_a_start_that_comes_after_five_minutes(tmp_path):
    """Astra, review 2: the queue called it failed after four, the person took the plate, and then it printed on nothing. Also: the program starts anew in between, and a first report joins the new name to the old state."""
    w, q, r = make(tmp_path, 2); w.person = careful(w);
    def deferred(n, e, j): w.started.append(j); d = 310 if len(w.started) == 1 else 0; w.late.append((w.t + d, lambda: (setattr(w, 'job', j), setattr(w, 't0', w.t))))
    w.start = deferred; o = r.run(); assert 'did not start' in o and q.d['note'].startswith('HANDS OFF, the plate stays') and status(q)[0] == 'printing' and q.d['pending'] == w.started[0] and not plates(w)
    q = Store(q.folder); r = again(w, q); assert 'nobody has seen it begin' in r.run(clean=True) and q.d['pending']; assert r.run() == DONE and plates(w) == ['clean'] * 2 and status(q) == ['printed'] * 2 and q.d['pending'] == '' and not bad(w)
def late(w, d, mixed=0):
    """Starts come d seconds after their order. mixed: so many seconds before, the printer shows the new name with its old state."""
    def start(n, e, j):
        w.started.append(j); mixed and w.late.append((w.t + d - mixed, lambda: w.v.update(subtask_name=j))); w.late.append((w.t + d, lambda: (setattr(w, 'job', j), setattr(w, 't0', w.t))))
    w.start = start
@pytest.mark.parametrize('before', ['FINISH', 'IDLE', 'FAILED'])
def test_a_print_that_nobody_watched_is_settled_by_the_plug_only(tmp_path, before):
    """It began after the queue had given up waiting, and ended well. An old state under the new name can look exactly like that, and a person can take it for the end as well (Astra, review 6): one wrong word, and the plate is taken off before a print."""
    w, q, r = make(tmp_path, 1); w.v.update(gcode_state=before); w.person = careful(w); late(w, 400); assert 'did not start' in r.run(); w.sleep(900); assert w.v['subtask_name'] == w.started[0] and w.v['gcode_state'] == 'FINISH' and w.bed == 'dirty'
    q = Store(q.folder); r = again(w, q); o = r.run(); assert 'did not start' in o and 'plug' in q.d['note'] and q.d['pending'] and q.d['note'].startswith('HANDS OFF, the plate stays')
    with pytest.raises(Halt, match='still knows'): off(q, w)
    w.v['home_flag'] = 3; off(q, w); assert q.d['pending'] == '' and status(q) == ['failed'] and hands(w, *q.ordered()).startswith('AT REST') and len(w.started) == 1
@pytest.mark.parametrize('state,silent,d,mixed', [('FAILED', 0, 40, 3), ('FINISH', 70, 75, 3), ('FAILED', 70, 75, 3), ('FINISH', 0, 140, 137), ('FAILED', 0, 140, 137), ('FINISH', 0, 235, 234)])
def test_the_new_name_with_the_old_state_does_not_end_the_watch(tmp_path, state, silent, d, mixed):
    """Found by a reviewer: one such report, and the order was forgotten three seconds before the print began. Astra, review 3: also when it lasts two minutes."""
    w, q, r = make(tmp_path, 1); w.person = careful(w); w.v.update(gcode_state=state); late(w, d, mixed); go = w.start
    w.start = lambda *a: (go(*a), silent and (w.fault.update(silent=1), w.late.append((w.t + silent, lambda: w.fault.update(silent=None)))))[0]; assert r.run() == DONE and status(q) == ['printed'] and plates(w) == ['clean'] and not bad(w)
@pytest.mark.parametrize('state', ['FINISH', 'FAILED'])
def test_a_new_name_with_the_old_state_settles_nothing(tmp_path, state):
    w, q, r = make(tmp_path, 0); q.set(pending='n'); w.v.update(subtask_name='n', gcode_state=state)
    for i in range(3): assert 'nobody has seen' in r.run() and q.d['note'].startswith('HANDS OFF') and q.d['pending'] == 'n'; w.sleep(100)
    w.v.update(gcode_state='RUNNING'); assert r.run() == DONE and q.d['pending'] == ''
    q.set(pending='n'); w.v.update(gcode_state='IDLE'); assert 'nobody has seen' in r.run() and q.d['note'].startswith('HANDS OFF')
@pytest.mark.parametrize('state', ['FINISH', 'FAILED'])
def test_a_first_report_in_parts(tmp_path, state):
    """Over the real way in for reports: the new name comes alone and joins the old state; the state follows two and a half minutes later."""
    import json
    w, q, r = make(tmp_path, 1); w.person = careful(w); w.v.update(gcode_state=state); p = Printer('h', 's', 'c'); say = lambda **k: p.feed(json.dumps(dict(print=dict(k, command='push_status', msg=k.pop('msg', 1)))).encode())
    say(msg=0, **w.v); n = []
    def start(name, e, j): w.started.append(j); n.append(1); say(subtask_name=j); w.v = p.v; w.late.append((w.t + 150, lambda: (say(gcode_state='PREPARE'), setattr(w, 'job', j), setattr(w, 't0', w.t))))
    w.start = start; w.hook = lambda: n and w.job is None and w.t < 60 and (q.d['pending'] or 1 / 0); assert r.run() == DONE and status(q) == ['printed'] and plates(w) == ['clean'] and not bad(w)
def test_another_user(tmp_path):
    """At the printer's screen: during our print, during the upload, and an unknown state."""
    w, q, r = make(tmp_path / 'a'); w.hook = lambda: w.t > 80 and w.v.update(subtask_name='stranger'); assert 'another job' in r.run() and len(w.started) == 1 and w.rail == 0
    w, q, r = make(tmp_path / 'b'); up = w.upload; w.upload = lambda *a: (up(*a), w.v.update(gcode_state='RUNNING', subtask_name='stranger')); assert 'busy' in r.run() and not w.started and w.Z == 118
    w, q, r = make(tmp_path / 'c'); del w.v['gcode_state']; assert 'unknown' in r.run() and not w.started
@pytest.mark.parametrize('kw', [dict(gcode_state='FAILED'), dict(print_error=7), dict(subtask_name='other'), dict(gcode_state='IDLE')])
@pytest.mark.parametrize('after', [1, 11])
def test_printer_changes_its_mind_while_the_warning_runs(tmp_path, kw, after):
    w, q, r = make(tmp_path); r.eyes = lambda k, p: (True, 'Astra: yes'); w.photo = lambda: JPG(w); t = []
    def hook():
        if '10 s' in q.d['note'] and w.started: t.append(w.t); w.t - t[0] > after - 1.5 and w.v.update(kw)
    w.hook = hook; o = r.run(); assert o != DONE and len(w.started) == 1 and w.rail == 0 and w.Z == 118 and q.d['bed'] == ''
def test_error_that_only_shows_as_idle(tmp_path):
    w, q, r = make(tmp_path); w.hook = lambda: w.t > 80 and (w.v.update(gcode_state='IDLE', print_error=5), setattr(w, 'job', None)); assert 'no longer says' in r.run() and w.t < 280 and len(w.started) == 1
@pytest.mark.parametrize('first', [True, False])
@pytest.mark.parametrize('what', ['left', 'right', 'park', 'exit', 'restart', 'ladder', 'frozen', 'printer', 'screen', 'unhomed', 'error', 'busy'])
def test_one_thing_that_has_moved_directly_before_the_start(tmp_path, what, first):
    """Everything has been proven and said, and then one single thing is different. No start."""
    w, q, r = make(tmp_path); f = w.fresh; n = []; k = 0 if first else 1
    def fresh(t=20):
        if q.d['pending'] and q.d['pending'] not in w.started and not n and len(w.started) == k:
            n.append(1)
            if what in ('left', 'right'): w.pulse[what] = w.t + .3; w.sleep(1)
            if what == 'exit': w.force['exit'] = not w.levels()[5]; w.sleep(1)
            if what == 'park': w.force['park'] = False; w.sleep(.4); w.force.clear(); w.sleep(1)
            if what == 'restart': w.reboot(); w.sleep(1)
            if what == 'ladder': w.ch.order('I', 99999); w.sleep(1)
            if what == 'frozen': w.frozen = w.go('look'); w.bed = None; w.sleep(3)
            if what == 'busy': w.t += .5
            w.v.update(dict(printer=dict(subtask_name='other'), screen=dict(stg_cur=0), unhomed=dict(home_flag=3), error=dict(print_error=9)).get(what, {}))
        return f(t)
    w.fresh = fresh; o = r.run(); assert n and len(w.started) == k and status(q)[:2] == (['printed', 'waiting'] if k else ['waiting', 'waiting']) and q.d['phase'] == 'start' and q.d['halt'], o
def test_network_gone_directly_before_the_start_means_looking_again(tmp_path):
    w, q, r = make(tmp_path, 1); w.person = careful(w); f = w.fresh; n = []
    def fresh(t=20):
        if q.active() and not n: n.append(1); w.bed = 'dirty'; w.sleep(20); raise Away('no status')
        return f(t)
    w.fresh = fresh; assert 'said no' in r.run() and not w.started and kinds(w) == ['begin', 'clean', 'clean']
def test_ctrl_c_in_the_last_look_before_the_start_leaves_nothing_open(tmp_path):
    """Found by a reviewer: nothing had been sent, and only the plug could take the start back."""
    w, q, r = make(tmp_path, 1); w.person = careful(w); f = w.fresh; n = []
    def fresh(t=20):
        if q.active() and not n: n.append(1); raise KeyboardInterrupt
        return f(t)
    w.fresh = fresh
    with pytest.raises(KeyboardInterrupt): r.run()
    q = Store(q.folder); assert not w.started and not q.d['pending'] and status(q) == ['waiting']; assert again(w, q).run() == DONE and len(w.started) == 1 and plates(w) == ['clean'] and not bad(w)
def test_answers_that_always_come_too_slowly_start_nothing(tmp_path):
    w, q, r = make(tmp_path, 1); f = w.fresh; w.fresh = lambda t=20: (q.active() and w.sleep(6), f(t))[1]
    assert 'too slowly' in r.run() and not w.started and kinds(w).count('clean') == 3 and w.t < 1200 and status(q) == ['waiting']
def test_changed_file_and_smaller_limit_start_nothing(tmp_path):
    w, q, r = make(tmp_path); open(q.d['jobs'][0]['file'], 'ab').write(b'x'); assert 'changed' in r.run() and not w.uploaded
    for i, (k, v) in enumerate(dict(grams=-1, z=10., bed=20., y=(5., 100.), file=100.).items()): w, q, r = make(tmp_path / str(i), 1); r.limits = dict(G.LIMITS, **{k: v}); assert 'job x1c_' in r.run() and not w.uploaded, k
def test_board_unreachable_stops_and_does_not_start(tmp_path):
    w, q, r = make(tmp_path); w.fault['net'] = 1; r.PATIENCE = 300.; assert 'does not answer' in r.run() and not w.started and w.Z == 118
def test_board_restart_or_silence_during_the_print_is_harmless(tmp_path):
    w, q, r = make(tmp_path)
    def hook():
        w.fault['net'] = 60 < w.t < 90 or None
        if w.boots == 1 and w.t > 70: w.reboot()
    w.hook = hook; assert r.run() == DONE and len(w.started) == 3
@pytest.mark.parametrize('a,b', [(60, 2000), (95, 700), (155, 900)])
def test_a_long_silence_of_printer_or_board_between_the_changes_is_waited_for(tmp_path, a, b):
    for what in ('silent', 'net'):
        w, q, r = make(tmp_path / what, 2); up = w.upload
        def upload(*x):
            if w.fault['silent']: raise Away('upload failed')
            up(*x)
        w.upload = upload; w.hook = lambda: w.fault.update({what: 1 if q.d['phase'] in ('', 'start') and a < w.t < b else None}); assert r.run() == DONE and len(w.started) == 2 and w.rail == 1 and w.t > b, (what, q.d['halt'])
@pytest.mark.parametrize('at', range(0, 40, 3))
def test_a_program_that_ends_around_the_start_never_starts_twice(tmp_path, at):
    """From the last look on, second by second. Afterwards either the running print is watched or a person puts a clean plate on; never a second start on a used plate."""
    w, q, r = make(tmp_path, 1); w.person = careful(w); t = []
    def hook():
        if q.d['phase'] == 'look' and not t: t.append(w.t)
        if t and w.t > t[0] + at: raise Crash
    w.hook = hook
    with pytest.raises(Crash): r.run()
    w.hook = lambda: None; w.sleep(3); r = again(w, Store(q.folder)); o = r.run(); assert o == DONE and set(plates(w)) == {'clean'} and len(w.started) == 1 + (not plates(w)) and not bad(w)

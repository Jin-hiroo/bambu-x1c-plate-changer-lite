"""The queue: whole runs, cooling, counts of plates, restarts of the program, "exchange" and "trial"."""
import os, time, pytest
from kit import *
def test_three_jobs_run_and_the_last_stays_on_the_bed(tmp_path):
    w, q, r = make(tmp_path); w.person = careful(w); assert r.run() == DONE; assert status(q) == ['printed'] * 3 and len(w.started) == 3 and w.rail == q.d['rail'] == 2 and w.blanks == q.d['blanks'] == 7 and plates(w) == ['clean'] * 3 and w.bed == 'dirty' and q.d['bed'] == w.started[-1] and not bad(w)
    assert kinds(w) == ['begin', 'clean'] + ['begin', 'bare', 'clean'] * 2      # a person who is asked anyway is asked before each change, not when the plate is already outside
def test_nothing_moves_and_nothing_starts_without_an_answer(tmp_path):
    w, q, r = make(tmp_path); w.person = lambda a: (q._answers() or q.answer('123456', True), None)[1]      # an ok for another question
    def hook():
        if w.t > 900: raise Enough
    w.hook = hook
    with pytest.raises(Enough): r.run()
    assert not w.started and w.Z == 118 and q.d['ask']['kind'] == 'begin' and not w.todo and not w.sent
@pytest.mark.parametrize('kind,n', [('begin', 0), ('clean', 0), ('bare', 1)])
def test_a_no_stops_the_queue(tmp_path, kind, n):
    w, q, r = make(tmp_path); w.person = lambda a: a['kind'] != kind; assert 'said no' in r.run() and len(w.started) == n and 'fed' not in w.log and q.d['ask'] is None and q.d['halt']
def test_the_question_comes_after_everything_slow(tmp_path):
    """A stranger prints and the network fails during the upload. The word of a person from before that must not count."""
    w, q, r = make(tmp_path, 1); w.person = careful(w); up = w.upload; n = []
    def upload(name, raw):
        assert not w.asked; up(name, raw)
        if not n: n.append(1); w.v.update(gcode_state='FINISH', subtask_name='other'); w.bed = 'dirty'; raise Away('upload failed')
    w.upload = upload; assert r.run() == DONE and plates(w) == ['clean'] and len(w.uploaded) == 2
def test_queue_goes_on_after_it_had_run_empty(tmp_path):
    """The last print still lies on the bed: its plate is changed like any other before the new job starts, but a person looks first."""
    def late(sub, act):
        w, q, r = make(tmp_path / sub, 1); w.person = careful(w); assert r.run() == DONE and q.d['bed'] == w.started[0]; w.sleep(4000); act(w); w.asked.clear(); q.add(file3mf(tmp_path / 'late.gcode.3mf'), G.LIMITS); return w, q, r.run()
    w, q, o = late('a', lambda w: None); assert o == DONE and len(w.started) == 2 and w.rail == q.d['rail'] == 1 and plates(w) == ['clean'] * 2 and w.asked[0][1] == 'begin' and 'finished print' in w.asked[0][2]
    w, q, o = late('b', lambda w: setattr(w, 'bed', None)); assert 'did not arrive outside' in o and len(w.started) == 1
    w, q, o = late('c', lambda w: w.v.update(subtask_name='stranger')); assert 'somebody else' in o and len(w.started) == 1 and w.rail == 0 and not w.asked and q.d['bed'] == '' and again(w, q).run() == DONE and plates(w) == ['clean'] * 2
def test_a_printer_that_was_switched_off_over_night(tmp_path):
    w, q, r = make(tmp_path, 1); assert r.run() == DONE; w.v = dict(w.v, gcode_state='IDLE', subtask_name='', stg_cur=0, home_flag=0); q.add(file3mf(tmp_path / 'n.gcode.3mf'), G.LIMITS); z = w.Z
    o = again(w, q).run(); assert 'switched off' in o and 'put a clean plate' in o and w.Z == z and len(w.started) == 1; w.person = careful(w); o = again(w, q).run(); assert 'not homed' in o and w.Z == z and len(w.started) == 1      # nobody knows how high the bed stands
    w.v['home_flag'] = 7; assert again(w, q).run() == DONE and len(w.started) == 2 and plates(w) == ['clean'] * 2
def test_run_clean_forgets_the_last_print(tmp_path):
    w, q, r = make(tmp_path, 1); w.person = careful(w); r.run(); q.add(file3mf(tmp_path / 'late.gcode.3mf'), G.LIMITS); assert r.run(True) == DONE and w.rail == 0 and plates(w) == ['clean'] * 2
@pytest.mark.parametrize('wait,asks', [(300, 0), (3000, 0), (4000, 1)])
def test_a_plate_leaves_by_itself_only_within_an_hour(tmp_path, wait, asks):
    w, q, r = make(tmp_path, 2); r.eyes = lambda k, p: (True, 'Astra: yes'); w.photo = lambda: JPG(w); up = w.upload; w.upload = lambda *a: (up(*a), len(w.uploaded) == 2 and w.sleep(wait)); assert r.run() == DONE and kinds(w).count('begin') == 1 + asks
def test_a_job_added_while_another_one_prints(tmp_path):
    w, q, r = make(tmp_path, 1); done = []; w.hook = lambda: w.t > 60 and not done and done.append(Store(q.folder).add(file3mf(tmp_path / 'late.gcode.3mf'), G.LIMITS))
    assert r.run() == DONE and w.started[1:] == done and [j['id'] for j in q.d['jobs']] == [1, 2] and not q.new() and w.rail == 1
# ---- the bed cools down, and the way out
def test_a_warm_bed_moves_nothing(tmp_path):
    w, q, r = make(tmp_path, 2); g = w.gcode; warm = []; w.gcode = lambda t: ('G1' in t and w.started and warm.append(w.v['bed_temper']), g(t)); assert r.run() == DONE and max(warm) <= 45 and len(w.started) == 2 and w.t > 350
def test_a_bed_that_stays_warm_ends_the_night(tmp_path):
    w, q, r = make(tmp_path, 2); w.hook = lambda: w.started and w.v.update(bed_temper=60.); assert 'does not cool down' in r.run() and len(w.started) == 1 and w.Z == 118 and w.t < 4 * 3600
@pytest.mark.parametrize('flag', [3, 0, None, 'x'])
def test_a_printer_that_no_longer_knows_its_height_moves_nothing(tmp_path, flag):
    """The motors were released after the print (home_flag). Everything else is as it should be."""
    w, q, r = make(tmp_path, 2); w.hook = lambda: w.v['gcode_state'] == 'FINISH' and w.v.update(home_flag=flag); assert 'not homed' in r.run() and len(w.started) == 1 and w.Z == 118 and not w.sent
# ---- room for finished plates, and blanks
def test_no_blanks_left_waits_and_asks_again(tmp_path):
    w, q, r = make(tmp_path, 2, blanks=0); t = []
    def hook():
        if w.t > 1500 and not t: assert w.Z == 118 and len(w.started) == 1 and not q.d['ask'] and 'no blanks' in q.d['note'] and not w.sent; t.append(w.t); w.blanks = 5; Store(q.folder).correct(blanks=5)
    w.hook = hook; assert r.run() == DONE and w.blanks == q.d['blanks'] == 4 and kinds(w).count('begin') == 2 and '5 blanks' in w.asked[2][2]
@pytest.mark.parametrize('sensor', [True, False])
def test_either_the_switch_or_the_count_is_enough_to_stop_before_a_full_track(tmp_path, sensor):
    w, q, r = make(tmp_path, 4, places=2)
    def hook():
        if not sensor: w.force['full'] = False
        elif w.rail == 2 and q.d['rail'] == 2 and not q.d['phase']: q.set(rail=0)
        if w.t > 3000: raise Enough
    w.hook = hook
    with pytest.raises(Enough): r.run()
    assert w.rail == 2 and len(w.started) == 3
def test_full_track_waits_until_a_person_has_cleared_it_and_said_so(tmp_path):
    w, q, r = make(tmp_path, 4, places=2); t = []
    def hook():
        if w.t > 1500 and w.rail == 2: w.rail = 0; t.append(w.t)      # taken off, but nothing said yet
        if w.t > 2500 and len(t) == 1: assert len(w.started) == 3 and w.bed == 'dirty' and w.Z == 118 and not q.d['ask'] and 'full' in q.d['note']; t.append(w.t); Store(q.folder).correct(rail=0)
    w.hook = hook; assert r.run() == DONE and len(w.started) == 4 and w.rail == q.d['rail'] == 1 and w.t > 2500 and kinds(w).count('begin') == 4
def test_a_count_said_while_plates_move_has_to_be_said_again(tmp_path):
    w, q, r = make(tmp_path, 3); n = []
    def hook():
        if q.d['phase'] == 'out' and not n: n.append(w.t); Store(q.folder).correct(rail=0)
        if n and w.t > 1500 and len(n) == 1: assert len(w.started) == 2 and q.d['rail'] == 3 and q.d['blanks'] == 0; n.append(1); s = Store(q.folder); s.correct(rail=1); time.sleep(.02); s.correct(blanks=8)
    w.hook = hook; assert r.run() == DONE and len(w.started) == 3 and w.rail == q.d['rail'] == 2 and q.d['blanks'] == w.blanks == 7 and len(n) == 2
def test_a_note_is_taken_in_once_and_in_order(tmp_path):
    import shutil
    q = Store(str(tmp_path / 'q')); q.correct(rail=3); a = q._notes('count')[0]; shutil.copy(a, a + '.x'); q.notes(); assert q.d['rail'] == 3 and not q._notes('count'); q.set(rail=4); os.rename(a + '.x', a); q = Store(q.folder); q.notes(); assert q.d['rail'] == 4 and not q._notes('count')
    for n in (1, 2, 0): q.correct(rail=n); time.sleep(.02)
    q.notes(); assert q.d['rail'] == 0
# ---- the program itself
def test_program_restarted_in_the_middle_of_a_print(tmp_path):
    def boom():
        if w.t > 80: raise Crash
    w, q, r = make(tmp_path); w.hook = boom
    with pytest.raises(Crash): r.run()
    w.hook = lambda: None; q2 = Store(q.folder); r2 = again(w, q2); assert status(q2)[0] == 'printing' and 'still marked' in r2.run(True)
    assert r2.run() == DONE and len(w.started) == 3
def test_a_print_that_ended_while_nobody_watched_is_not_fresh(tmp_path):
    def boom():
        if w.t > 80: raise Crash
    w, q, r = make(tmp_path / 'a', 2); w.hook = boom
    with pytest.raises(Crash): r.run()
    w.hook = lambda: None; w.sleep(4000); z = w.Z; w.asked.clear(); n = []; w.person = lambda a: (n.append((a['kind'], w.Z)), True)[1]; assert again(w, Store(q.folder)).run() == DONE and n[0] == ('begin', z) and len(w.started) == 2
def test_saving_while_somebody_reads(tmp_path):
    import threading
    q = Store(str(tmp_path / 'q')); q.save(); f = open(q.path); threading.Timer(.3, f.close).start(); q.set(note='x'); assert Store(q.folder).d['note'] == 'x'
# ---- without printing, and the trial
@pytest.mark.parametrize('what', ['ok', 'no', 'touched'])
def test_exchange_without_printing_tries_the_second_half_as_well(tmp_path, what):
    w, q, r = make(tmp_path, 0); n = []
    def person(a):
        n.append(a['kind'])
        if a['kind'] == 'clean' and what == 'touched': w.pulse['left'] = w.t + .3; hold(w, 1)
        return not (a['kind'] == 'clean' and what == 'no')
    w.person = person
    if what == 'ok': r.test(); assert w.Z == 100 and w.bed == 'clean' and q.d['phase'] == '' and q.d['halt'] == ''
    else:
        with pytest.raises(Halt, match=dict(no='said no', touched='something moved')[what]): r.test()
        assert q.d['phase'] == 'look' and q.d['halt']
    assert n == ['begin', 'bare', 'clean'] and not w.started and not bad(w)
def test_trial_prints_one_file_without_changer(tmp_path):
    w, q, r = make(tmp_path, 1); long = q.add(file3mf(tmp_path / ('n' * 60 + '.gcode.3mf')), G.LIMITS); w.fault['net'] = 1; w.start = lambda n, e, j: (w.started.append(j), setattr(w, 'job', j), setattr(w, 't0', w.t))
    n = r.trial(file3mf(tmp_path / 't.gcode.3mf')); assert w.started == [n] and len(n) == len(long) and w.uploaded == [n + '.gcode.3mf'] and status(q) == ['waiting'] * 2 and q.d['bed'] == '' and not [f for f in os.listdir(q.folder) if 'trial' in f] and not w.sent
    w.fault['error'] = 5
    with pytest.raises(Halt, match='error 5'): r.trial(file3mf(tmp_path / 't.gcode.3mf'))

"""The second witness: how old an answer may be, a "no", pictures and Astra."""
import json, os, re, pytest
from kit import *
@pytest.mark.parametrize('kind', ['begin', 'bare', 'clean'])
def test_an_answer_is_about_now(tmp_path, kind):
    """Somebody has said "no hand in the machine", then the network is away for half an hour. Nothing moves without a new answer."""
    w, q, r = make(tmp_path, 0); asked = []; key = 'silent' if kind == 'begin' else 'net'; end = []; o = record(w, q); at = []; put = o.append; g = w.gcode; w.gcode = lambda t: (at.append(w.t), g(t))
    def person(a):
        asked.append((a['kind'], w.t))
        if a['kind'] == kind and not end: end.append(w.t + 1800); w.fault[key] = 1
        return True
    def hook():
        if end and w.t > end[0]: w.fault[key] = None
    w.person = person; w.hook = hook; r.test(); k = [t for q_, t in asked if q_ == kind]
    assert len(k) == 2 and k[1] > k[0] + 1700 and not [t for t in at if k[0] < t < k[1]] and w.bed == 'clean' and w.rail == 1
def test_a_hand_has_ten_seconds_after_begin_and_a_look_is_followed_at_once(tmp_path):
    """After a look at the bed nothing waits: the question has said so."""
    from x1cqueue.eyes import PERSON
    assert all('AT ONCE' in PERSON[k] for k in ('bare', 'clean')) and 'no print starts' in PERSON['dry']; w, q, r = make(tmp_path, 2); a = []; first = []; w.person = lambda x: (a.append((w.t, x['kind'])), True)[1]; old = w.gcode
    def gcode(t): 'G1 ' in t and len(first) < len(a) and first.append(w.t); old(t)
    w.gcode = gcode; assert r.run() == DONE and [k for _, k in a] == ['begin', 'clean', 'begin', 'bare', 'clean'] and first[0] - a[0][0] >= 10 and first[2] - a[2][0] >= 10 and first[3] - a[3][0] < 5
@pytest.mark.parametrize('kind', ['bare', 'clean'])
@pytest.mark.parametrize('what,why', [('screen', 'something else has moved the printer'), ('left', 'something moved at the switches'), ('other', 'somebody else')])
def test_something_happens_while_a_question_is_open(tmp_path, kind, what, why):
    def person(a):
        if a['kind'] == kind and w.started:
            if what == 'screen': w.v['stg_cur'] = 0
            if what == 'other': w.v['subtask_name'] = 'other'
            if what == 'left': w.pulse['left'] = w.t + .3; hold(w, 1)
        return True
    w, q, r = make(tmp_path, 2); w.person = person; assert why in r.run() and len(w.started) == 1
@pytest.mark.parametrize('how', ['read late', 'typed late'])
@pytest.mark.parametrize('kind', ['begin', 'bare', 'clean'])
def test_an_ok_is_as_old_as_its_number(tmp_path, kind, how):
    """The answer was right and in time, but then the computer slept, or the line to the window did. The plate is dirty by then."""
    w, q, r = make(tmp_path, 2); eye = careful(w); told = {}; n = []; old = q.answered; ids = []; moved = []; g = w.gcode
    def person(a):
        if a['id'] in told: return None
        ids.append((a['id'], a['kind'])); ok = eye(a)
        if a['kind'] == kind and w.started and not n or kind == 'begin' and not n:
            n.append(w.t)
            if how == 'typed late': told[a['id']] = w.t; return None
        return ok
    def answered(id):
        if how == 'typed late' and id in told and w.t > told[id] + 219: q.answer(id, True)
        a = old(id)
        if a and n and len(n) == 1 and how == 'read late': n.append(w.t); w.sleep(219)
        return a
    def hook():
        if n and w.t > n[0] + 100 and len(n) < 3: n.extend([0] * (3 - len(n))); w.bed = 'dirty'
    w.gcode = lambda t: ('G1 ' in t and moved.append(w.t), g(t)); w.hook = hook; w.person = person; q.answered = answered; o = r.run(); assert len(n) == 3
    if kind == 'begin': assert o == DONE and plates(w) == ['clean'] * 2 and [k for _, k in ids][:2] == ['begin'] * 2 and moved[0] > n[0] + 219
    else: assert 'said no' in o and len(w.started) == 1 and [k for _, k in ids][-2:] == [kind] * 2 and ids[-1][0] != ids[-2][0] and not [t for t in moved if t > n[0] + 60]
@pytest.mark.parametrize('kind', ['begin', 'clean'])
@pytest.mark.parametrize('thinks,good', [(55, True), (70, False)])
def test_a_number_is_good_for_a_minute(tmp_path, kind, thinks, good):
    w, q, r = make(tmp_path, 1); first = {}
    def person(a):
        t = first.setdefault(a['id'], w.t) if a['kind'] == kind else 0
        return True if w.t >= t + (thinks if len(first) == 1 and t else 1) else None
    w.person = person; assert r.run() == DONE and len(first) == (1 if good else 2) and len(w.started) == 1
def test_a_yes_needs_the_number_and_a_no_does_not(tmp_path, monkeypatch, capsys):
    q = Store(str(tmp_path / 'h')); q.set(ask=dict(id='4827', kind='clean', text='?'))
    for text, yes in (('ok 4827', True), (' OK  4827 ', True), ('ok', None), ('ok 1234', None), ('okay', None), ('', None), ('4827', None)): typed(monkeypatch, q, text + '\n'); assert q.answered('4827') == dict(yes=yes) and q.answered('4827') is None and not q.refused(), text
    for text in ('no 4827', ' NO', 'no thanks', 'ok 4827\nno', 'no\nok 4827'): typed(monkeypatch, q, text + '\n'); assert q.refused() and q.calm() and not q.refused(), text; q.answered('4827')
    q.set(ask=None); capsys.readouterr(); typed(monkeypatch, q, '\nok 4827\nno\n'); o = capsys.readouterr().out; assert not q._answers() and 'nothing is being asked' in o and q.refused()
def test_a_number_never_comes_back(tmp_path, monkeypatch):
    """An old "ok" comes in at last, long after its question."""
    w, q, r = make(tmp_path, 1); ids = []; o = record(w, q)
    def person(a):
        if a['id'] in ids: return None
        ids.append(a['id'])
        if len(ids) in (20, 40): return False
        if len(ids) > 1: typed(monkeypatch, q, 'ok %s\n' % ids[len(ids) // 3])
        else: q.answer(a['id'], None)
    w.person = person; assert 'said no' in r.run() and len(ids) == 20; q = Store(q.folder); assert 'said no' in again(w, q).run() and len(ids) == 40 and not o and not w.started
    n = [int(x) for x in ids]; d = [b - a for a, b in zip(n, n[1:])]; assert min(d) >= 1 and len(set(d)) > 5 and n[0] > 1000
def test_a_no_keeps_the_reason_for_the_stop_before(tmp_path):
    w, q, r = make(tmp_path); w.fault['pawls'] = 1; o = r.run(); assert 'did not hold' in o; w.person = lambda a: False
    for _ in range(3): assert r.run() == 'a person has said no. Before that: ' + o == q.d['halt'] and o in w.asked[-1][2]
def test_a_no_during_a_print_ends_the_program_and_not_the_print(tmp_path):
    w, q, r = make(tmp_path, 1); n = []; w.hook = lambda: w.v['gcode_state'] == 'RUNNING' and not n and (n.append(w.t), q.refuse())
    assert 'said no' in r.run() and w.t - n[0] < 1.5 and status(q) == ['printing'] and w.job; m = len(w.asked); assert again(w, q).run() == DONE and status(q) == ['printed'] and len(w.asked) == m and len(w.started) == 1
@pytest.mark.parametrize('phase', ['clear', 'hook', 'out', 'feed', 'up'])
def test_a_no_that_cannot_be_read_stops_as_well(tmp_path, monkeypatch, phase):
    import x1cqueue.runner as U
    w, q, r = make(tmp_path, 2); on = []; o = record(w, q); old = os.listdir; monkeypatch.setattr(U.time, 'sleep', lambda d: None); inject(w, q, phase, lambda: on.append(len(o)), .5, 1 + (phase == 'up'))
    def listdir(p='.'):
        if on and os.path.abspath(p) == os.path.abspath(q.folder): raise PermissionError(13, 'locked')
        return old(p)
    monkeypatch.setattr(U.os, 'listdir', listdir); e = r.run(); assert 'cannot be read' in e and q.d['halt'] == e and len(w.started) == 1 and len(o) == on[0]
# ---- the computer slept
@pytest.mark.parametrize('after', [3, 12, 100])
def test_a_computer_that_sleeps_right_after_a_print_does_not_move_the_bed_when_it_wakes(tmp_path, after):
    w, q, r = make(tmp_path, 2); end = []; moved = []; g = w.gcode
    def sleep(d):
        World.sleep(w, d)
        if not end and w.started and w.v['gcode_state'] == 'FINISH': end.append(w.t)
        if len(end) == 1 and w.t >= end[0] + after: end.append(w.t); World.sleep(w, 7200)
    r.sleep = sleep; w.gcode = lambda t: ('G1 ' in t and len(end) > 1 and moved.append(len(w.asked)), g(t)); w.person = careful(w)
    assert r.run() == DONE and len(w.started) == 2 and kinds(w) == ['begin', 'clean', 'begin', 'bare', 'clean'] and moved[0] == 3
def test_the_finished_print_is_not_forgotten_when_an_answer_was_too_old(tmp_path):
    w, q, r = make(tmp_path, 1); assert r.run() == DONE; name = q.d['bed']; q.add(file3mf(tmp_path / 'more.gcode.3mf'), G.LIMITS); r = again(w, q); n = []
    def person(a):
        if a['kind'] == 'begin': n.append((w.t, a['text'], q.d['bed'], q.d['phase']))
        return True
    w.person = person; w.hook = lambda: n and w.fault.update(net=1 if n[0][0] + 5 < w.t < n[0][0] + 93 else None); assert r.run() == DONE and len(w.started) == 2 and len(n) == 2 and all(name in t and b == name and not p for _, t, b, p in n) and w.rail == 1
# ---- pictures and Astra
def test_eyes_that_see_run_the_queue_without_a_person_after_the_first_look(tmp_path):
    w, q, r = make(tmp_path); seen = []; w.photo = lambda: JPG(w)
    def eyes(kind, p): seen.append((kind, w.Z, open(p, 'rb').read())); return (w.bed is None and w.hung is None if kind == 'bare' else w.bed == 'clean'), 'Astra: ...'
    r.eyes = eyes; w.person = careful(w); assert r.run() == DONE and kinds(w) == ['begin'] and plates(w) == ['clean'] * 3 and [k for k, _, _ in seen] == ['clean', 'bare', 'clean', 'bare', 'clean'] and {(k, z) for k, z, _ in seen} == {('clean', 100.), ('bare', 175.)} and seen[0][2].startswith(b'\xff\xd8picture')
def test_a_camera_that_hangs_is_no_witness(tmp_path):
    def eyes(k, p):
        if not p: raise Away('no picture')
        return True, ''
    w, q, r = make(tmp_path / 'a', 2); w.photo = lambda: b'\xff\xd8the same'; r.eyes = eyes; assert r.run() == DONE and kinds(w) == ['begin', 'clean', 'bare', 'clean']
    w, q, r = make(tmp_path / 'b', 2); w.photo = lambda: JPG(w); r.eyes = eyes; assert r.run() == DONE and kinds(w) == ['begin']
def test_an_old_picture_that_comes_again_is_no_witness(tmp_path):
    """The camera plays its pictures once more from the beginning. All of them are true, only not now."""
    w, q, r = make(tmp_path, 2); L = [b'c1', b'c2', b'b1', b'b2', b'c1', b'c2']; w.photo = lambda: b'\xff\xd8' + (L.pop(0) if L else b'c2'); w.person = careful(w); inject(w, q, 'up', lambda: w.late.append((w.t + 14, lambda: setattr(w, 'bed', 'crooked'))), n=2); r.eyes = lambda k, p: (True, 'Astra: yes') if p else (_ for _ in ()).throw(Away('no picture'))
    assert 'said no' in r.run() and plates(w) == ['clean'] and kinds(w) == ['begin', 'clean']
def test_eyes_that_say_no_stop_and_eyes_that_cannot_say_ask_a_person(tmp_path):
    w, q, r = make(tmp_path / 'a'); w.photo = lambda: JPG(w); r.eyes = lambda k, p: (k != 'bare', 'Astra: a part is lying there'); assert 'a part is lying there' in r.run() and len(w.started) == 1 and 'fed' not in w.log
    w, q, r = make(tmp_path / 'b', 1); r.eyes = lambda k, p: (None, 'no picture'); assert r.run() == DONE and kinds(w) == ['begin', 'clean']
@pytest.mark.parametrize('takes', [15, 44, 50, 220])
@pytest.mark.parametrize('kind', ['bare', 'clean'])
def test_an_answer_is_as_old_as_its_picture(tmp_path, kind, takes):
    w, q, r = make(tmp_path, 2); shot = []; w.photo = lambda: (shot.append(w.t), JPG(w))[1]; start = w.start; begun = []; g = w.gcode; n = []
    r.eyes = lambda k, p: (w.sleep(takes if k == kind and w.started else 10), (True, 'Astra: yes'))[1]; w.start = lambda *a: (begun.append(w.t - shot[-1]), start(*a)); w.gcode = lambda m: (q.d['phase'] == 'low' and 'G1' in m and begun.append(w.t - shot[-1]), g(m))
    w.person = lambda a: (n.append(a['kind']), shot.append(w.t), True)[2]; assert r.run() == DONE and len(w.started) == 2 and max(begun) < 90 and n == ['begin'] + [kind] * (takes > 45)
HEAD = "import json, sys; a = sys.argv; o = a[a.index('--output-last-message') + 1]; p = sys.stdin.read(); assert 'X1 Carbon' in p and '%s' in p and a.count('--image') == 2; "
@pytest.mark.parametrize('do,want', [("open(o, 'w').write(json.dumps(dict(seen='x', answer='yes')))", True), ("open(o, 'w').write(json.dumps(dict(seen='a part', answer='no')))", False), ("open(o, 'w').write(json.dumps(dict(seen='dark', answer='unsure')))", None),
    ("open(o, 'w').write('yes')", 'usable'), ("pass", 'usable'), ("sys.exit('no login')", 'no login'), ("open(o, 'w').write(json.dumps(['yes']))", 'usable')])
def test_astra_is_asked_and_only_a_clear_yes_counts(tmp_path, do, want):
    from x1cqueue.eyes import ASK, astra
    from x1cqueue.eyes import KEPT
    p = tmp_path / 'look.jpg'; p.write_bytes(b'\xff\xd8')
    for kind in ASK:
        f = astra([sys.executable, '-c', HEAD % ASK[kind][:30] + do], folder=str(tmp_path)); assert f(kind, str(p))[0] is None and 'photo keep ' + kind in f(kind, str(p))[1]; (tmp_path / (KEPT % kind)).write_bytes(b'\xff\xd8')      # without an example to compare with a person is asked
        if isinstance(want, str):
            with pytest.raises(Away, match=want): f(kind, str(p))
        else: assert f(kind, str(p))[0] is want
def test_astra_without_picture_or_program_says_nothing(tmp_path):
    from x1cqueue.eyes import ASK, KEPT, astra
    for k in ASK: (tmp_path / (KEPT % k)).write_bytes(b'\xff\xd8')
    for cmd, p in (([sys.executable, '-c', ''], ''), (['no-such-program-x1c'], str(tmp_path / 'x.jpg'))):
        with pytest.raises(Away): astra(cmd, folder=str(tmp_path))('bare', p)
    with pytest.raises(Away, match='cannot be asked'): astra([sys.executable, '-c', 'import time; time.sleep(60)'], 1, str(tmp_path))('bare', str(tmp_path / 'x.jpg'))

"""A second program gives the printer one order: a move, or a start that comes a while later. The printer's answer to it goes to everybody, so the queue knows, and from then on nothing may move, no hand may be
let in, and nothing may forget it, until a person says that it is over (review 11 of the software). While our own print runs, nothing of ours can move: there the queue stops at its end."""
import pytest
import x1cqueue.__main__ as M
from kit import *
from test_cli import C, cli, hears
from x1cqueue.printer import Printer, hands
from x1cqueue.runner import closed, off
import json
def row(tmp_path, camera, n=2):
    w, q, r = make(tmp_path, n); w.person = careful(w); f = careful(w); w.photo = lambda: b'x%d' % int(w.t * 10)
    if camera: r.eyes = lambda k, p: (f(dict(kind=k, text='')), 'Astra')
    return w, q, r
def second(w, q, kind, when, d=90., echo=True):
    """The order at the first moment for which when() is true. A start begins d seconds later: that homes the bed."""
    n = []
    def begin():
        if w.job: w.late.append((w.t + 5, begin)); return              # a printer does not print two things at once: it comes after ours, the worst that can happen
        n.append((w.x, q.d['note'])); w.v.update(gcode_state='RUNNING', subtask_name='stranger'); w.todo[:] = [('Z', 20., 10.)]
    def hook():
        if n or not when(): return
        n.append((w.t, w.job, w.x)); w.foreign = kind if echo else ''
        if kind == 'project_file': w.late.append((w.t + d, begin))
        else: w.todo += [('Z', 20., 10.)]
    w.hook = hook; return n
@pytest.mark.parametrize('camera', [False, True])
@pytest.mark.parametrize('kind', ['project_file', 'gcode_line'])
@pytest.mark.parametrize('part', range(4))
def test_one_order_at_any_moment_of_a_row(tmp_path, part, kind, camera):
    for t in range(1 + 7 * part, 340, 28):
        w, q, r = row(tmp_path / str(t), camera); n = second(w, q, kind, lambda: w.t > t); o = r.run(); k = len(w.started)
        if o == DONE: assert not n, (t, o); continue
        assert 'nother program has given the printer an order' in o and kind in o and q.d['other'] == kind and q.d['note'].startswith('HANDS OFF'), (t, o)
        assert w.t - n[0][0] < 25 or n[0][1], (t, w.t - n[0][0])      # at once, unless our own print goes on: then at its end
        x = w.x; w.sleep(200); assert w.x == x and len(w.started) == k and w.ch.goal is None and hands(w, *q.ordered()).startswith('HANDS OFF'), t
        w.foreign = ''; r = again(w, Store(q.folder)); assert 'nother program' in r.run(True) and w.x == x and len(w.started) == k, t      # also after a restart, and "clean" does not take it back
@pytest.mark.parametrize('camera', [False, True])
@pytest.mark.parametrize('d', [40, 90, 130, 400])
@pytest.mark.parametrize('when', ['cools', 'warns', 'asks', 'first', 'full', 'blanks'])
def test_the_start_of_another_program_finds_the_ladder_parked(tmp_path, when, d, camera):
    """It was one line in the log. The next "ok" brought the ladder into the chamber, and the other print began."""
    w, q, r = row(tmp_path, camera)
    if when == 'blanks': w, q, r = row(tmp_path / 'b', camera, 3); w.blanks = 1; q.set(blanks=1)
    if when == 'full': w, q, r = row(tmp_path / 'f', camera, 3); w.places = r.places = 1
    text = dict(cools='as soon as the bed', warns='10 s', full='the track is full', blanks='no blanks are left').get(when)
    n = second(w, q, 'project_file', lambda: (w.t > 1 if when == 'first' else w.started and not w.job and (text in q.d['note'] if text else q.d['ask'] or camera and '10 s' in q.d['note'])), d)
    k = w.t; o = r.run(); s = len(w.started); assert 'nother program' in o and n and w.t - n[0][0] < 25 and abs(w.x - P) < 3; w.sleep(d + 30); assert len(n) == 2 and abs(n[1][0] - P) < 3 and n[1][1].startswith('HANDS OFF') and len(w.started) == s
    with pytest.raises(Halt, match='still busy'): closed(q, w)
    w.v.update(gcode_state='FAILED'); w.foreign = ''; w.todo.clear(); closed(q, w); assert not q.d['other'] and hands(w, *q.ordered()).startswith('AT REST') and 'somebody else' in again(w, q).run() + 'somebody else' * (when == 'first')
@pytest.mark.parametrize('restart', [False, True])
@pytest.mark.parametrize('before', [20, 2, -.5])
def test_a_move_that_is_ordered_near_the_end_of_our_print_stays_open(tmp_path, before, restart):
    """Found by a reviewer: the end of our print dropped it, and "still" said AT REST before it came. A plain "run" even took back what was written down."""
    w, q, r = row(tmp_path, False, 1); n = []; w.report = lambda: (w.sleep(1), dict(w.v))[1]
    def hook():
        if w.job and w.t > w.t0 + w.lasts - before or before < 0 and w.started and not w.job:
            if not n: n.append(w.t); w.foreign = 'gcode_line'; restart and before > 0 and q.refuse()
    w.hook = hook; o = r.run()
    if restart and before > 0: assert 'said no' in o and q.d['other']; w.foreign = ''; q = Store(q.folder); o = again(w, q).run()
    assert n and 'nother program' in o and status(q) == ['printed'] and q.d['other'] == 'gcode_line' and hands(w, *q.ordered()).startswith('HANDS OFF')
def test_a_second_order_does_not_hide_a_start(tmp_path):
    w, q, r = make(tmp_path, 0); q.strange('gcode_line'); q.strange('project_file'); q.strange('gcode_line'); assert Store(q.folder).d['other'] == 'project_file'
def test_only_a_person_or_the_plug_takes_it_back(cli, monkeypatch):
    w = cli.w; hears(w, monkeypatch); w.bed = None; assert 'no order' in cli('closed')[1]['error']; Store(M.HOME).strange('project_file')
    for c in ('bed 150', 'exchange', 'run', 'run --clean', 'still', 'photo'):
        o = cli(*c.split())[1]; assert c == 'photo' or (o.get('now') or o.get('error')).startswith(('HANDS OFF', 'Another')) and Store(M.HOME).d['other'], c
    assert 'nother program' in cli('ladder', 'in', '--alone')[1]['error'] and w.Z == 118; w.v.update(gcode_state='RUNNING'); assert 'busy' in cli('closed')[1]['error']; w.v.update(gcode_state='IDLE')
    assert cli('closed')[0] == 0 and not Store(M.HOME).d['note'].startswith('HANDS OFF') and cli('still')[1]['now'].startswith('AT REST') and cli('bed', '150')[0] == 0; Store(M.HOME).strange('gcode_line'); w.v.update(home_flag=3); assert cli('off')[0] == 0 and not Store(M.HOME).d['other']
def test_an_order_at_the_very_end_of_a_command_is_not_followed_by_ok(cli, monkeypatch):
    """The command was over when it came, but its "ok" would let a hand in."""
    w = cli.w; hears(w, monkeypatch); w.bed = None; b = M.bed; monkeypatch.setattr(M, 'bed', lambda *a, **k: (b(*a, **k), setattr(w, 'foreign', 'project_file'))[0]); c, o = cli('bed', '150')
    assert c == 1 and 'project_file' in o['error'] and o['now'].startswith('HANDS OFF') and Store(M.HOME).d['other'] == 'project_file'
@pytest.mark.parametrize('when', ['the last question', 'closing'])
@pytest.mark.parametrize('words', ['exchange --steps', 'bed 150', 'still', 'run', 'closed', 'off'])
def test_an_order_that_is_heard_while_a_command_ends_is_written_down(cli, monkeypatch, tmp_path, words, when):
    """Astra, review 6: a "no" at the step "grip", and while the answer was put together another program ordered a print. It was heard, and lost with the connection: AT REST, now and at the next "still"."""
    w = cli.w; hears(w, monkeypatch); w.bed = 'dirty'; cli('blanks', '3'); w.sleep(1); q = lambda: Store(M.HOME); w.v['bed_temper'] = 25.; n = []
    def hear(): n.append(1) or len(n) > 1 or setattr(w, 'foreign', 'project_file')
    if words == 'closed': q().strange('gcode_line')
    if words == 'off': q().set(move=203); w.v['home_flag'] = 3
    w.person = lambda a: 'grip' not in a['text'] and a['kind'] != 'bare'
    if when == 'closing': w.close = hear
    else:
        h = M.hands; monkeypatch.setattr(M, 'hands', lambda *a: (h(*a), hear())[0])
    c, o = cli(*words.split())
    if n: assert w.foreign and o['now'].startswith('HANDS OFF') and 'ok' not in o and o.get('stopped') != DONE and q().d['other'] == 'project_file', o
    w.close = lambda: None; w.foreign = ''; assert not n or cli('still')[1]['now'].startswith('HANDS OFF'); assert n or when != 'closing' and words in ('bed 150', 'run', 'closed', 'off')
@pytest.mark.parametrize('at', ['the last question', 'closing'])
def test_a_ctrl_c_while_a_command_ends_loses_nothing(cli, monkeypatch, at):
    """Found by a reviewer, with a real connection: closing it takes a second, and a Ctrl+C in it (who would not, after that warning) forgot the order. A real interrupt, as the system sends it."""
    import signal
    w = cli.w; hears(w, monkeypatch); w.bed = None; stop = lambda: signal.raise_signal(signal.SIGINT); g = w.gcode; w.gcode = lambda t: (g(t), 'G1 ' in t and setattr(w, 'foreign', 'project_file'))
    if at == 'closing': w.close = stop
    else: h = M.hands; monkeypatch.setattr(M, 'hands', lambda *a: (stop(), h(*a))[1])
    c, o = cli('bed', '200'); assert c == 1 and o['now'].startswith('HANDS OFF, the plate') and Store(M.HOME).d['other'] == 'project_file'; w.foreign = ''; w.close = lambda: None; assert cli('still')[1]['now'].startswith('HANDS OFF')
    with pytest.raises(KeyboardInterrupt): stop()                     # and afterwards it works as always
def test_an_order_during_our_print_is_written_down_at_once(tmp_path):
    """The row ends only after the print. Until then the window may be closed, or the computer may stop."""
    w, q, r = make(tmp_path, 1); w.person = careful(w); n = []
    def hook():
        if w.job and w.t > w.t0 + 30: w.foreign = w.foreign or 'gcode_line'
        if w.job and w.t > w.t0 + 33: n.append(Store(q.folder).d['other']); raise Crash
    w.hook = hook
    with pytest.raises(Crash): r.run()
    assert n == ['gcode_line']
@pytest.mark.parametrize('what', ['bed', 'start'])
def test_nothing_goes_out_behind_an_order_that_came_during_the_last_look_at_the_board(tmp_path, what):
    """Astra, review 6: the last look at the printer was over, the board took 0.2 s to answer. Our start followed the other program's move, and printed on a bed without its plate."""
    w, q, r = make(tmp_path, 1); w.person = careful(w); g = w.go; n = []; sent = []; p = w.put; w.put = lambda t: ('G1 ' in t and sent.append(t), p(t))
    def go(x):
        if x == 'look' and not n and (what == 'bed' and q.d['move'] or q.d['pending']): n.append(len(sent)); w.foreign = 'gcode_line'
        return g(x)
    w.go = go
    if what == 'bed':
        w.bed = None
        with pytest.raises(Halt, match='another program'): bed(q, w, 245, board=w, sleep=w.sleep, clock=w.clock)
        assert n and len(sent) == n[0] and not q.d['move']
    else: assert 'nother program' in r.run() and n and not w.started and status(q) == ['waiting'] and not q.d['pending'] and q.d['other'] == 'gcode_line'
def test_the_real_way_out_is_closed_too():
    p = Printer('h', 's', 'c'); o = []; t = []; p.c = type('C', (), dict(publish=lambda s, *a, **k: o.append(a)))(); p.warn = t.append; say = lambda c: p.feed(json.dumps(dict(print=dict(command=c, sequence_id='1', result='success')))); say('gcode_line'); say('gcode_line')
    assert t[0].startswith('HANDS OFF') and 'plug' in t[0]            # at once, from the thread that listens
    for f in (lambda: p.gcode('G1 Z100'), lambda: p.start('a', 'b', 'c')):
        with pytest.raises(Halt, match='another program'): f()
    assert not o; p._pub('pushing', command='pushall'); assert o      # questions still go out
def test_nothing_is_heard_between_the_last_look_and_the_sending(monkeypatch):
    """Astra, review 7: the listener is a thread of its own. It heard the other order and gave the warning while ours was being put into words, and ours went out behind it."""
    import threading, time
    for hold in ('json', 'publish'):
        p = Printer('h', 's', 'c'); o = []; at = threading.Event(); foreign = json.dumps(dict(print=dict(command='project_file', sequence_id='1', result='success'))).encode(); p.warn = lambda t: o.append('warned')
        class C:
            def publish(s, *a, **k):
                if hold == 'publish': at.set(); time.sleep(.2)
                o.append('sent')
        p.c = C(); import x1cqueue.printer as X; d = json.dumps
        def words(x):
            if hold == 'json': at.set(); time.sleep(.2)
            return d(x)
        monkeypatch.setattr(X.json, 'dumps', words); t = threading.Thread(target=lambda: (at.wait(5), p.feed(foreign))); t.start()
        try: p._pub('print', command='gcode_line', param='G1 Z245')
        except Halt: o.append('refused')
        t.join(); monkeypatch.setattr(X.json, 'dumps', d); assert o == (['warned', 'refused'] if hold == 'json' else ['sent', 'warned'])
def test_only_one_word_about_hands_after_a_stop(cli, monkeypatch):
    """Astra, review 7: the listener had warned, and then the window said AT REST once more before the true answer."""
    w = cli.w; hears(w, monkeypatch); w.bed = 'dirty'; w.person = lambda a: False; f = file3mf(M.HOME + '/a.gcode.3mf'); cli('add', f); c, o = cli('run'); assert 'said no' in o['stopped'] and o['now'].startswith('AT REST') and cli.all.count('AT REST') == 1 and cli('status')[1]['note'] == o['now']
def test_a_move_of_another_program_before_our_print_has_begun(tmp_path):
    """Astra, review 6: the plate left the bed, our print began 40 s later without it, and the first word came at its end."""
    w, q, r = make(tmp_path, 1); w.person = careful(w); w.start = lambda n, e, j: (w.started.append(j), w.late.append((w.t + 40, lambda: (setattr(w, 'job', j), setattr(w, 't0', w.t)))), w.late.append((w.t + .2, lambda: (n_.append(w.t), w.other('G90\nG1 Z245 F600')))))
    n_ = []; o = r.run(); assert 'nother program' in o and w.t - n_[0] < 3 and not w.job and q.d['pending'] and q.d['other'] and 'has not begun' in q.d['note'] and 'plug' in q.d['note']
def test_a_file_that_cannot_be_read_while_a_command_ends(cli, monkeypatch):
    """Found by a reviewer: the reading error took the place of the whole answer, and nothing was said about hands."""
    w = cli.w; hears(w, monkeypatch); w.bed = 'dirty'; w.person = lambda a: False; cli('add', file3mf(M.HOME + '/a.gcode.3mf')); S = M.Store; e = M.ending
    def ending(*a):
        def no(f): raise PermissionError('locked')
        M.Store = no
        try: return e(*a)
        finally: M.Store = S
    monkeypatch.setattr(M, 'ending', ending); c, o = cli('run'); assert 'said no' in o['stopped'] and o['now'].startswith('HANDS OFF') and 'locked' in o['now']
def test_a_new_move_takes_the_old_note_away(cli, monkeypatch):
    """Found by a reviewer: "status" showed AT REST from the last stop while the bed moved."""
    w = cli.w; hears(w, monkeypatch); w.bed = None; Store(M.HOME).set(note='AT REST: x'); g = w.gcode; n = []; w.gcode = lambda t: ('G1 ' in t and n.append(Store(M.HOME).d['note']), g(t))[1]; assert cli('bed', '150')[0] == 0 and n[0] == ''; Store(M.HOME).set(note='AT REST: x'); Store(M.HOME).strange('gcode_line'); assert cli('status')[1]['note'] == ''
def test_the_printers_own_screen(tmp_path):
    """A print that is started there tells us nothing before it begins. AT REST says so."""
    w, q, r = make(tmp_path, 0); assert 'at its own screen' in hands(w, *q.ordered()) and 'this queue has ordered' in hands(w, *q.ordered())

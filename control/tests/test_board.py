"""The board's logic (firmware/changer.py) and the real client (x1cqueue/board.py) at a made-up serial port. test_uno.py runs the compiled program."""
import pytest
from kit import *
from changer import EXIT, FULL, LEFT, OUT, PARK, RIGHT, Changer
from uno import Port, Twin
from x1cqueue import board as X
from x1cqueue.change import look, travel, unchanged
def ask(u, what, n): return u.run(2, '%08x %s*%s\n' % (n, what, X.check('%08x %s' % (n, what)))).split()
@pytest.fixture
def line(monkeypatch):
    u = Twin(); p = Port(u); opened = []; monkeypatch.setattr(X.Board, '_serial', lambda s, port: (opened.append(port), u.up(), p)[2]); monkeypatch.setattr(X, 'time', p); b = X.Board('COM9'); b.opened = opened; return u, p, b
# ---- the logic
def test_counters_and_bounce():
    c = Changer(); L = [0] * 7; t = 0
    def go(ms, k=None, v=0):
        nonlocal t
        if k is not None: L[k] = v
        for _ in range(ms): t += 1; c.step(t, 0, L)
    go(100); go(10, LEFT, 1); go(50, LEFT, 0); assert c.inp[LEFT].n == 0 and not c.inp[LEFT].v and c.inp[LEFT].since == 1; go(200, LEFT, 1); go(30, LEFT, 0); i = c.inp[LEFT]; assert i.n == 1 and not i.v and i.last == 200 and t - i.since < 20
    c.step(t + 101, 0, L); assert c.gaps == 1 and all(i.since == t + 101 for i in c.inp)
@pytest.mark.parametrize('x,force,what,error', [(0., {}, 'I', 3), (P, {}, 'O', 3), (P, {}, 'P', 3), (P, {}, 'H', 3), (120., {}, 'H', 3), (S, {}, 'H', 3), (0., {LEFT: 1}, 'H', 4), (0., {}, 'H', 0), (120., {}, 'I', 3), (120., {}, 'O', 3), (S, {}, 'P', 3), (P, {OUT: 1}, 'I', 3), (0., {PARK: 1}, 'O', 3), (0., {LEFT: 1}, 'O', 4), (0., {RIGHT: 1}, 'O', 4), (0., {LEFT: 1, RIGHT: 1}, 'P', 0), (0., {EXIT: 1, FULL: 1}, 'O', 0), (P, {}, 'I', 0), (S, {}, 'I', 0)])
def test_the_ladder_starts_only_from_its_ends(x, force, what, error):
    u = Twin(); u.x = x; u.force = force; ask(u, '?', 1); u.run(50); r = ask(u, what, 2); assert int(r[2]) == error; a = u.x; u.run(400); assert (abs(u.x - a) > .5) == (not error)
def test_every_way_ends_at_its_switch_and_slowly():
    u = Twin(); ask(u, '?', 1)
    for n, (what, x) in enumerate((('I', 0), ('H', 8), ('O', S), ('I', 0), ('P', P)), 2):
        ask(u, what, n); v = []
        for i in range(200):
            a = u.x; u.run(100); v.append(abs(u.x - a) * 10); r = ask(u, '?', 100 * n + i)
            if r[6] == '255': break
        assert r[8] == '16'[what == 'H'] and abs(u.x - x) < 2.6 and max(v) < 26 and v[-2] < 9, (what, u.x, v[-3:])
    assert r[10] == '1'; u.run(1100); assert ask(u, '?', 9999)[10] == '0' and not u.motor      # then the motor has no current
def test_after_the_grip_the_motor_holds_for_a_minute():
    u = Twin(); u.x = 0.; ask(u, '?', 1); ask(u, 'H', 2); u.run(900); ask(u, '?', 3); u.run(400); assert u.c.end == 6
    for i in range(55): u.run(1000); assert ask(u, '?', 10 + i)[10] == '1'
    u.run(6000); assert ask(u, '?', 99)[10] == '0' and not u.motor; ask(u, 'O', 100); u.run(300); assert u.motor and u.c.goal is not None      # a person may have taken longer than that to answer
@pytest.mark.parametrize('why,end', [('jam', 2), ('silence', 4), ('stop', 3), ('left', 5), ('right', 5)])
def test_what_ends_a_way_early(why, end):
    u = Twin(); u.x = 0.; ask(u, '?', 1); ask(u, 'O', 2); u.jam = why == 'jam'; a = None
    for i in range(200):
        if why != 'silence': ask(u, '?', 10 + i)
        if i == 10 and why == 'stop': ask(u, 'X', 5000)
        if i == 10 and why in ('left', 'right'): u.force = {LEFT if why == 'left' else RIGHT: 1}
        u.run(98)
        if u.c.goal is None and a is None: a = u.x
    r = ask(u, '?', 9000); assert r[8] == str(end) and u.x == a and u.x < 80 and int(r[9]) <= 340 * 113.2      # and it goes no further by itself
def test_the_way_out_follows_the_grip_and_nothing_else_does():
    """The ladder stands 8 mm out of "in", no switch is pressed. The board knows that it has brought it there: only then "out" is allowed from a place without a switch."""
    for what, error in (('O', '0'), ('P', '3'), ('H', '3'), ('I', '3')):
        u = Twin(); u.x = 0.; ask(u, '?', 1); ask(u, 'H', 2); [(u.run(400), ask(u, '?', 10 + i)) for i in range(5)]; assert u.c.end == 6 and 7.9 < u.x < 8.1 and not any(u.levels()); assert ask(u, what, 30)[2] == error
    u.up(); ask(u, '?', 40); assert ask(u, 'O', 41)[2] == '3'         # a board that has restarted knows nothing
    u = Twin(); u.x = 0.; ask(u, '?', 1); ask(u, 'H', 2); u.run(300); ask(u, 'X', 3); assert u.c.end == 3 and ask(u, 'O', 4)[2] in '03' and u.c.end != 6
def test_the_same_line_twice_is_one_order():
    u = Twin(); ask(u, '?', 1); ask(u, 'I', 2); assert ask(u, 'I', 2)[2] == '0' and ask(u, 'I', 3)[2] == '2'; [(u.run(400), ask(u, '?', 10 + i)) for i in range(12)]; assert u.x < .6; ask(u, 'P', 4); [(u.run(400), ask(u, '?', 30 + i)) for i in range(12)]; assert ask(u, 'P', 4)[2] == '0' and u.c.goal is None and P - 2 <= u.x <= P + 2
# ---- the client
def test_client_reads_every_field(line):
    u, p, b = line; d = b.state(); assert d['park']['on'] and not d['in']['on'] and d['error'] == '' and d['moving'] == '' and d['job'] == 0 and len(b.opened) == 1 and set(d) >= {'boot', 'uptime_ms', 'age_ms', 'gaps', 'end', 'mm', 'motor'} | set(X.NAMES)
    r = b.go('out'); assert 'not where' in r['error']; d = b.go('in'); assert d['moving'] == 'in' and d['job'] == b.sent; p.sleep(2.9); b.state(); p.sleep(1.2); d = b.state(); assert d['end'] == 'done' and d['in']['on'] and d['in']['n'] == 1 and P - 2 < d['mm'] < P + 2 and d['uptime_ms'] > 2900 and b.go('out')['error'] == '' and b.go('stop')['moving'] == ''
def test_travel_over_the_line(line):
    """The real client, the real waiting, a line that loses and doubles."""
    u, p, b = line; s = p.sleep; clock = p.monotonic; see = lambda patience: look(b, s, clock, patience); see(5.); p.twice = True; assert P - 2 < travel(b, 'in', see, lambda: None, s, clock) < P + 2; p.twice = False
    p.lose = 1; assert travel(b, 'grip', see, lambda: None, s, clock) == 8 and S - 10 < travel(b, 'out', see, lambda: None, s, clock) < S - 5 and len(b.opened) == 1; p.mute = 1; assert S - 5 < travel(b, 'in', see, lambda: None, s, clock) < S + 5; assert u.c.inp[0].n == 2
    n = sum(b' P*' in x for x in p.sent)
    with pytest.raises(Halt, match='twice|does not answer'): p.lose = 99; travel(b, 'park', see, lambda: None, s, clock)
    assert sum(b' P*' in x for x in p.sent) - n <= 1 and u.x < 1
def test_damaged_late_and_foreign_lines_are_no_answer(line):
    u, p, b = line; b.state(); p.noise = 1
    with pytest.raises(TimeoutError): b.state()
    p.late = 1
    with pytest.raises(TimeoutError): b.state()
    n = b.n; d = b.state(); assert d['uptime_ms'] == max(d['uptime_ms'], 1) and b.n == n + 1 and len(b.opened) == 1      # the late answer comes first and is thrown away
    p.out = b'\xff\x00rubbish\n' + b'12345678 1 2*0000\n' + b'x' * 5000 + b'\n'; assert b.state()['park']['on']
    u.run(5, 'garbage\n00000001 I*0000\n' + 'x' * 100 + '\n'); assert u.c.goal is None and u.x == P
def test_cable_out_and_in_again_is_a_restart(line):
    u, p, b = line; a = dict(b.state(), at=0.); p.gone = True
    with pytest.raises(OSError, match='USB'): b.state()
    p.gone = False; d = dict(b.state(), at=.1); assert len(b.opened) == 2 and d['boot'] != a['boot'] and not unchanged(a, d)
    b.go('in'); p.sleep(1); b.close(); b.state(); u.run(3000); assert u.c.goal is None and 1 < u.x < P and u.c.job == 0      # it had been on its way, and stands
def test_another_program_on_the_board_is_named(line):
    u, p, b = line; b.state(); u.answer = lambda l, t: (lambda r: '%s*%s\n' % (r, X.check(r)))(l[:8] + ' 1 2 3')
    with pytest.raises(OSError, match='firmware/changer'): b.state()
def test_port_that_cannot_be_opened(monkeypatch):
    for e, why in ((OSError('Access is denied'), 'cable is out, or another program'), (ImportError(), 'pip install pyserial')):
        monkeypatch.setattr(X.Board, '_serial', lambda s, port, e=e: (_ for _ in ()).throw(e))
        with pytest.raises(OSError, match=why): X.Board('COM9').state()
def test_the_uno_is_found_by_its_usb_number(monkeypatch):
    import types
    P = lambda d, v: types.SimpleNamespace(device=d, vid=v); ports = []; m = types.ModuleType('serial.tools.list_ports'); m.comports = lambda: ports; t = types.ModuleType('serial.tools'); t.list_ports = m
    for k, v in {'serial': types.ModuleType('serial'), 'serial.tools': t, 'serial.tools.list_ports': m}.items(): monkeypatch.setitem(sys.modules, k, v)
    ports[:] = [P('COM1', None), P('COM5', 0x1A86)]; assert X.find() == 'COM5'
    for ports[:], why in (([P('COM1', None)], 'no UNO.*COM1'), ([P('A', 0x2341), P('B', 0x2A03)], 'more than one')):
        with pytest.raises(OSError, match=why): X.find()

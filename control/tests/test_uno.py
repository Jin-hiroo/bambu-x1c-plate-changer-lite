"""The compiled program firmware/changer, instruction by instruction in an UNO made of software, beside its twin firmware/changer.py: the same orders, the same
switches, the same answers. Needs Node.js, the package avr8js, and the compiled program (control/README.md). Skipped if X1C_HEX and X1C_AVR8JS are not set:
  X1C_HEX = changer.ino.hex, X1C_AVR8JS = folder in which "node_modules/avr8js" is"""
import os, shutil, pytest
from kit import P, S
from uno import HELLO, Hex, Port, Twin, check
from changer import EXIT, FULL, IN, LEFT, OUT, PARK, RIGHT
HEX, JS = os.environ.get('X1C_HEX', ''), os.environ.get('X1C_AVR8JS', '')
pytestmark = pytest.mark.skipif(not (os.path.isfile(HEX) and os.path.isdir(os.path.join(JS, 'node_modules', 'avr8js')) and shutil.which('node')), reason='X1C_HEX, X1C_AVR8JS or node missing')
@pytest.fixture
def both():
    h = Hex(HEX, JS); t = Twin(); assert h.run(600) == t.run(600) == '%s*%s\n' % (HELLO, check(HELLO)); yield h, t
    h.close()
NAME = 'number boot error uptime age gaps goal job end went motor reach'.split() + ['%s %d' % (k, i) for i in range(7) for k in ('on', 'ms', 'n', 'last')]
def ask(both, what, n, wait=60):
    """Both get the same line and have the same time. Returns the answer of the compiled program, after comparing it with its twin's: numbers, counters and states equal, times within 20 ms (the timer counts whole half microseconds, so 25 mm/s are 0.1 % faster than asked for: 14 ms on the long way), ways within 3 mm."""
    l = '%08x %s' % (n, what); l = '%s*%s\n' % (l, check(l)); a, b = (u.run(wait, l).strip() for u in both); assert a and b, (a, b); t, _, c = a.rpartition('*'); assert c == check(t)
    A, B = a.split('*')[0].split(), b.split('*')[0].split(); assert len(A) == len(B) == 40
    for k, x, y in zip(NAME, A, B):
        if k in ('uptime', 'age') or k[:2] == 'ms' or k[:4] == 'last': assert abs(int(x) - int(y)) <= 20, (k, a, b)
        elif k in ('went', 'reach'): assert abs(int(x) - int(y)) <= 255, (k, a, b)
        else: assert x == y, (k, a, b)
    return dict(zip(NAME, A))
def go(both, what, n):
    d = ask(both, what, n); k = n * 1000
    while d['goal'] != '255': k += 1; d = ask(both, '?', k, 180)
    return d
@pytest.mark.parametrize('start,ways', [(P, (('I', 0), ('H', 7), ('O', S))), (S, (('I', 0), ('P', P)))])
def test_the_ways_of_a_whole_change(both, start, ways):
    """In and out with the finished plate; in with a blank, and park. The pulses come at an even pace, from 1105 us (8 mm/s) to 353 us (25 mm/s); one may
    be a few us late when the program is just counting milliseconds or serving the cable. The counted way is the driven way."""
    h, t = both; h.x = t.x = start; ask(both, '?', 1); n = 2
    for what, x in ways: d = go(both, what, n); n += 1; assert d['end'] == '16'[what == 'H'] and d['error'] == '0' and abs(h.x - x) < 2.6 and abs(h.x - t.x) < .6
    assert h.fast > 337 and h.slow < 1130 and h.starts == t.starts == 0 and h.motor; ask(both, '?', 900000, 1200); assert not h.motor and not t.motor
def test_after_the_grip_the_motor_holds_for_a_minute(both):
    for u in both: u.x = 0.
    ask(both, '?', 1); go(both, 'H', 2); ask(both, '?', 900000, 50000); assert both[0].motor and both[1].motor; ask(both, '?', 900001, 11000); assert not both[0].motor and not both[1].motor
def test_refusals_and_doubled_and_damaged_lines(both):
    for u in both: u.x = 120.
    assert ask(both, 'I', 1)['error'] == ask(both, 'O', 2)['error'] == '3'
    for u in both: u.x = 0.; u.force = {LEFT: 1}
    ask(both, '?', 3, 80); assert ask(both, 'O', 4)['error'] == '4' and ask(both, 'P', 5)['error'] == '0' and ask(both, 'P', 5)['error'] == '0' and ask(both, 'O', 6)['error'] == '2'
    for bad in ('00000007 X*0000\n', 'rubbish\n', 'x' * 60 + '\n', '00000007 X\n', '0000000g X*1234\n', '\n'): assert [u.run(40, bad) for u in both] == ['', '']      # no answer, and the ladder goes on
    l = '00000000 X'; assert both[0].run(40, '%s*%s\n' % (l, check(l))) == both[1].run(40) and ask(both, '?', 8)['goal'] == str(PARK) and ask(both, 'X', 9)['end'] == '3'; x = both[0].x; assert ask(both, '?', 10, 300)['goal'] == '255' and both[0].x == x
@pytest.mark.parametrize('why,end', [('silence', '4'), ('left', '5'), ('jam', '2')])
def test_a_way_that_ends_early(both, why, end):
    for u in both: u.x = 0.
    ask(both, '?', 1); ask(both, 'O', 2)
    for u in both: u.jam = why == 'jam'
    if why == 'silence': [u.run(3300) for u in both]
    k = 100; [ask(both, '?', k + i, 200) for i in range(5)]
    if why == 'left':
        for u in both: u.force = {LEFT: 1}
    d = ask(both, '?', 200, 200)
    while d['goal'] != '255': k += 1; assert k < 300; d = ask(both, '?', k * 100, 400)
    x = both[0].x; assert d['end'] == end and int(d['went']) <= 340 * 113.2 and ask(both, '?', 99999, 500)['goal'] == '255' and both[0].x == x
def test_every_switch_has_its_own_pin_and_short_touches_count(both):
    ask(both, '?', 1); n = 2
    for k in (IN, PARK, OUT, LEFT, RIGHT, EXIT, FULL):
        for u in both: u.x = 100.; u.force = {}
        ask(both, '?', n, 60)
        for ms in (8, 40):
            for u in both: u.force = {k: 1}; u.run(ms); u.force = {}; u.run(40)
        d = ask(both, '?', n + 1); n += 2; assert [d['n %d' % i] for i in range(7)][k] == '1' + '' and d['on %d' % k] == '0' and sum(int(d['on %d' % i]) for i in range(7)) == 0
        if k == PARK: assert d['n %d' % IN] == '1'
def test_a_program_that_hangs_moves_the_ladder_no_further_than_its_way_and_starts_anew(both):
    """The clock of the UNO goes on, the program does not: the pulses end, the watchdog restarts the board after 2 s, and then the ladder stands."""
    h, t = both; ask(both, '?', 1); ask(both, 'I', 2); h.run(500); x = h.x; h.run(100, hang=True); o = h.run(3000); assert h.starts == 1 and HELLO in o; y = h.x; h.run(1000); assert h.x == y and x - y < 5 and not h.motor
def test_the_real_client_with_the_compiled_program(monkeypatch):
    from x1cqueue import board as X; from x1cqueue.change import look, travel
    h = Hex(HEX, JS); p = Port(h); monkeypatch.setattr(X, 'time', p); monkeypatch.setattr(X.Board, '_serial', lambda s, port: p)
    try: b = X.Board('COM9'); see = lambda t: look(b, p.sleep, p.monotonic, t); d = see(5.); assert d['park']['on']; p.lose = 1; assert P - 2 < travel(b, 'in', see, lambda: None, p.sleep, p.monotonic) < P + 2 and b.go('out')['error'] == '' and b.go('stop')['end'] == 'stopped'
    finally: h.close()

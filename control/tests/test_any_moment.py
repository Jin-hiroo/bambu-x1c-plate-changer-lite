"""Network, USB cable, board, printer, computer or this program fail at any moment of a plate change."""
import pytest
from kit import *
LOSE = ['net', 'board', 'program', 'printer', 'usb', 'sleep']
@pytest.mark.parametrize('at', range(1, 155, 9))
@pytest.mark.parametrize('what', LOSE)
def test_losing_network_board_or_program_at_any_moment(tmp_path, what, at):
    """At most the current step is finished, the ladder stops by itself, and nothing starts or goes on without a person."""
    class Crash(Exception): pass
    w, q, r = make(tmp_path, 1); w.sleep(1); done = []; w.person = careful(w)
    def hook():
        if w.t > 1.2 + at and not done:
            done.append(w.t)
            if what in ('net', 'usb'): w.fault['net'] = 1
            if what == 'usb': w.reboot()                              # the port opened again starts the board anew
            if what == 'board': w.reboot()
            if what == 'printer': w.fault['silent'] = 1
            if what == 'program': raise Crash
            if what == 'sleep': w.t += .2; w.hook = lambda: None; s = w.person; w.person = lambda a: None; w.sleep(400); w.person = s
        if done and what == 'usb' and w.t > done[0] + 5: w.fault['net'] = None
    w.hook = hook
    try: change(w, q).confirm(); ok = True
    except (Halt, Crash): ok = False
    o = record(w, q); w.hook = lambda: None; w.person = lambda a: None; w.sleep(70); assert not bad(w) and not o and w.ch.goal is None and not w.todo and not w.started
    w.fault.update(net=None, silent=None); q2 = Store(q.folder); r2 = again(w, q2); x, z = w.x, w.Z
    assert ok or done; assert not ok or w.bed == 'clean'
    w.person = lambda a: False; assert 'said no' in r2.run() and w.asked[-1][1] == 'begin' and not w.started and (w.x, w.Z) == (x, z)      # asks before anything moves, and a "no" is a no

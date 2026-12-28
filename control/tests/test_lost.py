"""Lost, doubled and late orders and messages during a plate change."""
import pytest
from kit import *
from world import RIB
@pytest.mark.parametrize('how', ['lost', 'answer', 'twice'])
@pytest.mark.parametrize('which,n', [('in', 0), ('in', 1), ('grip', 0), ('out', 0), ('park', 0)])
def test_one_lost_or_doubled_order_for_the_ladder_does_not_end_the_night(tmp_path, which, n, how):
    w, q, r = make(tmp_path, 0); w.order = {which: [None] * n + [how]}; o = record(w, q); change(w, q); assert w.bed == 'clean' and w.log == ['rail 1', 'fed'] and len(o) == 12 + (how == 'lost')
def test_an_order_for_the_ladder_that_is_lost_twice_stops_the_change(tmp_path):
    w, q, r = make(tmp_path, 0); w.order = dict(out=['lost', 'lost']); o = record(w, q)
    with pytest.raises(Halt, match='did not get the order'): change(w, q)
    still(w, o, 'out'); assert w.x == RIB
@pytest.mark.parametrize('what', ['status', 'answer'])
@pytest.mark.parametrize('at', ['clear', 'hang', 'peel', 'show', 'low', 'lay', 'up'])
def test_one_lost_message_of_the_printer_does_not_end_the_night(tmp_path, at, what):
    """And no order is ever given twice."""
    w, q, r = make(tmp_path, 0); o = record(w, q); n = []; fresh = w.fresh; gcode = w.gcode
    def lost(k):
        if k == what and q.d['phase'] == at and not n: n.append(w.t); w.sleep(20); raise Away('nothing came')
    w.fresh = lambda t=20: (lost('status'), fresh(t))[1]; w.gcode = lambda t: (gcode(t), 'G1' in t and lost('answer')); change(w, q); assert n and w.bed == 'clean' and len(o) == 12
@pytest.mark.parametrize('at', ['clear', 'hang', 'peel', 'show', 'low', 'lay', 'up'])
def test_an_order_that_never_arrived_stops_and_is_not_repeated(tmp_path, at):
    w, q, r = make(tmp_path, 0); n = []; gcode = w.gcode
    def lose(t):
        if q.d['phase'] != at or 'G1' not in t: return gcode(t)
        n.append(t); w.sleep(20); raise Away('nothing came')
    w.gcode = lose; o = record(w, q)
    with pytest.raises(Halt, match='never got the order'): change(w, q)
    assert len(n) == 1; still(w, o, at)
@pytest.mark.parametrize('at', ['clear', 'hook', 'hang', 'grip', 'peel', 'out', 'show', 'low', 'feed', 'lay', 'park', 'up'])
def test_printer_and_board_that_come_back_one_after_the_other(tmp_path, at):
    w, q, r = make(tmp_path, 0); t = []; f = w.fresh
    def fresh(s=20):
        if q.d['phase'] == at and not t: t.append(w.t); w.fault.update(silent=1, net=1)
        return f(s)
    def hook():
        if t and w.t > t[0] + 18: w.fault['silent'] = None
        if t and w.t > t[0] + 28: w.fault['net'] = None
    w.fresh = fresh; w.hook = hook; change(w, q); assert t and w.bed == 'clean' and not bad(w)
@pytest.mark.parametrize('phase', ['hook', 'grip', 'out', 'feed', 'park'])
def test_the_ladder_stops_at_once_when_somebody_says_no(tmp_path, phase):
    w, q, r = make(tmp_path, 0); o = record(w, q); x = []; inject(w, q, phase, lambda: (x.append(w.x), Store(q.folder).refuse()), 1.5)
    with pytest.raises(Halt, match='said no'): change(w, q)
    assert abs(w.x - x[0]) < 10 and w.ch.goal is None; still(w, o, phase)
@pytest.mark.parametrize('phase', ['clear', 'hang', 'peel', 'show', 'low', 'lay', 'up'])
def test_after_a_no_the_bed_ends_its_step_and_nothing_follows(tmp_path, phase):
    w, q, r = make(tmp_path, 0); o = record(w, q); inject(w, q, phase, lambda: Store(q.folder).refuse(), 1.)
    with pytest.raises(Halt, match='said no'): change(w, q).confirm()
    assert o[-1][0] == phase; w.sleep(70); assert not w.started and o[-1][0] == phase

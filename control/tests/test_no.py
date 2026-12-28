"""A "no" at any moment of a run, and a computer that sleeps in the middle of a change."""
import pytest
from kit import *
@pytest.mark.parametrize('part', range(10))
def test_after_a_no_nothing_new_begins(tmp_path, monkeypatch, part):
    """It may come at any moment: over one change and two prints. A ladder on its way stops at once, the bed ends its step."""
    w, q, r = make(tmp_path / 'plan', 2); w.lasts = 30; marks = []; old = q.set; q.set = lambda *a, **k: (marks.append(w.t), old(*a, **k))[1]; assert r.run() == DONE; end = w.t
    T = sorted({round(x + d, 2) for x in marks for d in (0, .9)} | {x * 9.7 for x in range(int(end / 9.7))}); assert len(T) > 60; T = [t for t in T if t < end - 2][part::20]
    for i, at in enumerate(T):
        w, q, r = make(tmp_path / str(i), 2); w.lasts = 30; o = record(w, q); said = []; start = w.start; w.start = lambda *a: (o.append('start'), start(*a))
        def hook():
            if not said and w.t >= at: said.append((w.t, len(o))); q.refuse()
        w.hook = hook; e = r.run(); assert 'said no' in e and said and len(o) == said[0][1] and not q.refused() and q.d['ask'] is None and w.t - said[0][0] < 40, at
        x = w.x; World.sleep(w, 70); assert abs(w.x - x) < 1.1 and w.ch.goal is None and not bad(w), at
@pytest.mark.parametrize('at', range(1, 110, 6))
def test_a_computer_that_slept_between_two_steps_does_not_go_on(tmp_path, at):
    """Somebody closes the lid of the laptop in the middle of a change and opens it again beside a machine that stands still."""
    w, q, r = make(tmp_path, 2); w.lasts = 30; t = []; o = record(w, q); w.person = lambda a: None if len(t) > 1 else True
    def sleep(d):
        World.sleep(w, d)
        if not t and w.started and q.d['phase'] not in ('', 'begin'): t.append(w.t)
        if len(t) == 1 and w.t >= t[0] + at: t.extend((w.t, len(o))); World.sleep(w, 600)
        if len(t) > 1 and w.t > t[1] + 900: raise Enough
    r.sleep = sleep
    try: r.run()
    except Enough: pass
    World.sleep(w, 3); assert len(t) == 3 and len(o) == t[2] and len(w.started) == 1 and w.ch.goal is None and not bad(w)

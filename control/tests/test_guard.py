"""Something happens in the very moment before a step: other hands, another user, a restart."""
import pytest
from kit import *
@pytest.mark.parametrize('phase', ['clear', 'hook', 'hang', 'grip', 'peel', 'out', 'show', 'low', 'feed', 'lay', 'park', 'up'])
@pytest.mark.parametrize('what', ['restart', 'busy', 'switch', 'screen', 'stranger', 'error', 'unhomed', 'moving'])
def test_everything_is_asked_again_directly_before_every_step(tmp_path, phase, what):
    """Something happens while the printer is being asked. The step must not be sent any more: also not "ladder in" when somebody has moved the bed."""
    w, q, r = make(tmp_path, 0); o = record(w, q); f = w.fresh; at = []
    def fresh(t=20):
        if q.d['phase'] == phase and w.mark and not at:
            at.append(1)
            if what == 'restart': w.reboot()
            if what == 'busy': w.t += .5
            if what == 'switch': w.pulse['full'] = w.t + .3; w.sleep(.5)
            if what == 'screen': w.v['stg_cur'] = 0
            if what == 'stranger': w.v.update(subtask_name='other')
            if what == 'error': w.v.update(print_error=7)
            if what == 'unhomed': w.v.update(home_flag=3)
            if what == 'moving': w.ch.order('O' if w.ch.end == 6 else 'P' if w.x < 1 else 'I', 77); w.sleep(.04)
        return f(t)
    w.fresh = fresh
    with pytest.raises(Halt): change(w, q)
    assert at and q.d['phase'] == phase and phase not in [p for p, _ in o] and not w.started
    if what != 'moving': still(w, o, phase)

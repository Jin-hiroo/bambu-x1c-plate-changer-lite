"""A full disk at any moment of a run: nothing starts or moves on what could not be written down, and the next run goes on well."""
import pytest
from kit import *
@pytest.mark.parametrize('n', range(1, 40, 3))
@pytest.mark.parametrize('ever', [False, True])
def test_a_full_disk_at_any_moment(tmp_path, monkeypatch, n, ever):
    """The n-th time something is written, there is no room: once, or from then on for good."""
    import x1cqueue.runner as R
    w, q, r = make(tmp_path, 2); w.person = careful(w); k = []; old = R.write
    def write(p, d):
        k.append(p)
        if len(k) == n or ever and len(k) > n: raise OSError(28, 'No space left on device')
        old(p, d)
    monkeypatch.setattr(R, 'write', write)
    try: o = r.run()
    except OSError as e: o = str(e)
    s = len(w.started); x = w.x; assert 'No space' in o and s <= 1; World.sleep(w, 70); assert len(w.started) == s and abs(w.x - x) < 1.1 and not w.todo and not bad(w)
    monkeypatch.undo(); w.person = careful(w); q = Store(q.folder); o = again(w, q).run(); assert o == DONE and set(plates(w)) == {'clean'} and not bad(w), o
def test_a_queue_that_cannot_be_looked_at_is_not_a_new_one(tmp_path, monkeypatch):
    """Astra, review 8: one failed look at the file was taken for "there is none". The queue began empty, and an open start, move or order of another program was forgotten."""
    import builtins
    q = Store(str(tmp_path / 'q')); q.set(move=203, other='project_file', pending='n'); e = os.path.exists; monkeypatch.setattr(os.path, 'exists', lambda p: not str(p).endswith('queue.json') and e(p)); assert Store(q.folder).ordered() == q.ordered()
    o = builtins.open
    def locked(f, *a, **k):
        if str(f).endswith('queue.json'): raise PermissionError('locked')
        return o(f, *a, **k)
    monkeypatch.setattr(builtins, 'open', locked); monkeypatch.setattr('time.sleep', lambda t: None)
    with pytest.raises(PermissionError): Store(q.folder)
    monkeypatch.undo(); assert Store(str(tmp_path / 'new')).ordered() == (False, '', 0, '')

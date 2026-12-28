"""What several test files need: made-up slicer files, a queue in the made-up world, and people who answer."""
import functools, os, re, sys, zipfile
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, H + '/..', H + '/../../firmware']
from world import P, S, World
from x1cqueue import gcodefile as G
from x1cqueue import Away, Halt
from x1cqueue.printer import hands
from x1cqueue.runner import Runner, Store, bed, exchange, ladder
REAL = G.read_plate(H + '/real/orca_pla_20mm.gcode.3mf')[1]; _L, _ends = G.split(REAL, G.profiles('')); START = '\n'.join(_L[:_ends()[1]])
@functools.lru_cache
def end(z=20., ours=False):
    """Bambu's end code, or ours, as the slicer writes it for a print of height z."""
    o = []; use = [True]
    for l in open(G.OUR_END if ours else G.PROFILES + '/x1c_2025-10-31.end.gcode', encoding='utf8').read().splitlines():
        t = l.strip(); c = re.search(r'max_layer_z \+ ([\d.]+)\) < ([\d.]+)', t)
        if c: use.append(z + float(c[1]) < float(c[2]))
        elif t == '{else}': use[-1] = not use[-1]
        elif t == '{endif}': use.pop()
        elif all(use): o.append(re.sub(r'\{max_layer_z *\+ *([\d.]+)\}', lambda m: '%g' % (z + float(m[1])), l))
    return '\n'.join(o)
def sliced(x=(40, 140), y=(40, 140), z=20., model='Bambu Lab X1 Carbon', nozzle='0.4', order='by layer', kind='PLA', e=5., extra='', tail=None, start=START, ours=False):
    return '; printer_model = %s\n; nozzle_diameter = %s\n; print_sequence = %s\n; filament_type = %s\n; filament_density: 1.27\nM73 P0 R9\n%s\n; filament start\nG90\nM83\nG1 X%g Y%g Z0.2\nG1 X%g Y%g E%g\n%sG1 Z%g\nG1 X%g Y%g E%g\n; filament end\n%s\nM73 P100 R0\n; EXECUTABLE_BLOCK_END\n' % (
        model, nozzle, order, kind, start, x[0], y[0], x[1], y[1], e, extra, z, x[0], y[0], e, end(z, ours) if tail is None else tail)
def file3mf(p, text=None):
    with zipfile.ZipFile(p, 'w') as z: z.writestr('Metadata/plate_1.gcode', sliced() if text is None else text); z.writestr('3D/3dmodel.model', 'x')
    return str(p)
def careful(w):
    """A person who really looks, and who puts a clean plate on the bed and the ladder to its place when asked to."""
    def look(a):
        if a['kind'] == 'bare': return w.bed is None and w.hung is None and not w.litter
        if a['kind'] == 'clean': return w.bed == 'clean'
        if 'clean plate straight' in a['text']: w.bed = 'clean'; tidy(w)
        if 'test weight' in a['text']: w.bed = 'dirty'; tidy(w)
        return True
    return look
def tidy(w): w.hung = w.front = w.taken = None; w.litter = w.fed = False; w.x = P
def make(tmp_path, n=3, **kw):
    w = World(**kw); q = Store(str(tmp_path / 'q')); w.store = q; q.set(blanks=w.blanks)
    for i in range(n): q.add(file3mf(tmp_path / ('p%d.gcode.3mf' % i)), G.LIMITS)
    q.notes(); return w, q, again(w, q)
REACH = P - 5.5                                                       # made-up world: between the two edges of its switches, less what the ladder goes in 15 ms
class Told(Runner):
    """The program itself says at the end of a command what a stop means for hands (__main__.ending). Here the tests do it."""
    def run(s, clean=False):
        o = super().run(clean); o == DONE or s.q.set(note=hands(s.p, *s.q.ordered())); return o
def again(w, q): w.store = q; return Told(q, w, w, w.places, reach=REACH, sleep=w.sleep, clock=w.clock, log=lambda m: None)
def change(w, q, see=None): w.sleep(1); w.bed = 'dirty'; return exchange(q, w, w, w.places, see=see or again(w, q)._see, sleep=w.sleep, clock=w.clock, log=lambda m: None, reach=REACH)
def bad(w): return [l for l in w.log if 'BAD' in l]
def status(q): return [j['status'] for j in q.d['jobs']]
def plates(w): return [l.split()[-1] for l in w.log if ' on ' in l]
ORDER = ['begin', 'clear', 'hook', 'hang', 'grip', 'peel', 'out', 'show', 'look', 'low', 'feed', 'lay', 'park', 'up', 'look']
def inject(w, q, phase, do, after=0., n=1):
    """do() once, so many seconds after the n-th begin of a phase."""
    t = []; seen = []; put = q.set
    def hook():
        if t and t[0] is not None and w.t >= t[0] + after: t[0] = None; do()
    def told(*a, **k):
        put(*a, **k); seen.append(k.get('phase'))
        if seen[-1] == phase and seen.count(phase) == n: t.append(w.t); hook()
    w.hook = hook; q.set = told
def record(w, q):
    """All orders that move something, with the phase in which they were given."""
    o = []; g, b = w.gcode, w.go
    w.gcode = lambda t: ('G1 ' in t and o.append((q.d['phase'], re.search(r'G1 (Z[\d.]+)', t)[1])), g(t))
    w.go = lambda x: (x not in ('look', 'stop') and o.append((q.d['phase'], x)), b(x))[1]; return o
def still(w, o, phase):
    """The change has stopped at this step: nothing was ordered after it, nothing moves any more, nothing has started, nothing is broken."""
    n = len(o); x = w.x; z = w.todo[0][1] if w.todo and w.todo[0][0] == 'Z' else w.Z; w.hook = lambda: None; w.sleep(70)
    assert len(o) == n and abs(w.x - x) < 1.1 and w.Z == z and not w.started and not bad(w), (o, w.x, x, w.log)
    assert all(ORDER.index(p) <= len(ORDER) - 1 - ORDER[::-1].index(phase) for p, _ in o), o
os.fsync = lambda f: None                                             # the tests need not survive a power cut
DONE = 'queue is empty'
class Enough(Exception): pass
class Crash(Exception): pass
def kinds(w): return [k for _, k, _ in w.asked]
def typed(monkeypatch, q, text):
    """Somebody types into the window in which "run" is going on."""
    import io, x1cqueue.__main__ as M
    monkeypatch.setattr(M, 'HOME', q.folder); monkeypatch.setattr(sys, 'stdin', io.StringIO(text)); M.listen()
def hold(w, seconds):
    """The whole program stands still for so long, while the world goes on."""
    s = w.person; w.person = lambda a: None; World.sleep(w, seconds); w.person = s
JPG = lambda w: b'\xff\xd8picture %f' % w.t

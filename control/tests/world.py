"""A made-up X1 Carbon with a made-up plate changer, for tests without hardware. It is driven by the real G-code lines, the switches go to the real board
logic (firmware/changer.py), and the queue talks to both through the same methods as in reality. Time is virtual. The mechanism is only a caricature
here (where is which plate); the real shapes and forces are in cad/ and sim/. Whatever would break something is written into log as "BAD: ..."."""
import json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, H + '/..', H + '/../../firmware']
from changer import ENDS, ERRORS, GRIP, IN, NAMES, Changer
from x1cqueue import Away
from x1cqueue.printer import Printer
sys.path.append(H + '/../../cad')
from params import OUT_Y, PARK as P, STROKE as S, Z_CLEAR, Z_LAY, Z_PAWL
CODE = dict(look='?', stop='X', out='O', park='P', grip='H', **{'in': 'I'}); LEDGE = Z_LAY - 1; RIB = 7.; STOP = -3.1      # Z at which a strip on the bed comes to the lower ledges; mm of the ladder out of "in" until its teeth press on the rib; where the stop on the track holds it
class World(Printer):
    def __init__(s, blanks=9, places=3):
        s.v = dict(gcode_state='IDLE', subtask_name='old', stg_cur=0, print_error=0, home_flag=7, bed_temper=25.); s.mark = 0; s.t = 0.; s.Z = 118.; s.todo = []; s.job = None; s.started = []; s.uploaded = []; s.log = []; s.store = None
        s.bed = 'clean'; s.hung = None; s.front = None; s.taken = None; s.litter = False      # what lies on the bed, on the pawls, on the lower ledges in front, on the ladder's teeth; litter: a loose part on the bed
        s.blanks = blanks; s.places = places; s.rail = 0; s.first = False; s.x = P; s.steps = 0.; s.fed = False      # x: mm of the ladder from its inner end; first: a plate stands at the first place outside
        s.ch = Changer(); s.boots = 1; s.boot = 'boot1'; s.t0 = 0.; s.frozen = None; s.n = 100; s.sent = 0; s.seen = 0.; s.lasts = 100
        s.fault = dict.fromkeys(('net', 'silent', 'deaf', 'never', 'cancel', 'error', 'pawls', 'teeth', 'jam', 'slip', 'feet', 'lame', 'ledge', 'ledges', 'stuck'), None); s.force = {}; s.pulse = {}      # force: {switch: True or False}; pulse: {switch: until}
        s.order = {}; s.late = []; s.hook = lambda: None; s.person = lambda a: True; s.asked = []; s.tick()      # person(question) -> True, False, or None = nobody is there, or is still looking. This one says ok to everything without looking: the switches have to do it alone
    clock = lambda s: s.t
    said = property(lambda s: s.t)                                    # this printer says in every report what it is doing
    def sleep(s, d):
        end = s.t + d
        while s.t < end - 1e-9: s.tick()
        a = s.store and s.store.d['ask']
        if a and (not s.asked or s.asked[-1][0] != a['id']):
            r = s.person(a)
            if r is not None: s.asked.append((a['id'], a['kind'], a['text'])); s.store.answer(a['id'], True) if r else s.store.refuse()
    # ---- one moment of the world
    def levels(s):
        F = s.fault; f = s.front; near = f is not None or s.fed and s.x <= 1.5
        o = dict(zip(NAMES, (s.x <= 2.6, abs(s.x - P) <= 2.6, s.x >= S - 2.6, near and not (f or 'clean') == 'crooked' and not (s.fed and F['lame']), near, s.first, s.rail >= s.places)))
        for n, t in s.pulse.items(): o[n] = o[n] or s.t < t
        o.update(s.force); return [o[n] for n in NAMES]
    def tick(s):
        busy = s.ch.goal is not None or s.todo; dt = .04 if busy else .2; m = 5 if busy else 3; k = int(dt * 1000) // m; s.t = round(s.t + dt, 6); s.seen = s.t
        L = None if busy else s.levels()
        if not busy and s.ch.inp and int(s.t * 1000) - s.ch.t <= 202 and all(i.v == i.raw == bool(l) for i, l in zip(s.ch.inp, L)): m = 0; s.ch.t = int(s.t * 1000)      # nothing moves and nothing has changed: the board's logic would only look at its clock
        for i in range(m):
            rate = s.ch.step(int(s.t * 1000) + k * (i - m + 1), int(s.steps), L or s.levels())
            if rate: s.steps += rate * k / 1000; s.ladder(rate * k / 1000 / 113.18 * (-1 if s.ch.goal == IN else 1))
        for x in [x for x in s.late if x[0] <= s.t]: s.late.remove(x); x[1]()
        s.hook()
        if s.job:
            a = s.t - s.t0; n = s.job; k = s.fault['cancel']; s.v['bed_temper'] = 60.
            if a < 5: s.v.update(gcode_state='PREPARE', subtask_name=n, print_error=0)
            elif k and a > 50: s.v.update(gcode_state='FAILED', print_error=k); s.job = None
            elif a < s.lasts:
                if s.v['gcode_state'] != 'RUNNING':
                    s.log.append('%s on %s' % (n, s.bed)); s.bed = 'dirty' if s.bed else None
                    if abs(s.x - P) > 5: s.log.append('BAD: print with the ladder at %d' % s.x)
                s.v.update(gcode_state='RUNNING', stg_cur=0, layer_num=int(a / 5)); s.Z = 20.
            else: s.v.update(gcode_state='FINISH', stg_cur=255, print_error=s.fault['error'] or 0); s.Z = 118.; s.job = None
        elif 'bed_temper' in s.v: s.v['bed_temper'] = max(25., s.v['bed_temper'] - dt / 10)      # 150 s from 60 to 45 C
        if s.todo and not s.job:
            c = s.todo[0]
            if c[0] == 'Z':
                if s.ch.goal is not None: s.log.append('BAD: bed and ladder move at the same time')
                old = s.Z; s.Z += max(-c[2] * dt, min(c[2] * dt, c[1] - s.Z)); s.moved(old)
                if s.Z == c[1]: s.todo.pop(0)
            else: s.v['stg_cur'] = c[1]; s.todo.pop(0)
    def moved(s, old):
        """The bed has gone from old to Z (bigger = lower). At Z_PAWL a strip on the bed touches the pawls, at LEDGE the lower ledges."""
        F = s.fault
        if s.Z > old:
            if s.bed and old < Z_CLEAR + 8 <= s.Z < 230 and 1.6 < s.x < P - 5: s.log.append('BAD: strip onto the teeth, ladder at %.1f' % s.x)
            if old < Z_PAWL <= s.Z and s.bed:
                if F['pawls'] or s.x > 3: s.log.append('down past the pawls')      # nothing holds it: the plate comes down with the bed
                elif F['stuck']: pass                                 # it hangs on the pawls in front, but the bed does not let go of it: no switch tells
                else: s.hung, s.bed = s.bed, None
            if s.taken and s.Z > 235 > old and not RIB - 1 < s.x < RIB + 2: s.log.append('BAD: peeled without the ladder under the hook')
            if old < LEDGE <= s.Z and s.bed and not (F['stuck'] and not F['pawls']): s.front, s.bed = s.bed, None
        elif s.Z < old:
            if s.front and old > LEDGE >= s.Z:
                if s.bed: s.log.append('BAD: a plate onto a plate')
                if s.x < P - 5: s.log.append('BAD: bed up against the ladder')
                if F['ledges']: s.log.append('left behind')
                elif not F['ledge']: s.bed, s.front = s.front, None    # ledge: one ear stays behind (levels: force)
                else: s.bed = 'crooked'; s.front = None; s.force['right'] = True
    def ladder(s, d):
        """The ladder goes d mm (minus: in). Its teeth work at the pawls' height, its feet push the blanks on the lower ledges."""
        F = s.fault
        if F['jam'] and abs(s.x - F['jam']) < 1: return               # the motor turns, the ladder stands
        if s.ch.goal == IN and s.x > S - 5 and d < 0 and not s.fed and s.blanks and not F['feet']:
            s.blanks -= 1; s.fed = True
        old = s.x; s.x = max(STOP, min(S + 1.5, s.x + d)); low = s.Z >= 240
        if s.ch.goal == GRIP and (s.hung or s.taken) and not F['teeth']: s.x = min(s.x, RIB)      # the teeth press on the rib, the motor slips
        if d < 0 and old > P + 5 and s.fed:
            if not low: s.log.append('BAD: blank against the bed (Z%d)' % s.Z)
            elif s.bed or s.hung or s.litter: s.log.append('BAD: blank onto a bed that is not bare')
        if d < 0 and old <= P + 5 and s.bed and Z_CLEAR < s.Z < 240: s.log.append('BAD: teeth against the strip')
        if s.fed and s.x <= 1.5: s.front = 'crooked' if F['lame'] else 'clean'; s.fed = False; s.log.append('fed')
        if d > 0:
            if s.hung and old <= 1 < s.x and not F['teeth']: s.taken, s.hung = s.hung, None
            if s.taken and s.x > RIB + 2 and not low: s.log.append('BAD: a plate is pulled while the bed still holds it')
            if s.taken and F['slip'] and s.x > F['slip']: s.hung, s.taken = s.taken, None      # lost on the way
            if s.taken and old < 250 <= s.x: s.first = False          # the row moves on
            if s.taken and s.x >= S - 2: s.taken = None; s.first = True; s.rail += 1; s.log.append('rail %d' % s.rail)
    # ---- the printer as the queue sees it
    def fresh(s, t=20):
        if s.fault['silent']: s.sleep(t); raise Away('no status from the printer')
        return dict(s.v)
    def report(s): return None if s.fault['silent'] else dict(s.v)
    def upload(s, name, raw): s.uploaded.append(name); s.sleep(3)
    def photo(s): raise OSError('no camera')
    def start(s, name, entry, job):
        s.alone()
        d = json.load(open(s.store.path)); assert d['bed'] == '' and [j for j in d['jobs'] if j['name'] == job][0]['status'] == 'printing' and entry == 'Metadata/plate_1.gcode' and name == job + '.gcode.3mf'      # written down before the command goes out
        s.started.append(job)
        if s.todo or s.ch.goal is not None or s.Z != 100.: s.log.append('BAD: start while something moves, or from Z%d' % s.Z)
        if not s.fault['never']: s.job = job; s.t0 = s.t
    def gcode(s, text): s.alone(); s.put(text)                        # as Printer._pub
    def put(s, text):
        f = 10.
        for l in text.splitlines():
            z = re.search(r'^G1 .*Z(-?[\d.]+)', l); q = re.search(r'F(\d+)', l); m = re.match(r'M1002 gcode_claim_action : (\d+)', l); f = float(q[1]) / 60 if q else f
            if z: s.todo.append(('Z', float(z[1]), f))
            if m and not s.fault['deaf']: s.todo.append(('mark', int(m[1])))
    def other(s, text, echo=True):
        """Another program or a person gives the printer an order. echo: the printer's answer, which goes to all, shows it."""
        s.put(text); s.foreign = 'gcode_line' if echo else s.foreign
    # ---- the board as the queue sees it
    def reboot(s): s.boots += 1; s.boot = 'boot%d' % s.boots; s.ch = Changer(); s.steps = 0.; s.ch.step(int(s.t * 1000), 0, s.levels())
    def go(s, what):
        """order: {'in', ...: [what happens to the next one, ...]}: 'lost' on the way; 'answer' = carried out, but nobody hears it; 'twice'."""
        if s.fault['net']: raise OSError('USB: cable out')
        s.n += 1; n = s.n; k = s.order[what].pop(0) if s.order.get(what) else None; e = 0
        if what not in ('look', 'stop'): s.sent = n
        if k != 'lost': e = s.ch.order(CODE[what], n)
        if k == 'twice': s.ch.order(CODE[what], n)
        if k in ('lost', 'answer'): s.sleep(1); raise TimeoutError('no answer over USB')
        if s.frozen: return s.frozen
        c = s.ch; d = dict(boot=s.boot, error=ERRORS[e], uptime_ms=c.t, age_ms=int(1000 * (s.t - s.seen)), gaps=c.gaps, moving='' if c.goal is None else (NAMES + ('grip',))[c.goal], job=c.job, end=ENDS[c.end], mm=round(c.went / 113.18, 1), motor=c.motor(), reach=round(c.reach / 113.18, 1))
        for name, i in zip(NAMES, c.inp): d[name] = dict(on=i.v, ms=c.t - i.since, n=i.n, last=i.last)
        return d
    def state(s): return s.go('look')

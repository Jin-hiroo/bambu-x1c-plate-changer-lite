"""The queue itself. One rule stands above all: a print starts only if a clean plate is PROVEN to be on the bed.
Proven means: the switches in front of the printer have felt a blank come, both have let go of it when the bed took it up, nothing has moved since, and
somebody or something that can see (eyes.py) has just said that it lies there, clean and straight. (The first plate of a run is laid on by hand: there
the word of the witness has to do.) The proof lives only in memory: whatever interrupts the program, a person has to look again.
Before a first movement a person is asked, always. Where a person is the witness, also before every change; with another one only after a stop, after a long
wait, and after a start of the program unless it has then seen the last print go on and end itself. Everything is written to disk before it happens."""
import glob, hashlib, json, os, re, secrets, time
from . import Away, Halt, gcodefile
from .change import COLD, FRONT, REACH, SOON, Z, Change, Late, look, travel, unchanged
from .eyes import PERSON, person
from .printer import Printer, OFF, OTHER, awake, flags, homed, name as last_job, resting
def patiently(f):
    """Does something with a file. Windows refuses for a moment when another program (even "status") is reading the same file."""
    for i in range(60):
        try: return f()
        except PermissionError:
            if i == 59: raise
            time.sleep(.05)
def write(path, d):
    with open(path + '.part', 'w', encoding='utf8') as f: json.dump(d, f, indent=1); f.flush(); os.fsync(f.fileno())
    patiently(lambda: os.replace(path + '.part', path))
def read(path):
    def f():
        with open(path, encoding='utf8') as h: return json.load(h)
    return patiently(f)
NO = 'a person has said no'
LADDER = ('hook', 'grip', 'out', 'feed', 'park')
STEPS = dict(clear='the bed goes just above the height where the hooks of the strip would meet the ladder', hook='the ladder goes in, its teeth pass under the strip and stop behind the hook rib', hang='the bed goes down until both ends of the strip lie on the pawls',
    grip='the ladder goes 8 mm out, until its teeth press on the hook rib, and WITHOUT ANOTHER QUESTION the bed goes all the way down (the motor holds the ladder only for a minute): the plate stays on the pawls and comes off from front to rear', out='the ladder pulls the finished plate out', show='the bed comes up, empty',
    low='the bed goes all the way down', feed='the ladder pushes a new plate in, until it presses "left" and "right"', lay='the bed takes the new plate up from below', park='the ladder goes 56 mm out, out of the way of the bed', up='the bed lifts the new plate past the pawls')
class Store:
    """Everything the queue has to remember, in one file. "phase" is the step of a plate change that is going on: if the program finds one
    when it starts, it was interrupted in the middle. "bed": the last job, if its print still lies on the bed. "ask": the question that waits
    for a person. "number": the last one that was shown with a question. "rail", "blanks": finished plates on the track, blanks on the track.
    "tall": height of the print that may still stand on the bed: until the witness has seen the bare bed, or somebody has said that it is off.
    "pending": name of a print whose start was ordered and that nobody has seen begin yet. A printer may begin late, and time alone cancels no order: until this is settled, hands off,
    and nothing else is ordered, also after a restart (settled, off). "move": the same for the bed: the marker behind a move whose end nobody has seen. "other": the same for an order that another program has given (closed, off).
    Only the program that holds the lock writes this file. The others leave a note of their own beside it, which "run" takes in."""
    def __init__(s, folder):
        s.folder = folder; os.makedirs(folder, exist_ok=True); s.path = os.path.join(folder, 'queue.json')
        s.d = dict(jobs=[], phase='', halt='', rail=0, blanks=0, count_note='', next=1, note='', bed='', ask=None, number=1000 + secrets.randbelow(8000), tall=0, pending='', move=0, other='')      # a new folder begins somewhere: two printers side by side must not count alike
        try: s.d.update({k: v for k, v in read(s.path).items() if k in s.d})
        except FileNotFoundError: pass                                # only a file that is not there means a new queue. One that cannot be looked at just now stops everything: it may hold an open order
    def save(s): write(s.path, s.d)
    def set(s, job=None, **kw):
        jk = {k[4:]: kw.pop(k) for k in list(kw) if k.startswith('job_')}
        if job: job.update(jk)
        s.d.update(kw); s.save()
    def moving(s, mark):
        """Printer.moves calls it: mark before an order goes to the bed, 0 when its end has been seen."""
        old = s.d['move']
        try: s.set(move=mark, note=s._fresh() if mark else s.d['note'])
        except OSError:
            if mark: s.d['move'] = old                                # it could not be written down, so nothing goes out
            raise
    # ---- notes: may be left at any time, also while "run" is going on. Every note is a file of its own
    def _note(s, kind, d): write(os.path.join(s.folder, '%s_%020d_%s.json' % (kind, time.time_ns(), os.urandom(2).hex())), d)
    def _notes(s, kind):
        """OSError if the folder cannot be read. glob would call that "nothing there", and a "no" that nobody can see has to stop, too."""
        return sorted(os.path.join(s.folder, n) for n in patiently(lambda: os.listdir(s.folder)) if n.startswith(kind + '_') and n.endswith('.json'))
    def add(s, src, limits):
        """Checks a file, copies it and leaves it for the queue. Returns the job's name."""
        stem = re.sub(r'[^A-Za-z0-9_-]+', '_', os.path.basename(src).split('.')[0])[:30] or 'job'; name = 'x1c_%s_%s' % (stem, os.urandom(3).hex()); dst = os.path.join(s.folder, name + '.gcode.3mf')
        m, digest = gcodefile.take(src, dst, limits, os.path.join(s.folder, 'profiles')); s._note('new', dict(name=name, file=dst, sha256=digest, source=os.path.abspath(src), print=m)); return name
    def correct(s, **n):
        """rail or blanks: so many plates are there. Only a count: it never lets anything move by itself."""
        s._note('count', n); return n
    def answer(s, id, yes):
        """yes: True, or None = a new number, please. The first word stands."""
        p = os.path.join(s.folder, 'answer_%s.json' % id)
        if not os.path.exists(p): write(p, dict(yes=yes))
    def refuse(s):
        """Somebody says "no". That belongs to no question: whatever is asked or done just then, nothing new begins."""
        s._note('no', {})
    def refused(s): return bool(s._notes('no'))
    def _answers(s): return glob.glob(os.path.join(glob.escape(s.folder), 'answer_*.json'))
    def new(s): return s._notes('new')
    # ---- only with the lock
    def notes(s):
        """Takes in what was left. Never called while plates are moving. Saved before the note is deleted; a note that was already taken in is
        only deleted."""
        for p in s.new():
            j = read(p)
            if not any(x['name'] == j['name'] for x in s.d['jobs']): s.d['jobs'].append(dict(j, id=s.d['next'], status='waiting', why='')); s.d['next'] += 1; s.save()
            patiently(lambda: os.remove(p))
        for p in s._notes('count'):
            n = read(p); k = os.path.basename(p)
            if k != s.d['count_note']: s.set(count_note=k, **{x: n[x] for x in ('rail', 'blanks') if x in n})      # the last one that was taken in, if it could not be deleted then. Not ">": a computer's clock can be set back
            patiently(lambda: os.remove(p))
    def late(s):
        """A count that was said while plates were moving: nobody knows for which moment it was meant."""
        try: N = s._notes('count')
        except OSError: return True                                   # nobody can tell: say it again
        for p in N: patiently(lambda: os.remove(p))
        return bool(N)
    def heed(s):
        """Read directly before everything that moves, at every wait, and before a start. A "no" is deleted only here, or when all has stopped anyway."""
        why = s.d['halt'].split('Before that: ')[-1]                  # what had stopped it earlier must not be forgotten over this
        try: no = s.calm()
        except OSError as e: raise Halt('whether a person has said no cannot be read: %s' % e)
        if no: raise Halt(NO + ('. Before that: ' + why if why not in ('', NO) else ''))
    def calm(s):
        N = s._notes('no')
        for p in N: patiently(lambda: os.remove(p))
        return bool(N)
    def stopped(s, why):
        """All has stopped. A "no" that is still there has got what it wanted."""
        try: s.calm()
        except OSError: pass                                          # then it stops the next run as well
        s.set(halt=why, ask=None)
    def answered(s, id):
        p = os.path.join(s.folder, 'answer_%s.json' % id)
        if not os.path.exists(p): return None
        a = read(p); patiently(lambda: os.remove(p)); return a
    def waiting(s): s.notes(); return next((j for j in s.d['jobs'] if j['status'] == 'waiting'), None)
    def active(s): return next((j for j in s.d['jobs'] if j['status'] == 'printing'), None)
    def _fresh(s): return '' if s.d['note'].startswith(('AT REST', 'HANDS OFF')) else s.d['note']      # what was true at the last stop is over
    def strange(s, order):
        """Writes down that another program has given an order. A start stays, whatever comes after it."""
        if order and s.d['other'] not in Printer.STARTS and s.d['other'] != order: s.set(other=order, note=s._fresh())
    def ordered(s): return bool(s.active() or s.d['pending']), s.d['pending'], s.d['move'], s.d['other']      # a print may be going on, or may still begin; the bed may still move (hands)
BUSY = ('PREPARE', 'RUNNING', 'PAUSE', 'SLICING')
class Runner:
    LOST = 120.        # s in which the printer may say something that makes no sense
    STARTS = 240.      # s in which the printer must begin our job
    PATIENCE = 3600.   # s to wait for the network while nothing is moving and nothing has been started
    EYES = 45.         # s: so long a camera's look may take, from the picture to the answer. The next step still has to follow within SOON
    ANSWER = 60.       # s: so long a person has, from the number to the answer
    PROOF = 5.         # s: a start order goes out at most so long after printer and board were asked
    FRESH = 3600.      # s after the end of a print in which its plate may leave without a person having looked. Sending the next file and the cooling of the bed fall into this time
    COOLS = 3 * 3600.  # s after which a bed that is still warm is no longer waited for
    dry = False      # a change without a print
    def __init__(s, store, printer, board, places=3, limits=gcodefile.LIMITS, eyes=person, h=Z, sleep=time.sleep, clock=awake, log=print, reach=REACH):
        s.q = store; s.p = printer; s.b = board; s.places = places; s.h = h; s.limits = limits; s.eyes = eyes; s.sleep = sleep; s.clock = clock; s.log = log; s.reach = reach; s.seen = set(); s.blind = ''; s.looked = s.shot = 0.
        if printer: printer.tell = store.moving; printer.warn = log
    def run(s, clean=False):
        """Works until the queue is empty or something is not as it should be. Returns the reason. clean: whatever the queue remembers about
        the bed is wrong, a person has put a clean plate on it."""
        d = s.q.d; ended = None                                       # when the last print was last seen going on. None: nobody knows
        try:
            if clean and s.q.d['pending']: raise Halt(UNSEEN % s.q.d['pending'] + WATCH + OFF)
            if clean and s.q.active(): raise Halt('job %s is still marked as printing: "run" goes on watching it, "remove %d" gives it up' % (s.q.active()['name'], s.q.active()['id']))
            s._wake(); s.q.set(**(dict(bed='') if clean else {}))
            (lowered if s.q.active() else settled)(s.q, s.p, s.sleep, s.clock, s.log)
            while True:
                s.q.heed(); job = s.q.active()
                if job: s.q.set(halt=''); s.log('watching job %s' % job['name']); ended = s._watch(job); continue       # nothing new is started here
                alone(s.q, s.p); job = s.q.waiting()
                if not job: s.q.set(note='queue is empty'); return 'queue is empty'
                s._next(job, ended); ended = None
        except (Halt, OSError) as e: s.q.stopped(str(e)); s.q.strange(s.p.foreign); s.log('STOP: %s' % e); return str(e)      # what that means for hands is said by the end of the command (__main__.ending), once
    def _wake(s):
        """What an earlier run has left behind."""
        d = s.q.d
        if d['phase']: s.q.set(halt=d['halt'] or 'the program was interrupted in the middle of a plate change (step "%s")' % d['phase'], bed='')
        for p in s.q._answers(): patiently(lambda: os.remove(p))
        s.q.set(ask=None)
    # ---- waiting and asking. Nothing moves in here
    def _say(s, t):
        if s.q.d['note'] != t: s.q.set(note=t); s.log(t)
    def _patient(s, f):
        """For everything that is asked while nothing moves: a router that restarts is no reason to give up."""
        end = s.clock() + s.PATIENCE
        while True:
            s._heed()
            try: v = f(); s.p.alone(); return v
            except Away as e:
                if s.clock() > end: raise
                s._say('waiting: %s' % e); s.sleep(10)
    def _heed(s):
        """At every wait: a "no" stops it, and so does an order of another program, also while a person is being asked or sees to the track."""
        s.q.heed(); s.p.alone()
    def _look(s): return s._patient(lambda: look(s.b, s.sleep, s.clock))
    def _picture(s):
        """Picture from the printer's camera as a file, or ''. shot: when it was asked for. Always taken in the same way, so that what "photo" shows
        about the age of a picture (docs/TEST_PLAN.md, step 13) holds for every look: a first one is thrown away, it only shows whether the next one is another."""
        p = os.path.join(s.q.folder, 'look.jpg'); s.shot = s.clock()
        try:
            for i in (0, 1):
                if i: s.sleep(1)
                s.shot = s.clock(); raw = s.p.photo(); k = hashlib.sha256(raw).digest()
                if k in s.seen: raise OSError('the camera has sent a picture that it had sent before: it hangs, or somebody plays old ones')      # two real pictures are never equal to the last byte
                s.seen.add(k)
            with open(p + '.part', 'wb') as f: f.write(raw)
            patiently(lambda: os.replace(p + '.part', p)); s.blind = ''; return p
        except (OSError, ValueError, Halt) as e:                      # an old picture must not be taken for a new one
            if str(e) != s.blind: s.blind = str(e); s.log('no picture: %s' % e)
            try: patiently(lambda: os.path.exists(p) and os.remove(p))
            except OSError: pass                                      # another program holds it open. Nothing points to it any more
            return ''
    def _person(s, kind, text, warn=True):
        """Waits for "ok NUMBER" or "no" and returns the moment just before the number was shown. text(): the question. warn: ten seconds pass before anything moves.
        Not after a look at the bed: there the question itself has said that it goes on at once, because in those ten seconds somebody could touch what was just looked at.
        Nobody can tell when an ok was typed: over a bad connection, or if this program or the computer has stood still, it comes minutes late and
        looks like new. But it names the number, and no number ever comes back: they only rise, also from one run to the next, and by steps that nobody can guess. So
        it is not older than its number. If that is more than ANSWER ago, it proves nothing any more, and the same question gets another number. So it
        does for everything else that is typed: somebody has come and wants to answer now. A "no" needs no number and always counts."""
        while True:
            for p in s.q._answers(): patiently(lambda: os.remove(p))
            q = text(); t = s.clock(); k = s.q.d['number'] + 1 + secrets.randbelow(20); n = str(k); s.q.set(number=k, ask=dict(id=n, kind=kind, text=q), note='waiting for an answer')
            s.log('%s  Look now, then answer within a minute: "ok %s" or "no". Later than that: press Enter first, then you get a new number' % (q, n))
            while not (a := s.q.answered(n)): s.sleep(1); s._heed()
            if a['yes'] and s.clock() - t <= s.ANSWER:
                s.q.set(ask=None)
                if warn: s._warn()
                return t
    def _see(s, kind, a):
        """Second witness for what the switches say. a: the look that has proven it. Returns a new look, nothing may have moved in between, and the
        moment for which the answer holds."""
        while True:
            ok, why = None, ''
            for i in range(0 if s.eyes is person else 3):             # a camera or a service that is away for a moment is no reason to wake somebody. An answer is never asked for again
                p = s._picture(); t = s.shot                          # what a picture shows is as old as the picture, not as the answer
                try: ok, why = s.eyes(kind, p)
                except Away as e:
                    s.log(str(e))
                    if i < 2: s.sleep(60)
                    continue
                if not ok or s.clock() - t <= s.EYES: break
                s.log('%s: but the picture is %d s old by now' % (why, s.clock() - t)); ok, why = None, ''
            if ok is False: raise Halt('%s, and the switches had seen nothing wrong' % why)
            if ok is None:
                if why: s.log(why)
                t = s._person(kind, lambda: PERSON['dry' if s.dry and kind == 'clean' else kind], False)
            elif why: s.log(why)
            b = s._look()
            if not unchanged(a, b): raise Halt('something moved at the switches while the question was open')
            if s.clock() - t <= SOON: s.looked = t; return b, t
            s._say('the answer is too old by now: the same question once more')
    def _begin(s, text):
        """Before a first movement. Returns name of the last job, state of the printer, and the moment for which the answer holds."""
        v = s._patient(s.p.fresh); resting(v); homed(v); who = last_job(v); d = s.q.d
        def ask(): s.q.notes(); return '%s%s The ladder is parked, the track stands at its mark, every blank between its own marks and none further in, the door is open, nothing is in the way of bed and ladder, %d finished plates and %d blanks are on the track (if not: first "rail N" or "blanks N", then Enter), nobody has started anything at the printer\'s screen or from another program, and nobody has a hand in the machine.' % ('It had stopped: %s. ' % d['halt'] if d['halt'] else '', text, d['rail'], d['blanks'])
        while True:
            t = s._person('begin', ask)
            w = s._patient(s.p.fresh); resting(w, who, v['gcode_state']); homed(w); s.q.set(halt='')
            if s.clock() - t <= SOON: return who, v['gcode_state'], t
            s._say('the answer is too old by now: the same question once more')
    def _warn(s):
        """Ten seconds in which somebody can still change his mind."""
        s._say('the machine moves in 10 s: step back. "no" stops it')
        for _ in range(10): s.sleep(1); s._heed()
    # ---- from one print to the next
    def _next(s, job, ended):
        p = gcodefile.over(job['print'], s.limits)       # the limits may have changed since the job was added
        if p: raise Halt('job %s: %s' % (job['name'], '; '.join(p)))
        entry, raw = gcodefile.snapshot(job['file'], job['sha256']); s._say('sending %s to the printer' % job['name'])
        s._patient(lambda: (resting(s.p.fresh()), s.p.upload(os.path.basename(job['file']), raw)))      # the slow part comes first: nothing has been promised yet
        s._start(job, entry, s._change(ended) if s.q.d['bed'] else s._plate())
    def _late(s, e, n, then):
        """Not for ever: a printer that takes so long for every answer would let the same question come again and again."""
        t = s.clock(); s.p.fresh(); t = s.clock() - t
        if n >= 2: raise Halt('%s, three times in a row. Answer sooner, or printer and network are too slow: the last report took %.0f s' % (e, t))
        s._say('%s (the last report of the printer took %.0f s): %s' % (e, t, then)); return n + 1
    def _plate(s):
        """A person has put a plate on the bed. It goes to where every print begins."""
        n = 0
        while True:
            who, state, t = s._begin('Take the old plate with its print off the bed, and put a clean plate straight on the bed, against the stops at the rear.'); c = Change(s.p, s.b, lambda n: s.q.set(phase=n), s.sleep, s.clock, who, state, s._see, s.h, t, s.q.heed, s.reach)
            try: c.rest(); s.q.set(tall=0); c.first(); return c
            except Late as e: n = s._late(e, n, 'the same question once more')
    def test(s, slowly=False):
        """One change without printing, with both questions, exactly as before a print. slowly: a person says "ok" to every single step. Stops with an exception."""
        s.dry = True
        try:
            s._wake(); s._room(); s._cool(); who, state, t = s._begin('A plate has to lie straight on the bed, empty or with a test weight on it.')
            exchange(s.q, s.p, s.b, s.places, s.h, who, state, s._see, s.sleep, s.clock, s.log, t, pause=(lambda n: s._person('step', lambda: 'Next step "%s": %s.' % (n, STEPS[n]))) if slowly else None, reach=s.reach).confirm(); s.q.set(phase='', note='plate changed and looked at: %d finished, %d blanks' % (s.q.d['rail'], s.q.d['blanks']))
        except Halt as e: s.q.stopped(str(e)); raise
        finally: s.dry = False
    def trial(s, src):
        """For docs/MEASURE.md: sends one file and prints it, without changer and without board. A person has put a plate on and stands beside it. The name
        is as long as that of any job can be (add): a printer that cuts names off would make the queue stop, and here it shows."""
        name = 'x1c_trial_%s_%s' % ('x' * 24, os.urandom(3).hex()); dst = os.path.join(s.q.folder, name + '.gcode.3mf'); m, digest = gcodefile.take(src, dst, s.limits, os.path.join(s.q.folder, 'profiles'))
        try:
            entry, raw = gcodefile.snapshot(dst, digest); resting(s.p.fresh()); s._say('sending %s to the printer' % name); s.p.upload(os.path.basename(dst), raw)
            s._say('it has arrived. Starting'); v = s.p.fresh(); resting(v); homed(v)
            s._heed(); s.q.set(tall=m['height'], pending=name); s._order(dst, entry, name); s._watch(dict(name=name, file=dst, seen=False)); resting(s.p.fresh(), name, 'FINISH')
        finally:
            s.q.set(bed='', note='trial: its start was ordered, and nobody has seen it begin' if s.q.d['pending'] else 'trial is over')
            if os.path.exists(dst): os.remove(dst)
        return name
    def _change(s, ended):
        """Takes the last print out and a clean plate in, as soon as there is room, a blank, and the bed has cooled down."""
        name = s.q.d['bed']; z = next((j['print'].get('rest') for j in s.q.d['jobs'] if j['name'] == name), None)
        n = 0
        while True:
            v = s._patient(s.p.fresh)
            try: resting(v, name, 'FINISH')
            except Halt as e: s.q.set(bed=''); raise Halt('%s. Nobody knows any more what lies on the bed: put a clean plate on it, then "run"' % e)
            if s._room(): ended = None                                # somebody has been at the machine
            s._cool(name, 'FINISH')
            if ended is None or s.eyes is person or s.clock() - ended > s.FRESH: _, _, t = s._begin('The finished print %s has to lie on its plate on the bed, as it was printed. (If a clean plate lies there already: say no, then "run --clean".)' % name)
            else: t = s.clock(); s._warn()                            # with a witness nobody was asked. A person who answers anyway is asked before the change as well: he may just be refilling, and no switch feels a blank that he pushes too far in. If the computer sleeps now, a hand may be on the machine when it wakes
            if s._room(): ended = None; continue                      # something was put there in the meantime
            try: return exchange(s.q, s.p, s.b, s.places, s.h, name, 'FINISH', s._see, s.sleep, s.clock, s.log, t, z, reach=s.reach)
            except Late as e: n = s._late(e, n, 'a person has to look first'); ended = None      # nothing has moved yet
    def _room(s):
        """Waits while the track is full or no blank is left. Returns whether that was so. Then somebody has to be at the machine, and neither a switch nor a
        count says that he is away from it again: "begin" has to follow."""
        was = False
        while True:
            b = s._look(); s.q.notes()
            if s.q.d['rail'] >= s.places or b['full']['on']: t = 'ready for the next plate, but the track is full. Take finished plates off, then say how many are left: "rail N"' + ('' if b['full']['on'] else '. (This is by the count alone: the switch at the last place feels no plate. If one stands there, check that switch)')
            elif s.q.d['blanks'] < 1: t = 'ready for the next plate, but no blanks are left. Put some on the track, each to its own marks and never further in (it would lie under the bed), then say how many there are: "blanks N"'
            else: return was
            was = True; s._say(t); s.sleep(5); s._heed()
    def _cool(s, who=None, state=None):
        """Waits until the bed is cold enough. Nothing moves meanwhile, and nobody else may use the printer."""
        end = s.clock() + s.COOLS
        while True:
            v = s._patient(s.p.fresh); resting(v, who, state); t = v.get('bed_temper')
            if isinstance(t, (int, float)) and t <= COLD: return
            if s.clock() > end: raise Halt('the bed does not cool down: %s C, at most %g for a change' % (t, COLD))
            s._say('ready for the next plate as soon as the bed is at %g C' % COLD); s.sleep(10); s._heed()
    def _start(s, job, entry, c):
        """c: the Change that has brought the plate. The second witness comes first, and everything else that may take time, also every message. Then the last look,
        and directly behind it the order. Nothing has moved between "up" and this."""
        for again in (1, 1, 0):
            a = c.confirm(); s.log('start ' + job['name'])
            try: s.q.set(job, job_status='printing', job_seen=False, bed='', phase='', tall=job['print']['height'], pending=job['name'], note='starting ' + job['name'])      # written down before the order goes out
            except OSError: job.update(status='waiting'); s.q.d.update(phase='start', tall=0, pending=''); raise      # it could not be written down, so no order goes out
            try: s._still(a, c)
            except Away as e:                                         # what was seen is too old by the time the network is back: look again
                s.q.set(job, job_status='waiting', phase='start', pending='')
                if not again: raise Halt('three times no start: %s' % e)
                s._say('waiting: %s' % e); s.sleep(10); s._patient(s.p.fresh); s._look(); continue
            except BaseException: s.q.set(job, job_status='waiting', phase='start', pending=''); raise      # also Ctrl+C: nothing has been sent
            try: s._order(job['file'], entry, job['name'])            # nothing may stand between this and the last look
            except Halt as e: s._end(job, str(e))
            return
    def _still(s, a, c):
        """The last look before a start: printer at rest as before and not moved by anybody, ladder parked and every switch as in the look a. If the answers took
        long, all of it is asked again. The look of the second witness must not be older than SOON either."""
        for _ in range(5):
            t = s.clock(); s.p.still(s.p.fresh(), c.who, c.state); b = look(s.b, s.sleep, s.clock, 5.)
            if not unchanged(a, b) or b['moving'] or not b['park']['on'] or any(b[n]['on'] for n in FRONT + ('in', 'out')): raise Halt('something has moved since the clean plate was looked at')
            if s.clock() - s.looked > SOON: raise Away('too long since the last look at the clean plate')
            s.q.heed(); s.p.alone()
            if s.clock() - t <= s.PROOF: return
        raise Away('printer and board answer too slowly for a start')
    def _order(s, file, entry, name):
        try: s.p.start(os.path.basename(file), entry, name)
        except Away as e: s.log(str(e))                               # the order may have arrived all the same: watching will tell. It is never sent twice
        except Halt: s.q.set(pending=''); raise                       # the printer itself has said no
    def _watch(s, job):
        """Until the print is over. Returns the last moment at which it was seen going on, or None. That is when the printer has last said so in as many words:
        most of its reports only tell a temperature, and the lost one may have been "finished". If this program or the connection has stood still, a report
        that was on its way meanwhile may be as old as that: what comes in the next minute proves nothing."""
        t0 = news = sure = now = s.clock(); was = seen = None; trust = 0.; proved = None
        while True:
            last = now; now = s.clock()
            if now - last > s.LOST: seen = None; trust = now + 60
            said = s.p.said; v = s.p.report(); said = min(now, said); s.q.notes(); s.q.heed()      # said first: a "finished" that comes in between must not lend its time to the "RUNNING" before it
            s.q.strange(s.p.foreign)                                  # at once: the row goes on to the end of our print, and this program may not
            if not job['seen']: s.p.alone()                           # our print has not begun, and somebody moves the bed with its clean plate
            if v is None:                                             # a print goes on without us, so there is no hurry. The job stays "printing": "run" can take it up again
                if now - news > s.LOST: s._say('no news from the printer. Trying again'); was = None
                if now - news > s.PATIENCE and not job['seen']: raise Halt('no news from the printer')
                sure = now; s.sleep(3); continue
            if now - news > s.LOST: trust = now + 60; said = 0.
            news = now; g = v.get('gcode_state'); who = last_job(v); ours = who == job['name']; busy = g in BUSY; e = v.get('print_error')
            def twice(test):                                          # one late report settles nothing (Printer.agreed)
                try: return s.p.agreed(test)
                except Away: return None
            same = lambda *g: twice(lambda x: last_job(x) == job['name'] and x.get('gcode_state') in g)
            if ours and busy and said >= trust and (proved is not None and now - proved < 300 or same(*BUSY)):      # "it has just ended" lets the next change begin without a question (FRESH): one old report must not say so
                seen = said; proved = now if proved is None or now - proved >= 300 else proved
            if ours and busy and not job['seen'] and same(*BUSY): s.q.set(job, job_seen=True, pending='')
            if ours and busy and g != was: was = g; s._say('printer is paused: it needs you' if g == 'PAUSE' else 'printing ' + job['name'])
            if job['seen'] and who and not ours and twice(lambda x: last_job(x) == who): s._end(job, 'another job is on the printer: %s' % who)
            if ours and g == 'FAILED' and job['seen'] and same('FAILED'): s._end(job, 'the print failed or was cancelled (error %s)' % e)
            if not job['seen'] and now - t0 > s.STARTS: raise Halt('the printer did not start the job within %d min (state %s, error %s). It may still do so at any moment. Are LAN mode and Developer Mode on?' % (s.STARTS / 60, g, e))      # the job stays open: time alone cancels no order
            last_word = job['seen'] and ours and g == 'FINISH' and same('FINISH')
            if last_word:
                e = last_word.get('print_error')
                if e: s._end(job, 'the print ended with error %s' % e)
                s.q.set(job, job_status='printed', bed=job['name'], note='last print is ready on the bed')
                try: os.remove(job['file'])                           # our copy; the owner's file stays where it is
                except OSError: pass
                return seen
            if ours and busy or not job['seen']: sure = now
            elif now - sure > s.LOST: s._end(job, 'the printer no longer says what it is doing (state %s, job %s, error %s)' % (g, who, e))
            s.sleep(1)
    def _end(s, job, why): s.q.set(job, job_status='failed', job_why=why, bed='', pending=''); raise Halt(why)
def exchange(q, printer, board, places, h=Z, who=None, state=None, see=None, sleep=time.sleep, clock=time.monotonic, log=print, yes=None, z=None, pause=None, reach=REACH):
    """One plate change, with everything written down. Returns the Change, which knows the new plate; "confirm" has to follow. yes: when a person was
    asked, if just before. Late: that is too long ago, and nothing has moved or been forgotten. z: where the last print has left the bed. pause(step): waits for a person before every single step."""
    if who is None: v = printer.fresh(); resting(v); who = last_job(v); state = v['gcode_state']
    q.notes(); old = q.d['bed']; q.set(phase='begin', bed='', note='changing the plate')
    def mark(n):
        q.set(phase=n)
        if pause and n not in ('look', 'peel'):                       # peel follows grip at once: the motor must still hold the ladder
            pause(n); c.yes = None; c.done = clock()                  # the person has just said: go on
            if n in LADDER: c.again()                                 # it may have taken long, and somebody may have moved the bed at the screen
    c = Change(printer, board, mark, sleep, clock, who, state, see, h, yes, q.heed, reach)
    try: c.run(lambda: q.set(rail=q.d['rail'] + 1, ), lambda: q.set(blanks=q.d['blanks'] - 1, tall=0), places - q.d['rail'], q.d['blanks'], z)
    except Halt as e:
        if type(e) is Late and q.d['phase'] == 'clear': q.set(phase='', bed=old); raise
        raise Halt('plate change failed at the step "%s": %s' % (q.d['phase'], e))
    finally:
        if q.late(): q.set(rail=places, blanks=0); log('the number of plates was said while they were moving. Say it again: "rail N", "blanks N"')
    q.set(phase='', halt='', note='plate changed: %d finished, %d blanks' % (q.d['rail'], q.d['blanks'])); log(q.d['note']); return c
# ---- a start that nobody has seen
UNSEEN = 'the start of %s was ordered, and nobody has seen it begin. It may begin at any moment: HANDS OFF, the plate stays where it is. '
WATCH = 'Plain "run" goes on watching for it. '
UNENDED = 'a move of the bed was ordered, and nobody has seen its end. It may begin or go on at any moment, however long everything has stood still: HANDS OFF. "python -m x1cqueue still" waits for it. '
def alone(q, printer):
    """Raises Halt if another program has given the printer an order, now or in an earlier run."""
    q.strange(printer.foreign)
    if q.d['other']: raise Halt(OTHER % q.d['other'] + OFF)
def lowered(q, printer, sleep=time.sleep, clock=time.monotonic, log=print, patience=100.):
    """Before anything new is ordered, and before a hand goes in. Raises Halt as long as a move of the bed that an earlier step or program has ordered may still come: its own marker has to stand in the printer's status."""
    end = clock() + patience; told = False
    while q.d['move']:
        if printer.agreed(lambda v: v.get('stg_cur') == q.d['move']): q.set(move=0)
        elif clock() > end: raise Halt(UNENDED + OFF)
        else: told or log('HANDS OFF. Waiting up to %d s for the end of a move of the bed' % patience); told = True; sleep(5)
def settled(q, printer, sleep=time.sleep, clock=time.monotonic, log=print):
    """The same, and for a start that nobody has seen: it is settled when the printer shows it going on. That it shows its name and says that it is over proves nothing:
    a report may join the new name to the old state, nobody knows for how long. Nor does a person's word: one mistake, and the plate is taken off before a print begins."""
    alone(q, printer); lowered(q, printer, sleep, clock, log); n = q.d['pending']
    if not n: return
    if printer.agreed(lambda v: last_job(v) == n and v.get('gcode_state') in BUSY): q.set(pending=''); return
    raise Halt(UNSEEN % n + OFF)
def closed(q, printer):
    """A person has closed the other program and has seen the end of what it ordered."""
    if not q.d['other']: raise Halt('no order of another program is open')
    if not printer.agreed(lambda v: v.get('gcode_state') in ('IDLE', 'FINISH', 'FAILED')): raise Halt('the printer is still busy, or says different things one after the other')
    q.set(other='', note=q._fresh())
def off(q, printer, sure=False):
    """A person says that the printer was switched off at its plug since the last start or move was ordered: that alone takes an order back that it has never shown. It proves it: afterwards the printer no longer knows how high its bed
    stands. sure: for one that says otherwise. What was open is failed."""
    v = [printer.fresh(), printer.fresh()]; resting(v[0]); resting(v[1])      # twice: one report may be old
    if not sure and any(flags(x) & 4 for x in v):                      # one of the two still knows it
        raise Halt('the printer still knows how high its bed stands: it has not been switched off since, or was homed again. Switch it off at its plug for half a minute, on again, do not home it, then "off". (If it says this although it was just off: "off --sure")')
    j = q.active(); q.set(pending='', bed='', move=0, other='', note=q._fresh())
    if j: q.set(j, job_status='failed', job_why='the printer was switched off')
# ---- single moves, for measuring and set-up. Whatever needs bed and ladder together is done by "exchange", step by step if one likes
def bed(q, printer, z, h=Z, board=None, sleep=time.sleep, clock=time.monotonic, rest=0, empty=False):
    """Brings the bed to the height z. rest: then waits so many seconds and looks whether the printer still shows our marker and knows its height. board: as soon as there is one, the ladder has to be parked: there it is out of the bed's way at every height.
    empty: a person says that nothing stands on the bed, at most a plate."""
    if not 20 <= z <= 250: raise Halt('bed Z: from 20 (up) to 250 (down)')
    if empty: q.set(tall=0)
    if board and q.d['phase'] and z < h['clear'] and not empty: raise Halt('a plate change has stopped in the middle (step "%s"). Follow docs/OPERATION.md, "When it stops". The bed goes no higher than "bed %g" now: a tall print could still stand on it. If nothing does: "bed %g --empty"' % (q.d['phase'], h['clear'], z))
    if z < min(q.d['tall'] + 5, h['clear']) and q.d['tall']: raise Halt('the last print, %g mm high, may still stand on the bed: its top would meet the print head. Take it off, then "bed %g --empty"; until then not higher than "bed %g"' % (q.d['tall'], z, min(q.d['tall'] + 5, h['clear'])))
    v = printer.fresh(); resting(v); homed(v)
    def guard():
        if board:
            b = look(board, sleep, clock, 5.)
            if b['moving'] or not b['park']['on'] or b['in']['on'] or b['out']['on']: raise Halt('the ladder is not parked. Push it by hand until only the switch "park" is pressed (its motor has no current)')
        q.heed()
    printer.forget(); guard(); q.set(bed=''); printer.moves('M17 X1.2 Y1.2 Z0.75\nG90\nG1 Z%.1f F600' % z, last_job(v), v['gcode_state'], sleep, clock, guard=guard)
    end = clock() + rest
    while clock() < end: sleep(1); q.heed(); printer.alone()
    if rest:
        w = printer.fresh(); resting(w, last_job(v), v['gcode_state']); homed(w)
        printer.alone()
        if w.get('stg_cur') != printer.mark: raise Halt('the marker of the last move is gone after %d s (%s instead of %s)' % (rest, w.get('stg_cur'), printer.mark))
    return v
def ladder(q, board, ways, sleep=time.sleep, clock=time.monotonic):
    """Moves the ladder of a track that stands alone on a table: nobody looks at the bed. All ways in one go, because every start of the program restarts the UNO, and
    then it no longer knows that the ladder grips."""
    a = look(board, sleep, clock, 5.); mm = []; reach = []
    def see(patience):
        b = look(board, sleep, clock, patience)
        if b['boot'] != a['boot']: raise Halt('the board restarted')
        return b
    for to in ways:
        try: mm.append(round(travel(board, to, see, q.heed, sleep, clock), 1))
        except Halt as e: raise Halt('"%s" (after %s): %s' % (to, ', '.join('%s %g mm' % x for x in zip(ways, mm)) or 'nothing', e))
        if to == 'in': reach.append(see(5.)['reach'])
        sleep(.6)
    return dict(mm=mm, reach=reach, **{n: x['on'] for n, x in see(5.).items() if isinstance(x, dict)})

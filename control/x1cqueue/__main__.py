"""python -m x1cqueue COMMAND   Every answer is one JSON object, so that a person, a script or an agent can use it.
  check FILE...      look at sliced files without queueing them
  add FILE...        check and put at the end of the queue; also while "run" is going on
  run                watch the running print, change plates, start prints, until the queue is empty. Before it moves anything it asks you
                     to look at the machine (with Astra as the witness only the first time). Ctrl+C is safe at any time
  run --clean        the same, but forget the last print: you have taken it off yourself
  ok NUMBER          yes to the question that "run" is asking. The number is good for a minute: look at the machine, then type it. After that, "ok"
                     without a number brings a new one (in the window of "run": just Enter). "ok" is a statement about the machine itself, as you
                     have just seen it, not about a picture; a program must not say it for you
  no                 at any time, with or without a question: "run" begins nothing new and ends. The ladder stops at once; a step of the bed or a print that is
                     going on is finished by the printer all the same: if a hand is in the machine, only the plugs help
  status             queue, open question, last note, board
  rail N, blanks N   N finished plates, or N blanks, are on the track now. Also while "run" is going on, and in its window
  remove ID          take a waiting job out, or give up one that is marked as printing. Not while "run" is going on: end that first (Ctrl+C)
  still              after every stop, before a hand goes in: waits until every move of the bed that was ordered has been seen to end, and says whether the printer is at rest
  closed             you have closed another program that had given the printer an order, and have seen the end of what it ordered
  off [--sure]       you have switched the printer off at its plug, because a print was ordered and never began: only that takes the order back. Then the queue goes on.
                     --sure: also if the printer says that it still knows how high its bed stands
  exchange           one plate change without printing, with an empty plate on the bed. exchange --steps: waits for your "ok NUMBER" before every single step
Single commands for measuring and set-up. They move at once and ask nobody:
  bed Z              brings the bed to the height Z (20 to 250, bigger = lower). Z has to be homed: home the printer at its screen once. With the changer
                     mounted, the ladder has to be parked. Never above Z = height of the print that stands on the bed: its top would meet the print head.
                     The queue remembers how high its last print was, and refuses. bed Z --empty: you say that nothing stands on the bed, at most a plate
  ladder in out in park --alone   only for a track that stands on a table, away from the printer (one exception, to measure "reach" anew: docs/TEST_PLAN.md, step 6): these ways of the ladder one after another. "grip", after "in": 8 mm out,
                     where it takes hold of a finished plate; after it only "out"
  bed Z N            the same, then waits N seconds and looks whether the printer still shows the marker of this move (docs/MEASURE.md, B)
  switches [N]       the seven switches; N: watch them for N seconds and tell every change
  trial FILE         sends one file and prints it, without changer: put a plate on yourself. Only as long as "board" is not set
  photo              picture from the printer's camera, when it was asked for and when it came. photo ask: files the picture and says how Astra answers both
                     questions about it. photo ask FILE: the same for a picture that exists already. photo keep bare, photo keep clean: you say that the bed is
                     bare now, or that a clean plate lies straight on it. The picture becomes the example with which Astra compares
Settings: ~/.x1cqueue/config.json, see control/config_example.json and control/README.md."""
import json, os, queue, shutil, signal, sys, threading, time
from . import Halt, gcodefile
from .board import NAMES, Board
from .change import REACH, Z, heights, look
from .eyes import ASK, KEPT, eyes
from .printer import OFF, OTHER, Printer, door, hands, strangers
from .runner import NO, UNENDED, UNSEEN, WATCH, Runner, Store, bed, closed, ladder, lowered, off, settled
HOME = os.environ.get('X1CQUEUE_HOME') or os.path.join(os.path.expanduser('~'), '.x1cqueue')
def config():
    p = os.path.join(HOME, 'config.json')
    if not os.path.exists(p): raise Halt('settings missing: ' + p)
    try:
        with open(p, encoding='utf-8-sig') as f: return {k: v for k, v in json.load(f).items() if v not in (None, '')}      # Windows PowerShell puts a mark in front of the text
    except (ValueError, AttributeError) as e: raise Halt('%s cannot be read, look at its commas and quotes: %s' % (p, e))
def number(rest, what):
    if len(rest) != 1 or not rest[0].isdigit(): raise Halt(what)
    return int(rest[0])
def limits(c):
    h = heights(c.get('heights', Z)); d = dict(gcodefile.LIMITS, slots=len(c.get('slots', [0])) if c.get('ams') else 0, grams=float(c.get('max_grams', 500)), z=float(c.get('max_height', 160)), **{k: h[k] for k in ('file', 'hold')})
    return {k: tuple(v) if isinstance(v, list) else v for k, v in dict(d, **c.get('limits', {})).items()}
class Lock:
    """Only one "run" at a time. The system frees it even after a crash."""
    def __enter__(s):
        s.f = open(os.path.join(HOME, 'run.lock'), 'a+'); s.f.seek(0)
        try:
            if os.name == 'nt': import msvcrt; msvcrt.locking(s.f.fileno(), msvcrt.LK_NBLCK, 1)
            else: import fcntl; fcntl.flock(s.f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError: s.f.close(); raise Halt('"run" is already active in another window')
        return s
    def __exit__(s, *a): s.f.close()
def busy():
    """Whether some other window is running a command that moves something."""
    try:
        with Lock(): return False
    except Halt: return True
class Log:
    """Writes messages from a thread of its own. A window in which somebody has marked a word (on Windows one click is enough) holds up whoever
    writes into it, for as long as he likes: that must never be the queue itself, in the middle of a change."""
    def __init__(s): s.q = queue.SimpleQueue(); s.t = threading.Thread(target=s._write, daemon=True); s.t.start()
    def __call__(s, m): s.q.put(json.dumps(dict(log=m), ensure_ascii=False))
    def _write(s):
        for l in iter(s.q.get, None):
            try: print(l, flush=True)
            except (OSError, ValueError): pass                        # the window is gone. "status" still tells everything
    def close(s): s.q.put(None); s.t.join(5)
NOTHING = 'nothing is being asked at the moment. "no" ends "run", after the step that is going on'
NOTED = 'noted: nothing new begins. A step that is going on is finished by the printer; if it has to stand still now, pull the plugs'
def listen():
    """What is typed in this window: "ok NUMBER", "no", "rail N" or "blanks N". Anything else, also just Enter, brings the question once more, with a new number.
    A "no" is written down before anything else is looked at: it belongs to no question."""
    for l in sys.stdin:
        q = Store(HOME); w = l.lower().split(); t = NOTHING
        if w[:1] == ['no']: q.refuse(); print(json.dumps(dict(log=NOTED)), flush=True); continue
        a = q.d['ask']
        if w[:1] in (['rail'], ['blanks']) and len(w) == 2 and w[1].isdigit(): q.correct(**{w[0]: int(w[1])}); t = 'noted: %s %s' % tuple(w) + ('. ' + MARKS if w[0] == 'blanks' and int(w[1]) else '')
        if a: q.answer(a['id'], said(w, a['id']))
        elif w: print(json.dumps(dict(log=t)), flush=True)
MARKS = 'Is every blank between its own marks, and none further in? No switch feels one that lies under the bed.'
def said(words, n):
    """True, or None = a new number, please: a yes needs the number."""
    return words == ['ok', n] or None
FAILS = (Halt, OSError, IndexError, ValueError, KeyError, KeyboardInterrupt)
def failed(e):
    if isinstance(e, KeyboardInterrupt): return dict(stopped='by you. A running print goes on, "run" watches it again. In the middle of a plate change the ladder stops, the bed finishes its current step and stands still')
    return dict(error='missing in config.json: %s' % e if isinstance(e, KeyError) else str(e) or repr(e))
def ending(cmd, p, b, out):
    """The end of every command that may have spoken with the printer, however it ends, and still under the lock. First the last question to the printer. Then nobody listens any more, and only then
    is written down for good what was heard: an order of another program that came at the very last moment must not be followed by "ok" or AT REST, now or at the next start. Closing takes a second:
    a Ctrl+C is not listened to here, and what is known already is on the disk before anything else is done (somebody may close the window)."""
    def heard():
        try: p and Store(HOME).strange(p.foreign)
        except (OSError, ValueError): pass                            # it is said all the same
    old = signal.signal(signal.SIGINT, signal.SIG_IGN)
    try:
        heard()
        if p and cmd not in ('photo', 'ladder') and set(out) & {'error', 'stopped'} and out.get('stopped') != 'queue is empty':
            try: out['now'] = hands(p, *Store(HOME).ordered())
            except (OSError, ValueError) as e: out['now'] = 'HANDS OFF. What is still open cannot be read (%s). "python -m x1cqueue still" tells you' % e
    finally:
        for x in (p, b):
            try: x and x.close()
            except OSError: pass
        heard()
        if p and p.foreign:
            if 'ok' in out or out.get('stopped') == 'queue is empty': out = dict(error='another program has given the printer an order (%s)' % p.foreign)
            out['now'] = strangers(p.foreign)
        if 'now' in out:
            try: Store(HOME).set(note=out['now'])                     # so "status" says the same
            except (OSError, ValueError): pass
        signal.signal(signal.SIGINT, old)
    return out
def main(a):
    if not a or a[0] in ('-h', '--help', 'help'): print(__doc__); return 0
    if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8', errors='replace')      # into a file, Windows would write an old code page and stop at the first unusual character
    os.makedirs(HOME, exist_ok=True); cmd, rest = a[0], a[1:]; out = {}; p = b = None; hide = ''; log = Log()
    try:
        if cmd == 'check':
            lim = limits(config()) if os.path.exists(os.path.join(HOME, 'config.json')) else limits({})
            for f in rest:
                try: m, w = gcodefile.problems(gcodefile.read_plate(f)[1], lim, os.path.join(HOME, 'profiles')); out[f] = dict(ok=not w, problems=w, **m)
                except (ValueError, OSError, KeyError) as e: out[f] = dict(ok=False, problems=[str(e)])
        elif cmd == 'status':
            q = Store(HOME); out = dict(q.d, new=[os.path.basename(p) for p in q.new()], said=len(q._notes('count')))      # new, said: left for "run", not yet taken in
            try:
                with Lock(): b = Board(config()['board']); out['board'] = b.state(); b.close()      # not while something runs: whoever opens the port restarts the board
            except (Halt, OSError, KeyError) as e: out['board'] = dict(error=str(e))
        elif cmd in ('rail', 'blanks'):
            out = Store(HOME).correct(**{cmd: number(rest, '%s N: how many %s are on the track now, for example "%s 0"' % (cmd, dict(rail='finished plates', blanks='blanks')[cmd], cmd))})
            if out.get('blanks'): out['look'] = MARKS
            try:
                with Lock(): Store(HOME).notes()
            except Halt: pass                                         # "run" is going on and takes it in as soon as nothing moves
        elif cmd == 'no':
            q = Store(HOME); q.refuse()                               # first of all, before anything is looked at
            try:
                for _ in range(80):
                    if not q.refused(): out = dict(no='taken in: nothing new begins, "run" has ended'); break
                    if not busy(): q.calm(); raise Halt('nothing is going on that could be stopped')
                    time.sleep(.1)
                else: out = dict(no=NOTED)
            except OSError: out = dict(no=NOTED)                      # it is written down, but nobody can see whether it was taken in
        elif cmd == 'ok':
            q = Store(HOME); k = q.d['ask']
            if not k: raise Halt(NOTHING)
            q.answer(k['id'], said(a, k['id']))
            for _ in range(80):                                       # "run" looks every second
                time.sleep(.1); n = Store(HOME).d['ask']
                if not n or n['id'] != k['id']: break
            else: raise Halt('"run" does not take the answer in. Is it still going on?')
            out = dict(question=n['text'], next='not answered yet. Look at the machine now, then within a minute: ok %s' % n['id']) if n else dict(question=k['text'], answer=cmd)
        elif cmd == 'add':
            q = Store(HOME); lim = limits(config()); out = dict(added=[], refused={})
            for f in rest:
                try: out['added'].append(q.add(f, lim))
                except (ValueError, OSError, KeyError) as e: out['refused'][f] = str(e)
            try:
                with Lock(): Store(HOME).notes()
            except Halt: pass                                         # "run" is going on and takes them in within seconds
        elif cmd in ('remove', 'run', 'exchange', 'bed', 'ladder', 'switches', 'photo', 'trial', 'off', 'still', 'closed'):
          if cmd in ('run', 'exchange') and sys.stdin and sys.stdin.isatty(): threading.Thread(target=listen, daemon=True).start()
          while True:
            with Lock():
              try:
                p = b = None; q = Store(HOME); q.notes(); c = config() if cmd != 'remove' else {}; hide = str(c.get('code') or '')
                if cmd == 'remove':
                    n = number(rest, 'remove N: the number (id) of a job in "status"'); j = [x for x in q.d['jobs'] if x['id'] == n and x['status'] in ('waiting', 'printing')]
                    if not j: raise Halt('no such open job')
                    if j[0]['name'] == q.d['pending']: raise Halt(UNSEEN % j[0]['name'] + WATCH + OFF)
                    if j[0]['status'] == 'printing': q.set(j[0], job_status='failed', job_why='given up by a person')
                    else: q.d['jobs'].remove(j[0]); q.save()
                    out = dict(ok=True)
                else:
                    if cmd == 'run' and rest not in ([], ['--clean']) or cmd == 'exchange' and rest not in ([], ['--steps']): raise Halt('run knows only --clean, exchange only --steps')
                    if cmd == 'photo' and rest and rest not in (['keep', 'bare'], ['keep', 'clean']) and (rest[0] != 'ask' or len(rest) > 2 or rest[1:] and not os.path.isfile(rest[1])): raise Halt('photo, photo ask, photo ask FILE (a picture that exists), photo keep bare, or photo keep clean')
                    if cmd == 'ladder' and (rest[-1:] != ['--alone'] or not rest[1:] or set(rest[:-1]) - {'in', 'out', 'park', 'grip'} or 'grip' in rest[:-1] and 'grip out' not in ' '.join(rest)): raise Halt('only with the track on a table, away from the printer, for example: ladder in grip out in park --alone. At the printer: "exchange --steps", or push the ladder by hand')
                    if cmd == 'trial' and (len(rest) != 1 or c.get('board')): raise Halt('trial FILE, and only as long as no "board" is set in config.json: with the changer mounted, use "add" and "run"')
                    if cmd in ('run', 'exchange') and not c.get('heights'): raise Halt('"heights" are missing in config.json: they have to be measured on this very printer')
                    if cmd in ('run', 'exchange') and not c.get('reach'): raise Halt('"reach" is missing in config.json: the way from "park" to "in", docs/TEST_PLAN.md step 2')
                    if cmd == 'off' and rest not in ([], ['--sure']): raise Halt('off knows only --sure')
                    if cmd not in ('run', 'photo', 'switches', 'off', 'still', 'closed') and q.active() and q.d['pending']: raise Halt(UNSEEN % q.d['pending'] + WATCH + OFF)
                    if cmd not in ('run', 'photo', 'switches', 'off', 'still', 'closed') and q.active() and not q.d['pending']: raise Halt('job %s is still marked as printing: when the printer\'s screen says that it is over, plain "run" finds out what became of it, or "remove %d" gives it up' % (q.active()['name'], q.active()['id']))
                    h = heights(c.get('heights', Z)); b = Board(c['board'] if cmd in ('run', 'exchange', 'ladder', 'switches') else c.get('board'))
                    if cmd != 'switches' and rest[-1:] != ['--alone']:
                        hide = os.environ.get('BAMBU_ACCESS_CODE') or c['code']; p = Printer(c['printer'], c['serial'], hide, c.get('ams', False), c.get('slots', [0]), c.get('folder', 'cache'), c.get('ffmpeg', 'ffmpeg'))
                    r = Runner(q, p, b, int(c.get('places', 3)), limits(c), eyes('astra' if cmd == 'photo' and rest else c.get('eyes'), c.get('astra'), HOME), h, log=log, reach=float(c.get('reach', REACH)))
                    if cmd in ('exchange', 'bed', 'trial', 'ladder'):            # "run" does it itself
                        if (q.d['pending'] or q.d['move'] or q.d['other']) and rest[-1:] == ['--alone']: raise Halt((OTHER % q.d['other'] if q.d['other'] else UNSEEN % q.d['pending'] if q.d['pending'] else UNENDED) + OFF)
                        if q.d['pending'] or q.d['move'] or q.d['other']: p.connect(); settled(q, p, r.sleep, r.clock, log)
                    if cmd == 'switches':
                        T = number(rest, 'switches, or switches N: watch them for N seconds') if rest else 0; end = r.clock() + T; a = look(b, r.sleep, r.clock, 5.)
                        while r.clock() < end:
                            r.sleep(.1); n = look(b, r.sleep, r.clock, 5.)
                            for k in NAMES:
                                if n[k]['n'] != a[k]['n'] or n[k]['on'] != a[k]['on']: log('%s %s' % (k, 'pressed' if n[k]['on'] else 'open'))
                            a = n
                        out = a
                    elif cmd == 'photo':
                        keep = rest[:1] == ['keep']; f = not keep and rest[1:]
                        if not f: p.connect()                  # as in "run": the camera has to answer while the printer's status line is open
                        k = f[0] if f else r._picture(); came = time.time(); w = [time.strftime('%H:%M:%S', time.localtime(x)) for x in (came - r.clock() + r.shot, came)]
                        if not k: raise Halt('the camera gave no picture')
                        if rest == ['ask']: d = os.path.join(HOME, 'photos'); os.makedirs(d, exist_ok=True); k = shutil.copyfile(k, os.path.join(d, time.strftime('%Y%m%d_%H%M%S.jpg')))
                        if keep: k = shutil.copyfile(k, os.path.join(HOME, KEPT % rest[1]))
                        out = dict(picture=k, **(dict(look='Open the picture. Astra will be told that for it the answer to this question was yes, and that you have checked it: "%s" If that is not so, take another one' % ASK[rest[1]]) if keep else {}), **({} if f else dict(asked=w[0], came=w[1])), **{n: dict(zip(('yes', 'why'), r.eyes(n, k))) for n in ASK if rest and not keep})
                    elif cmd == 'bed':
                        empty = rest[-1:] == ['--empty']; rest = rest[:-1] if empty else rest
                        try: z, T = map(float, (rest + ['0'])[:2] if len(rest) < 3 else rest)
                        except ValueError: raise Halt('bed Z, for example "bed 100"')
                        p.connect(); v = bed(q, p, z, h, b if c.get('board') else None, rest=T if 0 <= T < 1e5 else 0, empty=empty); out = dict(ok=True, bed=z, door=door(v))
                    elif cmd == 'ladder':
                        out = dict(ok=True, **ladder(q, b, rest[:-1]))
                    elif cmd == 'off': p.connect(); off(q, p, bool(rest)); out = dict(ok=True, next='if the printer was off, the bed\'s height is unknown now: docs/OPERATION.md, "When it stops", the row "Z is not homed"')
                    elif cmd == 'still': p.connect(); q.active() or q.d['other'] or settled(q, p, r.sleep, r.clock, log); lowered(q, p, r.sleep, r.clock, log); out = dict(now=hands(p, *q.ordered()))
                    elif cmd == 'closed': p.connect(); closed(q, p); out = dict(ok=True, next='"python -m x1cqueue still" says whether the printer is at rest')
                    elif cmd == 'trial': p.connect(); out = dict(ok=True, printed=r.trial(rest[0]))
                    else:
                        p.connect(); log('the printer says that its door is %s' % door(p.fresh()))
                        if cmd == 'exchange': r.test(bool(rest)); out = dict(ok=True, rail=q.d['rail'], blanks=q.d['blanks'])
                        else: out = dict(stopped=r.run(rest == ['--clean']))
                    # It is over: a "no" that came at the very end must not stop something else later. But a job that was added just then does not begin either.
                    if q.calm() and out.get('stopped') == 'queue is empty': out = dict(stopped=NO)
              except FAILS as e: out = failed(e)
              finally: out = ending(cmd, p, b, out)
            if cmd != 'run' or out.get('stopped') != 'queue is empty' or not Store(HOME).new(): break      # something was added at the very last moment: once more
            rest = []
        else: raise Halt('unknown command ' + cmd)
    except FAILS as e: out = failed(e)                               # nothing had begun: no other command is let in while one works
    out = json.dumps(out, indent=1, ensure_ascii=False); log.close(); print(out.replace(hide, '***') if len(hide) > 3 else out); return 1 if out.startswith('{\n "error"') else 0
if __name__ == '__main__': sys.exit(main(sys.argv[1:]))

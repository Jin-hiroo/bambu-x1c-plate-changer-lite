"""One plate change (docs/DESIGN.md, "One plate change"). The bed gets its moves over the network (gcode/change.gcode), the ladder over USB, never both at
once, and each step only after the one before has been proven. Whatever fails, the machine has at most the current step left to do and then stands still.

What each step has to prove, and with what:
  rest    the ladder is out of the bed's way, nothing in front     "park" pressed; in, out, left, right, full open; Z homed, bed at most 45 C, blanks left
  clear   the strip on the bed is above the ladder's teeth         the printer reports the end of the move; no switch has moved
  hook    the ladder is inside, behind the strip                   "in" pressed, "park" open; left and right open; about 56 mm of way, and between "park" letting go and "in"
                                                                   clicking as much as was measured (config.json, "reach"): the next step brings the strip down beside its teeth
  hang    the strip lies on the pawls, the rest still on the bed   left, right open, "in" pressed
  grip    the ladder's teeth press on the rib of the strip         in, left, right, park, out open. Without this a plate jumps off the pawls when the magnets let go
  peel    the pawls hold the finished plate                        left and right still open: a plate that came down would press them. The motor holds the ladder here:
                                                                   the grip must be younger than HOLD when the bed is sent down
  out     it is outside                                            "out" pressed; "exit" pressed anew and still; left, right open; about 317 mm of way
  show    the bed is bare                                          left, right open; a second witness, a person or the camera, says so (eyes.py).
                                                                   Switches cannot see a loose part, or a plate that hangs where no switch is
  low     the bed is under the blanks' way                         left, right open, "out" pressed all the time
  feed    a blank has come, and straight                           "in" pressed; left AND right pressed anew, just before it
  lay     it lies still                                            left, right, in pressed without a break
  park    the ladder is out of the bed's way                       "park" pressed, "in" open, left and right still pressed; about 56 mm of way
  up      the blank went up with the bed                           left and right have BOTH opened, once
  look    it is clean, straight, flat, and the only one            the second witness says so; no switch has moved since "up"
Directly before every step the printer is asked whether it still rests where our last step has left it, then the board whether anything has moved since the
last look. So "ladder in", the one dangerous order, goes out only while the marker of "low" still stands in the printer's status; and while the ladder goes, the status is
looked at five times a second, so that it stops as soon as somebody else gives the printer an order. A step that
follows an answer ("the bed is bare", "every hand is out") is also not sent once that answer is older than SOON: then it is asked again."""
import os, re
from . import Away, Halt
from .board import NAMES
PATH = os.path.join(os.path.dirname(__file__), '..', '..', 'gcode', 'change.gcode')
Z = dict(hold=100., clear=175., file=173., hang=200., lay=216., low=245.)      # heights of the bed as in docs/DESIGN.md, from cad/params.py (tests/test_numbers.py); the measured ones stand in config.json
FRONT = ('left', 'right')
COLD = 45.          # C: a warmer bed lets the plate bend and the print come off
SLOW = 2.           # s: an answer of the board that took longer says nothing about now
DRIFT = .01         # so much the clock of the UNO may run fast or slow: it has no quartz but a resonator (0.5 %, a little more when warm). Somebody may take an hour for an answer
STALE = 300         # ms: the board has to have looked at its switches this recently
SOON = 90.          # s: for so long an answer is about "now": from the moment on in which the picture was asked for, or in which the person was shown the number of the question
FAR = dict(near=56., far=324., grip=8., out=317.)      # mm between in and park, between in and out; from in until the teeth press; and from there to out
REACH = 50.         # mm from where "park" lets go to where "in" clicks, by the drawing (cad/check.py, "click"). config.json has the measured one
NEAR = 1.0          # mm by which it may differ (cad/params.py). More: the ladder does not stand where the strip can come down beside its teeth
HOLD = 30.          # s: so old the grip may be when the bed is sent down to peel. The board's motor holds the ladder for 60 s (HOLDS in firmware/changer/logic.h): the rest is for the way of the order to the printer and for the 9 s of the bed
ABOUT = 15.         # mm by which the counted way may differ. More: a switch clicked where the ladder cannot have been, or the motor has lost steps
def heights(c):
    """Heights from config.json, checked for their order."""
    h = {k: float(c[k]) for k in Z}; v = [20, h['hold'], min(h['clear'], h['file']), max(h['clear'], h['file']), h['hang'], h['lay'], h['low'], 250]
    if v != sorted(v) or min(v[2] - v[1], v[4] - v[3], v[5] - v[4], v[6] - v[5]) < 5: raise Halt('"heights" in config.json: hold, then clear and file, then hang, then lay, then low, each at least 5 mm lower than the one before, for example %s' % ', '.join('%s %g' % x for x in Z.items()))
    return h
def steps(h, path=PATH):
    """{step: its lines without comments}"""
    o = {}; n = None
    with open(path, encoding='utf8') as f:
        for l in f:
            m = re.match(r';== (\w+):', l); n = m[1] if m else n; l = l.split(';')[0].strip()
            if l: o.setdefault(n, []).append(re.sub(r'\bZ(HOLD|CLEAR|HANG|LAY|LOW)\b', lambda m: 'Z%.1f' % h[m[1].lower()], l))
    if list(o) != ['clear', 'hang', 'peel', 'show', 'low', 'lay', 'up']: raise Halt('gcode/change.gcode is damaged: %s' % list(o))
    return {k: '\n'.join(v) for k, v in o.items()}
def look(board, sleep, clock, patience=60.):
    """State of the board, and when it was asked ("at"). Asks again while the cable is out, the answer is late, or the board no longer
    looks at its switches."""
    end = clock() + patience
    while True:
        t = clock(); why = 'it answers too slowly'
        try:
            d = board.state()
            if clock() - t <= SLOW:
                if d['age_ms'] <= STALE: return dict(d, at=t)
                why = 'it no longer looks at its switches'
        except OSError as e: why = e
        if clock() > end: raise Away('the board does not answer: %s' % why)
        sleep(1)
def unchanged(a, b, names=NAMES):
    """True if the board ran on without a break since the look a, and none of these switches moved in between. Its clock must have gone on as
    fast as ours: an old answer that comes back a second time proves nothing."""
    ran = (b['uptime_ms'] - a['uptime_ms']) / 1000; real = b['at'] - a['at']
    return (a['boot'] == b['boot'] and a['gaps'] == b['gaps'] and abs(ran - real) <= SLOW + DRIFT * real and (ran > 0 or real < .05)
            and all(a[n]['n'] == b[n]['n'] and a[n]['on'] == b[n]['on'] and b[n]['ms'] >= b['uptime_ms'] - a['uptime_ms'] for n in names))
def travel(board, to, see, heed, sleep, clock):
    """Orders the ladder to "in", "out", "park" or "grip" and waits until it stands there. Returns how many mm it went. see(patience): a look at the board. heed(): raises Halt if
    somebody says "no"; then the ladder stops at once. An order without an answer is not given again, unless the board has answered a later line and says that it never got it."""
    heed()
    try:                                                              # from the order on: it may be on its way before the first answer is here
        for again in (False, True):
            if again: heed()
            try: b = board.go(to)
            except OSError as e:
                b = dict(see(5.), error='')
                if b['job'] != board.sent:
                    if again: raise Halt('the board did not get the order for the ladder, twice: %s' % e)
                    continue
            break
        if b['error']: raise Halt('the board refuses to move the ladder: %s' % b['error'])
        end = clock() + 60
        while b['moving']:
            if clock() > end: raise Halt('the ladder does not come to an end')
            sleep(.2); heed(); b = see(2.)
    except BaseException:
        try: board.go('stop')
        except OSError: pass                                          # then it stops by itself: after 3 s without a word from here
        raise
    if b['job'] != board.sent or b['end'] != ('grips' if to == 'grip' else 'done'): raise Halt('the ladder did not reach "%s": %s' % (to, b['end'] or 'the board knows nothing of the order'))
    return b['mm']
STOOD = 'this program stood still for %d s in the middle of the change. Nobody knows who is at the machine now'
class Late(Halt):
    """The last answer is too old for the step that was to follow. Nothing was sent."""
class Change:
    HOLD = HOLD
    GAP = 150.      # s that a step may take, and s from its end, or from an answer, to the next step. Waiting for printer and board ends after a good minute; more means that this program itself has stood still (computer asleep). Before "clear" nothing has moved yet: there it is Late
    def __init__(s, printer, board, mark, sleep, clock, who, state, see, h, yes=None, heed=lambda: None, reach=REACH):
        """who, state: last job and state of the printer; both must stay as they are. see(kind, look): asks the second witness, returns a new look at the board and the
        moment for which the answer holds, or raises Halt. h: heights. yes: such a moment, if a person has just been asked. heed(): raises Halt if somebody has said
        "no"; asked last of all before anything moves. reach: as measured, see REACH."""
        s.p = printer; s.b = board; s.mark = mark; s.sleep = sleep; s.clock = clock; s.who = who; s.state = state; s.see = see; s.h = h; s.steps = steps(h); s.last = None; s.yes = yes; s.heed = heed; s.reach = reach; s.done = 0.      # done: when the last step was over
        printer.forget()                                              # the first look of a change asks for no marker of ours
    def _look(s, patience=60.):
        b = look(s.b, s.sleep, s.clock, patience); a = s.last
        if a and b['boot'] != a['boot']: raise Halt('the board restarted during the change')
        if a and b['gaps'] != a['gaps']: raise Halt('the board was too busy to watch its switches')
        s.last = b; return b
    def _guard(s, name):
        """Directly before something moves: nothing has changed since the last look a, and the last answer is not too old."""
        a = s.last
        def guard():
            b = s._look(5.)
            if b['moving']: raise Halt('the ladder is moving, and nobody has ordered it')
            if not unchanged(a, b): raise Halt('something moved at the switches just before the step "%s"' % name)
            s.heed()                                                  # reads the disk, which may take long: before the last look at the clock
            gap = s.clock() - max(s.done, s.yes or 0)
            if name != 'clear' and s.done and gap > s.GAP: raise Halt(STOOD % gap)
            if s.yes is not None and s.clock() - s.yes > SOON: s.yes = None; raise Late('too long since the last answer (step "%s")' % name)
            if name == 'peel' and (not b['motor'] or s.clock() - s.done > s.HOLD): raise Halt('the motor no longer holds the ladder, or not for long enough: %.0f s have passed since it took hold of the plate. The plate could jump off when the last magnets let go' % (s.clock() - s.done))
            s.sent = s.clock()
        return guard
    def _over(s):
        """The step is over. A look after everything has come to rest."""
        s.yes = None; s.done = s.clock()
        if s.done - s.sent > s.GAP: raise Halt(STOOD % (s.done - s.sent))
        s.sleep(.6); return s._look()
    def _bed(s, name, still=NAMES):
        """One step of the bed. still: switches that must not have moved after it. Returns the looks before and after."""
        s.mark(name); a = s.last; s.low = name; s.p.moves(s.steps[name], s.who, s.state, s.sleep, s.clock, guard=s._guard(name)); b = s._over()
        if not unchanged(a, b, still): raise Halt('something moved at the switches during the step "%s": %s' % (name, ', '.join(n for n in still if not unchanged(a, b, (n,))) or 'the board was interrupted'))
        return a, b
    def _ladder(s, name, to, way, still):
        """One step of the ladder, only while the printer's status still shows that the bed stands where our last step has left it. Returns the looks before and after."""
        s.mark(name); a = s.last; s.p.quiet(s.who, s.state, s.sleep, s.clock, s._guard(name))
        def heed():
            s.heed(); v = s.p.report()
            if v is not None: s.p.still(v, s.who, s.state)            # the bed must not come up while the ladder is on its way
        mm = travel(s.b, to, s._look, heed, s.sleep, s.clock); b = s._over()
        if to == 'grip':
            if b['park']['on'] or b['out']['on']: raise Halt('the ladder should stand just outside of "in", but "park" or "out" is pressed')
            if b['in']['on']: raise Halt('the switch "in" has not let go although the ladder went out by %.0f mm: it is stuck, or the ladder has not moved' % mm)
        elif not b[to]['on'] or b[to]['n'] != a[to]['n'] + 1 or sum(b[n]['on'] for n in ('in', 'park', 'out')) != 1: raise Halt('the ladder is not felt at "%s" alone, or that switch is loose' % to)
        if abs(mm - FAR[way]) > ABOUT: raise Halt('the switch "%s" clicked after %.0f mm instead of %.0f: it is loose, or the ladder has slipped' % (to, mm, FAR[way]))
        if to == 'in' and abs(b['reach'] - s.reach) > NEAR: raise Halt('the switch "in" clicked %.1f mm after "park" had let go, measured was %.1f ("reach"): one of the two sticks or is loose, or something is in the way. The teeth do not stand where they should' % (b['reach'], s.reach))
        if not unchanged(a, b, still): raise Halt('something moved at the switches during the step "%s": %s' % (name, ', '.join(n for n in still if not unchanged(a, b, (n,))) or 'the board was interrupted'))
        return a, b
    def again(s):
        """Sends the bed once more to where the last step has left it."""
        s.p.moves(s.steps[s.low], s.who, s.state, s.sleep, s.clock, guard=s._guard('again')); s.last = s._over()
    def rest(s):
        """The look that shows the ladder parked and no plate in front of the printer."""
        b = s._look()
        if b['moving'] or not b['park']['on'] or b['in']['on'] or b['out']['on']: raise Halt('the ladder is not parked. Push it by hand until only the switch "park" is pressed (its motor has no current)')
        for n in FRONT:
            if b[n]['on']: raise Halt('the switch "%s" is pressed: a plate lies on the lower ledges in front of the bed. Take it away' % n)
        return b
    def first(s):
        """A person has put a clean plate on the bed. Brings it to where every print begins."""
        s.rest(); s.proof = s._bed('up')[1]
    def confirm(s):
        """The second witness says that the plate on the bed is clean and straight. Returns a look at the board: nothing has moved since the bed took the plate up. Good
        for one start, directly after."""
        s.mark('look'); s.last, s.yes = s.see('clean', s.proof); s.done = s.last['at']; return s.last
    def run(s, gone, took, free, blanks, z=None):
        """Changes the plate; "confirm" has to follow. z: where the last print has left the bed. gone() is called when the finished plate stands outside, took() before a blank
        is fetched. free: places left for finished plates, blanks: how many are left."""
        b = s.rest()
        if b['full']['on'] or free < 1: raise Halt('the track is full')
        if blanks < 1: raise Halt('no blanks left')
        t = s.p.fresh().get('bed_temper')
        if not isinstance(t, (int, float)) or t > COLD: raise Halt('the bed is too warm for a change: %s C, at most %g' % (t, COLD))
        s.steps['clear'] = steps(dict(s.h, clear=min(s.h['clear'], z or s.h['clear'])))['clear']; s._bed('clear')      # a bed that stands higher already stays there
        s._ladder('hook', 'in', 'near', FRONT + ('out', 'exit', 'full'))
        s._bed('hang'); s._ladder('grip', 'grip', 'grip', FRONT + ('park', 'out', 'exit', 'full'))
        a, b = s._bed('peel', ('park', 'out'))
        if not b['motor']: raise Halt('the motor had already let go of the ladder when the bed was down: the order came late to the printer. The plate may have jumped off the teeth: look')
        if not unchanged(a, b, FRONT): raise Halt('the pawls did not hold: the finished plate has come down with the bed')
        a, b = s._ladder('out', 'out', 'out', FRONT)
        if not b['exit']['on'] or b['exit']['n'] == a['exit']['n']: raise Halt('the finished plate did not arrive outside: the switch "exit" %s' % ('was not pressed anew' if b['exit']['on'] else 'is open'))
        gone()
        for again in (1, 1, 0):
            s._bed('show'); s.mark('look'); s.last, s.yes = s.see('bare', s.last); s.done = s.last['at']
            try: s._bed('low'); break
            except Late:
                if not again: raise
        took(); a, b = s._ladder('feed', 'in', 'far', ('exit', 'full')); off = [n for n in FRONT if not b[n]['on']]
        if len(off) == 2: raise Halt('no new plate arrived: no blank left, or the ladder has missed it')
        if off: raise Halt('the new plate is crooked: the switch "%s" is open' % off[0])
        if any(b[n]['n'] != a[n]['n'] + 1 or b[n]['ms'] - b['in']['ms'] > 2000 for n in FRONT): raise Halt('"left" and "right" were not pressed by a plate that came in: each has to be pressed once, just before the ladder is inside')
        s._bed('lay'); s._ladder('park', 'park', 'near', FRONT + ('out', 'exit', 'full'))
        a, b = s._bed('up', ('in', 'park', 'out', 'exit', 'full'))
        for n in FRONT:
            if b[n]['on'] or b[n]['n'] != a[n]['n']: raise Halt('the new plate did not go up with the bed: the switch "%s" %s' % (n, 'is still pressed' if b[n]['on'] else 'was pressed once more'))
        s.proof = b

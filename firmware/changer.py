"""The board's logic: seven switches it reads, one motor it moves. The same as changer/logic.h, line for line: the tests and the simulation use this one,
and control/tests/test_uno.py proves that both do the same. No hardware in here. True = pressed. Time in milliseconds, always growing.

The board decides nothing about plates. It remembers for every switch how often it was pressed and since when it has not changed, so that the queue can
ask for proof and cannot miss anything between two questions. Without an order the ladder stands still."""
BOUNCE = 15         # ms a new level must last before it counts
GAP = 100           # ms without a look at the switches: nothing is certain any more, all times start again
SILENT = 3000       # ms without a word from the computer after which a move ends
REST = 1000         # ms after a move at which the motor is switched off
HOLDS = 60000       # the same after "grip": the teeth keep hold of the plate while the bed goes down, or it can jump off them when the last magnets let go (sim/jolt.py)
def steps(mm): return mm * 11318 // 100      # 113.18 steps for one mm: 200 x 8 / (12 teeth x pi x module 1.5) x 4
LONG, SHORT = steps(324), steps(56)         # the two ways: in <-> out, in <-> park (STROKE and PARK in cad/params.py)
LONG_MAX, SHORT_MAX = steps(340), steps(66)
GRIP_WAY = steps(8)         # from "in" outward: 7 mm until the teeth press on the rib of the plate, and a little more (HOOK in cad/params.py). There the motor slips
PAST = steps(3)             # so far the ladder goes on after its switch has clicked: the bump then stands in the middle of the lever, the blank against its stop, the feet behind the next blanks
FAST, SLOW = steps(25), steps(8)            # steps per second
RAMP = 11           # steps per second that the speed may change in one ms (97 mm/s2)
BRAKE = steps(13)   # before the end of the way the motor slows down: the last 10 mm are slow
IN, PARK, OUT, LEFT, RIGHT, EXIT, FULL, GRIP = range(8)      # GRIP is no switch, only a goal: this way ends when it is used up
NAMES = ('in', 'park', 'out', 'left', 'right', 'exit', 'full')
ERRORS = ('', 'not ready', 'the ladder is moving', 'the ladder is not where this order begins', 'a plate presses "left" or "right"')
ENDS = ('', 'done', 'blocked', 'stopped', 'nothing heard from the computer', 'a plate pressed "left" or "right" on the way out', 'grips')

class Input:
    def __init__(s, t, level): s.v = s.raw = level; s.t = s.since = t; s.n = s.last = 0
    def feed(s, t, level, gap):
        if level != s.raw or gap: s.raw = level; s.t = t
        if level != s.v and t - s.t >= BOUNCE:
            if level: s.n += 1
            else: s.last = t - s.since
            s.v = level; s.since = t
        elif gap: s.since = t

class Changer:
    def __init__(s): s.inp = None; s.t = s.gaps = s.heard = s.job = s.end = s.went = s.start = s.limit = s.way = s.rate = s.since = s.reach = 0; s.past = s.edge = -1; s.goal = None      # goal: the switch at which the move ends, None: it stands. past: way at which that switch has clicked, edge: at which "park" has let go on the way in, -1: not yet; reach: from edge to past. It does not depend on where the ladder stood at first
    def step(s, t, count, levels):
        """Every millisecond, with the pulses given to the motor since start and the seven levels. Returns the speed in steps per second."""
        first = s.inp is None; dt = t - s.t; gap = not first and dt > GAP; was = not first and s.inp[PARK].v; s.t = t; s.count = count; s.gaps += gap
        if first: s.inp = [Input(t, bool(l)) for l in levels]
        else:
            for i, l in zip(s.inp, levels): i.feed(t, bool(l), gap)
        if s.goal is not None:
            s.went = count - s.start
            if s.goal == IN and was and not s.inp[PARK].v: s.edge = s.went
            if s.goal != GRIP and s.past < 0 and s.inp[s.goal].v:
                s.past = s.went
                if s.edge >= 0: s.reach = s.past - s.edge
            if s.past >= 0 and s.went - s.past >= PAST: s.stop(1)
            elif s.goal == GRIP and s.went >= s.limit: s.stop(6)
            elif s.goal in (OUT, GRIP) and (s.inp[LEFT].v or s.inp[RIGHT].v): s.stop(5)
            elif s.went >= s.limit: s.stop(2)
            elif t - s.heard > SILENT: s.stop(4)
            else:
                want = FAST if s.past < 0 and s.went + BRAKE < s.way else SLOW; d = RAMP * min(dt, 50)
                s.rate = min(want, s.rate + d) if s.rate < want else max(want, s.rate - d)
        return s.rate
    def stop(s, why): s.goal = None; s.end = why; s.rate = 0; s.since = s.t
    def motor(s):
        """Whether the motor has current."""
        return s.goal is not None or s.job != 0 and s.t - s.since < (HOLDS if s.end == 6 else REST)
    def order(s, what, n):
        """what: ? look, I go in, O go out, P park, H grip the finished plate, X stop. n: number of the line. Returns the number of an error, 0: none. The same line twice is one order."""
        s.heard = s.t
        if what == '?' or n == s.job: return 0
        if what == 'X':
            if s.goal is not None: s.stop(3)
            return 0
        if s.inp is None: return 1
        if s.goal is not None: return 2
        i, p, o, l, r = (x.v for x in s.inp[:5])
        if what == 'I':
            if i or p == o: return 3
            s.go(IN, n, LONG if o else SHORT, LONG_MAX if o else SHORT_MAX)
        else:
            grips = s.end == 6
            if p or o or not i and not (grips and what == 'O'): return 3
            if what != 'P' and (l or r): return 4
            if what == 'O': s.go(OUT, n, LONG - GRIP_WAY if grips else LONG, LONG_MAX)
            elif what == 'H': s.go(GRIP, n, 0, GRIP_WAY)
            else: s.go(PARK, n, SHORT, SHORT_MAX)
        return 0
    def go(s, goal, n, way, limit): s.goal = goal; s.job = n; s.end = s.went = s.reach = 0; s.past = s.edge = -1; s.start = s.count; s.since = s.t; s.way = way; s.limit = limit; s.rate = SLOW

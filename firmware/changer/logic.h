// The board's logic: seven switches it reads, one motor it moves. The same as ../changer.py, line for line; the tests and the simulation use that one, and
// control/tests/test_uno.py proves that both do the same. No hardware in here. Time in milliseconds, always growing (a run may last 49 days).
//
// The board decides nothing about plates. It remembers for every switch how often it was pressed and since when it has not changed, so that the queue can
// ask for proof and cannot miss anything between two questions. Without an order the ladder stands still.
#pragma once
#include <stdint.h>
const uint32_t BOUNCE = 15;         // ms a new level must last before it counts
const uint32_t GAP = 100;           // ms without a look at the switches: nothing is certain any more, all times start again
const uint32_t SILENT = 3000;       // ms without a word from the computer after which a move ends
const uint32_t REST = 1000;         // ms after a move at which the motor is switched off
const uint32_t HOLDS = 60000;       // the same after "grip": the teeth keep hold of the plate while the bed goes down, or it can jump off them when the last magnets let go (sim/jolt.py)
constexpr uint32_t steps(uint32_t mm) { return mm * 11318 / 100; }      // 113.18 steps for one mm: 200 x 8 / (12 teeth x pi x module 1.5) x 4
const uint32_t LONG = steps(324), SHORT = steps(56);                  // the two ways: in <-> out, in <-> park (STROKE and PARK in cad/params.py)
const uint32_t LONG_MAX_STEPS = steps(340), SHORT_MAX_STEPS = steps(66);
const uint32_t GRIP_WAY = steps(8);   // from "in" outward: 7 mm until the teeth press on the rib of the plate, and a little more (HOOK in cad/params.py). There the motor slips
const int32_t PAST = steps(3);        // so far the ladder goes on after its switch has clicked: the bump then stands in the middle of the lever, the blank against its stop, the feet behind the next blanks
const uint16_t FAST = steps(25), SLOW = steps(8);                     // steps per second
const uint16_t RAMP = 11;           // steps per second that the speed may change in one ms (97 mm/s2)
const uint32_t BRAKE = steps(13);   // before the end of the way the motor slows down: the last 10 mm are slow
enum { S_IN, S_PARK, S_OUT, S_LEFT, S_RIGHT, S_EXIT, S_FULL, N_IN, S_GRIP = N_IN };      // S_GRIP is no switch, only a goal: this way ends when it is used up
const uint8_t NOWHERE = 255;        // no goal: the ladder stands
// the words for errors and ends are in ../changer.py and in control/x1cqueue/board.py

struct Input {
  bool v, raw; uint32_t t, since, n, last;      // counts now; seen last; seen since; unchanged since; presses; length of the last one
  void begin(uint32_t now, bool level) { v = raw = level; t = since = now; n = last = 0; }
  void feed(uint32_t now, bool level, bool gap) {
    if (level != raw || gap) { raw = level; t = now; }
    if (level != v && now - t >= BOUNCE) { if (level) n++; else last = now - since; v = level; since = now; }
    else if (gap) since = now;
  }
};

struct Changer {
  Input in[N_IN]; bool ready = false; uint8_t goal = NOWHERE, end = 0; uint16_t rate = 0;      // goal: the switch at which the move ends
  uint32_t t = 0, gaps = 0, heard = 0, job = 0, went = 0, start = 0, count = 0, limit = 0, way = 0, since = 0, reach = 0; int32_t past = -1, edge = -1;      // past: way at which the switch of the goal has clicked, edge: at which "park" has let go on the way in, -1: not yet; reach: from edge to past. It does not depend on where the ladder stood at first
  uint16_t step(uint32_t now, uint32_t pulses, const bool *level) {      // every millisecond, with the pulses given to the motor since start and the seven levels. Returns the speed in steps per second
    uint32_t dt = now - t; bool gap = ready && dt > GAP, was = in[S_PARK].v; t = now; count = pulses; gaps += gap;
    for (uint8_t i = 0; i < N_IN; i++) if (ready) in[i].feed(now, level[i], gap); else in[i].begin(now, level[i]);
    ready = true;
    if (goal != NOWHERE) {
      went = pulses - start;
      if (goal == S_IN && was && !in[S_PARK].v) edge = went;
      if (goal != S_GRIP && past < 0 && in[goal].v) { past = went; if (edge >= 0) reach = past - edge; }
      if (past >= 0 && int32_t(went) - past >= PAST) stop(1);
      else if (goal == S_GRIP && went >= limit) stop(6);
      else if ((goal == S_OUT || goal == S_GRIP) && (in[S_LEFT].v || in[S_RIGHT].v)) stop(5);
      else if (went >= limit) stop(2);
      else if (now - heard > SILENT) stop(4);
      else {
        uint16_t want = past < 0 && went + BRAKE < way ? FAST : SLOW, d = RAMP * (dt < 50 ? dt : 50);
        if (rate < want) rate = want - rate < d ? want : rate + d; else rate = rate - want < d ? want : rate - d;
      }
    }
    return rate;
  }
  void stop(uint8_t why) { goal = NOWHERE; end = why; rate = 0; since = t; }
  bool motor() { return goal != NOWHERE || (job != 0 && t - since < (end == 6 ? HOLDS : REST)); }      // whether the motor has current
  uint8_t order(char what, uint32_t n) {      // ? look, I go in, O go out, P park, H grip the finished plate, X stop. n: number of the line. Returns the number of an error, 0: none. The same line twice is one order
    heard = t;
    if (what == '?' || n == job) return 0;
    if (what == 'X') { if (goal != NOWHERE) stop(3); return 0; }
    if (!ready) return 1;
    if (goal != NOWHERE) return 2;
    bool i = in[S_IN].v, p = in[S_PARK].v, o = in[S_OUT].v;
    if (what == 'I') { if (i || p == o) return 3; go(S_IN, n, o ? LONG : SHORT, o ? LONG_MAX_STEPS : SHORT_MAX_STEPS); }
    else {
      bool grips = end == 6;
      if (p || o || (!i && !(grips && what == 'O'))) return 3;
      if (what != 'P' && (in[S_LEFT].v || in[S_RIGHT].v)) return 4;
      if (what == 'O') go(S_OUT, n, grips ? LONG - GRIP_WAY : LONG, LONG_MAX_STEPS);
      else if (what == 'H') go(S_GRIP, n, 0, GRIP_WAY);
      else go(S_PARK, n, SHORT, SHORT_MAX_STEPS);
    }
    return 0;
  }
  void go(uint8_t to, uint32_t n, uint32_t w, uint32_t most) { goal = to; job = n; end = 0; went = reach = 0; past = edge = -1; start = count; since = t; way = w; limit = most; rate = SLOW; }
};

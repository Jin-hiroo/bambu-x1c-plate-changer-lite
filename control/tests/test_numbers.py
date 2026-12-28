"""The numbers of the queue, of the board and of the example settings are those of the drawing (cad/params.py)."""
import json, re
from kit import *
import changer as B, params as C
from x1cqueue import board, change, gcodefile
def test_heights():
    e = json.load(open(H + '/../config_example.json')); h = change.heights(e['heights']); assert h == change.Z and e['places'] == C.SLOTS and 'grams' in gcodefile.LIMITS and gcodefile.LIMITS['file'] == h['file'] and gcodefile.LIMITS['hold'] == h['hold']
    for k, v, up in (('clear', C.Z_CLEAR, 1), ('file', C.Z_FILE, 1), ('hang', C.Z_HOOK, 1), ('lay', C.Z_LAY, .5), ('low', C.Z_LOW, 0)): assert v - up <= h[k] <= v + .5, (k, v)      # the whole mm above it, if at all
    assert C.Z_PAWL + 5 < h['hang'] < C.Z_LAY - 5 and re.findall(r'< (\d+)\}\n    G1 Z(\S+)(?: F600)?\n    G1 Z(\S+)', re.sub(r'\{max_layer_z ?\+ ?([\d.]+)\}', r'\1', open(gcodefile.OUR_END, encoding='utf8').read()))[-2:] == [('%g' % h['file'], '100.0', '98.0'), ('%g' % h['file'], '%g' % h['file'], '%g' % (h['file'] - 2))]
def test_ways():
    f = change.FAR; assert change.NEAR == C.NEAR and abs(change.REACH - C.PARK + 5.2) < 1 and f == dict(near=C.PARK, far=C.STROKE, grip=C.HOOK, out=C.STROKE - 7) and (B.LONG, B.SHORT, B.GRIP_WAY) == tuple(B.steps(int(x)) for x in (C.STROKE, C.PARK, C.HOOK)) and abs(board.STEPS * 100 - 11318) < .1
    m, pin, big = map(float, re.search(r'GEAR_M,PIN_N,BIG_N=([\d.]+),(\d+),(\d+)', open(H + '/../../cad/parts.py', encoding='utf8').read()).groups()); assert abs(200 * 8 * big / pin / (pin * m * 3.14159265) - board.STEPS) < .01 and board.STEPS * 100 == B.steps(100)      # the gears of the drawing
    assert C.STROKE + 8 < B.LONG_MAX / board.STEPS < C.STROKE + 20 and C.PARK + 5 < B.SHORT_MAX / board.STEPS < C.PARK + 15
def test_both_board_programs_have_the_same_numbers():
    t = open(H + '/../../firmware/changer/logic.h', encoding='utf8').read(); n = lambda k: [int(x) for x in re.findall(r'\b%s = steps\((\d+)\)' % k, t)]
    for k, v in dict(LONG=B.LONG, SHORT=B.SHORT, LONG_MAX_STEPS=B.LONG_MAX, SHORT_MAX_STEPS=B.SHORT_MAX, GRIP_WAY=B.GRIP_WAY, PAST=B.PAST, FAST=B.FAST, SLOW=B.SLOW, BRAKE=B.BRAKE).items(): assert [B.steps(x) for x in n(k)] == [v], k

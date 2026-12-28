"""An UNO for the tests, with the ladder and the switches that belong to it. Twin: firmware/changer.py behind the same lines as in changer.ino. Hex: the compiled
program itself, run by firmware/uno.mjs. Both are asked in the same way. Port makes a serial port out of one of them, for the real Board."""
import json, os, subprocess
from kit import H, P, S
from changer import IN, OUT, PARK, Changer
from x1cqueue.board import HELLO, check
class Body:
    """x: mm of the ladder from its inner end. jam: it stands still while the motor turns. force: {number of a switch: level}."""
    x = P; jam = False; plate = 0
    def __init__(s): s.force = {}
    def levels(s): L = [s.x <= 2.6, abs(s.x - P) <= 2.6, s.x >= S - 2.6, False, False, False, False]; [L.__setitem__(k, v) for k, v in s.force.items()]; return L
    def go(s, steps, out): s.x += 0 if s.jam else steps / 113.18 * (1 if out else -1)
class Twin(Body):
    def __init__(s): super().__init__(); s.t = 0; s.up(); s.starts = 0
    def up(s): s.c = Changer(); s.t0 = s.t; s.boot = 0; s.buf = ''; s.rest = s.n = 0.; s.said = '%s*%s\n' % (HELLO, check(HELLO)); s.on = False
    def run(s, ms, send=''):
        s.buf += send; o, s.said = s.said, ''
        for _ in range(ms):
            s.t += 1; t = s.t - s.t0; rate = s.c.step(t, int(s.n), s.levels()) if s.boot else 0
            if rate: d = rate / 1000; s.n += d; s.go(d, s.c.goal != IN)
            while '\n' in s.buf: l, s.buf = s.buf.split('\n', 1); o += s.answer(l, t)
        s.motor = s.c.motor(); return o
    def answer(s, l, t):
        c = s.c
        if len(l) != 15 or l[8] != ' ' or l[10] != '*' or l[9] not in '?IOPHX' or check(l[:10]) != l[11:]: return ''
        n = int(l[:8], 16)
        if not s.boot: s.boot = n; c.step(t, 0, s.levels())
        e = c.order(l[9], n); r = ' '.join(['%08x %08x' % (n, s.boot)] + [str(x) for x in (e, c.t, t - c.t, c.gaps, 255 if c.goal is None else c.goal)] + ['%08x' % c.job, str(c.end), str(int(c.went)), str(int(c.motor())), str(int(c.reach))] + ['%d %d %d %d' % (i.v, c.t - i.since, i.n, i.last) for i in c.inp])
        return '%s*%s\n' % (r, check(r))
class Hex(Body):
    def __init__(s, file, js): super().__init__(); s.p = subprocess.Popen(['node', os.path.join(H, '..', '..', 'firmware', 'uno.mjs'), file, js], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True); s.fast = 1e9; s.slow = 0.; s.got = ''; s.starts = 0
    def run(s, ms, send='', hang=False):
        o = ''
        while ms > 0:                                                 # in small pieces: the switches follow the ladder
            k = min(5, ms); ms -= k; s.p.stdin.write(json.dumps(dict(ms=k, press=[bool(x) for x in s.levels()], send=send, hang=hang)) + '\n'); s.p.stdin.flush(); send = ''; hang = False
            d = json.loads(s.p.stdout.readline()); s.go(d['steps'], d['out']); s.fast = min(s.fast, d['fast']); s.slow = max(s.slow, d['slow']); s.motor = d['motor']; s.starts = d['starts']; o += d['got']
        s.got += o; *L, s.got = s.got.split('\n'); return ''.join(l.lstrip('\0') + '\n' for l in L)
    def close(s): s.p.stdin.close(); s.p.wait(10)
class Port:
    """A serial port with an UNO at its other end. lose: so many of the next lines to it vanish; mute: so many of its answers. noise: damages the next answer; late: it comes only
    after the next one. Time is virtual: it goes on while somebody reads or sleeps."""
    def __init__(s, uno): s.u = uno; s.t = 100.; s.out = b''; s.lose = s.mute = s.noise = s.late = 0; s.held = b''; s.gone = False; s.twice = False; s.sent = []
    def monotonic(s): return s.t
    def sleep(s, d): s.t += d; s._take(s.u.run(round(d * 1000)))
    def _take(s, o):
        for l in o.splitlines(True):
            if s.mute and l[:4] != 'x1c ': s.mute -= 1; continue
            if s.noise: s.noise -= 1; l = l.replace(' ', '!', 1)
            if s.late: s.late -= 1; s.held += l.encode(); continue
            s.out += s.held + l.encode() * (1 + s.twice); s.held = b''
    @property
    def in_waiting(s):
        if s.gone: raise OSError('device is gone')
        return len(s.out)
    def read(s, n):
        if not s.out: s.sleep(.02)
        r, s.out = s.out[:n], s.out[n:]; return r
    def write(s, b):
        if s.gone: raise OSError('device is gone')
        s.sent.append(b)
        if s.lose: s.lose -= 1; return
        s._take(s.u.run(1, b.decode() * (1 + s.twice)))
    def close(s): pass

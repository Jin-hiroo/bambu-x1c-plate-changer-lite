"""Talks to the Arduino UNO (firmware/changer) over its USB cable. One line there, one line back, each with a check sum. Every line has a number of its own
that the answer repeats: an answer that comes late can never be taken for one to a later line. And lines stay in their order: once a later one has been
answered, an earlier one has either been carried out or is lost for good. Whoever opens the port restarts the board, and that stops the ladder."""
import binascii, secrets, time
NAMES = ('in', 'park', 'out', 'left', 'right', 'exit', 'full')
ORDERS = dict(look='?', stop='X', out='O', park='P', grip='H', **{'in': 'I'})
ERRORS = ('', 'not ready', 'the ladder is moving', 'the ladder is not where this order begins', 'a plate presses "left" or "right"')
ENDS = ('', 'done', 'blocked: the way was used up and the switch did not click', 'stopped', 'nothing heard from the computer', 'a plate pressed "left" or "right" on the way out', 'grips')      # grips: the ladder stands 8 mm out of "in", its teeth press on the rib of the finished plate
MAKERS = (0x2341, 0x2A03, 0x1A86)                      # USB numbers of Arduino (two) and of the CH340 chip on many copies of the UNO
HELLO = 'x1c changer 2'
STEPS = 113.18                                          # for one mm
def check(t): return '%04x' % binascii.crc_hqx(t.encode('ascii'), 0)
def find():
    """The one UNO that is plugged into this computer."""
    from serial.tools import list_ports
    P = list(list_ports.comports()); U = [p.device for p in P if p.vid in MAKERS]
    if len(U) == 1: return U[0]
    raise OSError('no UNO is plugged into this computer. Is its USB cable in, at both ends?%s' % (' Other ports: %s' % ', '.join(p.device for p in P) if P else '') if not U
                  else 'more than one UNO is plugged in (%s): write the right one as "board" into config.json' % ', '.join(U))
class Board:
    ANSWER = 1.       # s for one answer. It takes a tenth
    START = 5.        # s the board may take after its port was opened: first its loader waits for a new program
    def __init__(s, port):
        """port: name of the serial port (COM3, /dev/ttyACM0), or "usb": find it. sent: number of the last order that was to move the ladder."""
        s.port = port; s.f = None; s.n = secrets.randbelow(1 << 31) + 1; s.buf = b''; s.sent = 0
    def _serial(s, port):
        import serial
        return serial.Serial(port, 38400, timeout=.02, write_timeout=1, exclusive=True)
    def close(s):
        f, s.f, s.buf = s.f, None, b''
        try: f and f.close()
        except OSError: pass
    def _line(s, end):
        """The next undamaged line, or None when the time is over."""
        while True:
            while b'\n' in s.buf:
                l, s.buf = s.buf.split(b'\n', 1); t, _, c = l.decode('ascii', 'replace').rpartition('*')
                if t.isascii() and c == check(t): return t
            if time.monotonic() > end: return None
            s.buf = (s.buf + s.f.read(max(1, s.f.in_waiting)))[-2000:]
    def _open(s):
        try: port = find() if s.port == 'usb' else s.port; s.f = s._serial(port)
        except ImportError: raise OSError('the program "pyserial" is missing on this computer: python -m pip install pyserial')
        except OSError as e: raise OSError('the port of the board cannot be opened: its cable is out, or another program uses it (Arduino IDE?). %s' % e)
        end = time.monotonic() + s.START
        while (l := s._line(end)) is not None and l != HELLO: pass      # a board that did not restart says nothing here. It is asked all the same
    def go(s, order):
        """Answer of the board. order: look, in, out, park, stop. "error" in it: the board refuses. Raises OSError if it cannot be reached or does not answer:
        then the order may have been carried out."""
        try:
            if not s.f: s._open()
            s.n = s.n % 0xffffffff + 1; q = '%08x' % s.n; l = '%s %s' % (q, ORDERS[order])
            if order not in ('look', 'stop'): s.sent = s.n
            s.f.write(('%s*%s\n' % (l, check(l))).encode()); end = time.monotonic() + s.ANSWER
            while True:
                l = s._line(end)
                if l is None: raise TimeoutError('no answer over USB')
                if l.startswith(q + ' '): break
        except TimeoutError: raise                                    # the port stays open: opening it again would restart the board
        except (OSError, ValueError, TypeError, AttributeError) as e: s.close(); raise OSError('USB: %s' % e)      # cable out. What pyserial raises then differs from system to system
        v = l.split()
        if len(v) != 40: raise OSError('the board answers something else: is firmware/changer of this version on it?')
        x = [int(a) for a in v[2:7] + v[8:]]; d = dict(boot=v[1], error=ERRORS[x[0]], uptime_ms=x[1], age_ms=x[2], gaps=x[3], moving=(NAMES + ('grip',))[x[4]] if x[4] < 8 else '', job=int(v[7], 16), end=ENDS[x[5]], mm=round(x[6] / STEPS, 1), motor=bool(x[7]), reach=round(x[8] / STEPS, 1))
        for i, n in enumerate(NAMES): on, ms, k, last = x[9 + 4 * i:13 + 4 * i]; d[n] = dict(on=bool(on), ms=ms, n=k, last=last)
        return d
    def state(s): return s.go('look')

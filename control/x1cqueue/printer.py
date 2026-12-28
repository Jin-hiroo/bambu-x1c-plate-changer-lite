"""Bambu Lab X1 Carbon on the local network (LAN Only mode and Developer Mode on). After ../lite of the same owner; what differs on the X1C comes from the
OpenBambuAPI notes and is marked where nobody has tried it here. The access code appears in no message and no error (hide)."""
import ftplib, itertools, json, os, secrets, shutil, ssl, subprocess, threading, time, urllib.parse
from . import Away, Halt
class ImplicitFTPS(ftplib.FTP_TLS):
    """TLS from the first byte; the data channel reuses the control session, as the printer demands."""
    _sk = None
    @property
    def sock(s): return s._sk
    @sock.setter
    def sock(s, v): s._sk = s.context.wrap_socket(v) if v is not None and not isinstance(v, ssl.SSLSocket) else v
    def ntransfercmd(s, cmd, rest=None):
        c, n = ftplib.FTP.ntransfercmd(s, cmd, rest); return (s.context.wrap_socket(c, session=s.sock.session) if s._prot_p else c), n
def _ctx():
    c = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT); c.check_hostname = False; c.verify_mode = ssl.CERT_NONE; return c   # the printer signs its own certificate; local network only
def awake():
    """A clock that goes on while the computer sleeps. On Linux and macOS time.monotonic stands still then, and a print of last night looks fresh."""
    for n in ('CLOCK_BOOTTIME', 'CLOCK_MONOTONIC'):
        if hasattr(time, n): return time.clock_gettime(getattr(time, n))
    return time.monotonic()                                           # Windows: goes on by itself
class Printer:
    ASK = 4.; PORT = 990; MQTT = 8883; FTP = 30.; WRITES = 120.       # s for one answer or one piece of an upload; s in which the printer has to have written the file out
    HARMLESS = ('extrusion_cali_get', 'extrusion_cali_sel', 'extrusion_cali_set', 'ams_filament_setting', 'ams_user_setting', 'print_speed', 'get_version', 'pushall', 'push_status')      # answers to other programs that need not interest us. Every other name counts as an order that moves something
    STARTS = ('project_file', 'gcode_file', 'calibration')      # orders that may begin long after they were accepted
    foreign = ''      # an order that did not come from here. The printer sends its answer to everybody who listens, also to us. Nothing takes it back but a person (runner.closed, off)
    warn = staticmethod(lambda t: None)      # is told at once, by the thread that listens: whatever the queue is waiting for, a person may still be in time to pull the plug. Must not wait
    WHOLE = ('gcode_state', 'stg_cur', 'home_flag', 'print_error', 'subtask_name')      # what the queue reads. A report that has all of it is a complete one
    def __init__(s, host, serial, code, ams=False, slots=(0,), folder='cache', ffmpeg='ffmpeg'):
        s.folder = '/%s/' % folder.strip('/') if folder.strip('/') else '/'; s.ffmpeg = ffmpeg; s.host = host; s.serial = serial; s.code = code; s.ams = ams; s.slots = list(slots); s.v = {}; s.full = 0; s.at = s.at_full = s.said = 0.; s.acks = {}; s.own = {}; s.lock = threading.Condition(); s.seq = itertools.count(10 ** 9 + secrets.randbelow(10 ** 9)); s.c = None; s.mark = 0; s.clear = False
    def feed(s, raw):
        try: d = json.loads(raw)['print']
        except (ValueError, KeyError, TypeError): return
        if not isinstance(d, dict): return
        with s.lock:
            if 'result' in d:
                q = str(d.get('sequence_id'))                         # numbers begin anywhere, so that no two programs use the same ones. Only an answer to this number AND this command is ours:
                if d.get('command') and s.own.get(q) == d['command']: s.acks[q] = (str(d['result']), d.get('reason', ''))      # a late refusal of something else must not take an order back
                elif (q not in s.own or d.get('command')) and d.get('command') not in s.HARMLESS and s.foreign not in s.STARTS: s.foreign = str(d.get('command')); s.warn(strangers(s.foreign))
            else:
                if d.get('msg') in (0, None) and all(k in d for k in s.WHOLE): s.v = {}; s.whole = d; s.full += 1; s.at_full = awake()      # the X1C is said to send complete reports always. Such a one replaces everything, others are merged
                s.v.update(d); s.at = awake()
                if 'gcode_state' in d: s.said = s.at                  # when the printer has last said what it is doing. All other reports only repeat what we remember
            s.lock.notify_all()
    def connect(s):
        if s.c: return
        import paho.mqtt.client as mqtt
        s.c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id='x1cqueue-%d' % os.getpid()); s.c.username_pw_set('bblp', s.code); s.c.tls_set_context(_ctx())
        s.c.on_connect = lambda c, *a: (c.subscribe('device/%s/report' % s.serial), s._pub('pushing', command='pushall')); s.c.on_message = lambda c, u, m: s.feed(m.payload)
        s.c.connect(s.host, s.MQTT, 30); s.c.loop_start(); s.fresh(30)
    def hide(s, t):
        """The text without the access code, also as it stands in the address of the camera."""
        for c in {s.code, urllib.parse.quote(s.code, '')} - {''}: t = str(t).replace(c, '***')
        return str(t)
    def close(s):
        if s.c: s.c.loop_stop(); s.c.disconnect(); s.c = None
    def _pub(s, cat, **kw):
        q = str(next(s.seq)); t = json.dumps({cat: dict(sequence_id=q, **kw)})
        with s.lock:                                                  # nothing is heard between the last look and handing ours to the library (feed). What the printer accepts while its answer is on the way, a millisecond or more, nobody can see
            if cat == 'print': s.alone()
            s.own[q] = kw.get('command'); s.c.publish('device/%s/request' % s.serial, t, qos=0); return q   # qos 0: a start must never be sent twice
    def _ack(s, q, t=20):
        end = time.monotonic() + t
        with s.lock:
            while q not in s.acks:
                if time.monotonic() > end: raise Away('the printer did not answer the command: are LAN mode and Developer Mode on?')
                s.lock.wait(.5)
            r, why = s.acks.pop(q)
        if r.lower() != 'success': raise Halt('the printer refused: %s' % why)
    def fresh(s, t=20):
        """A complete report that arrived after this call, just as it came: no part of another report is mixed into it."""
        n = s.full; end = time.monotonic() + t; ask = 0.
        with s.lock:
            while s.full <= n:
                if time.monotonic() > ask: ask = time.monotonic() + s.ASK; s._pub('pushing', command='pushall')      # again if it was lost, or ignored because it came too soon after the last one
                if time.monotonic() > end: raise Away('no status from the printer. Is it on and in LAN mode, and are printer (address), serial and code in config.json right?')
                s.lock.wait(.5)
            return dict(s.whole)
    def agreed(s, test):
        """The rule for everything that settles an order or lets a hand go in: one report may be old and arrive late, and parts of two may mix. So what a report seems to say is only a hint. It counts when two complete ones say the same,
        each asked for after the one before. Returns the last one, or None. Away if the printer is silent."""
        for _ in range(2):
            v = s.fresh()
            if not test(v): return None
        return v
    def report(s):
        """Latest status. Asks for a complete one if nothing came for half a minute, or only parts for a whole one: a lost or an old message must
        not be believed for ever. None if the printer is silent."""
        if awake() - s.at > 30 or awake() - s.at_full > 60:
            try: return s.fresh()
            except Away: return None
        with s.lock: return dict(s.v)
    def upload(s, name, raw):
        """raw: all bytes of the file. The caller has checked exactly these. Reported by programs that serve many Bambu printers: the end of a transfer is
        often not confirmed although all has arrived, the file may still be written out for minutes, and some firmware cannot encrypt the connection for
        the file itself. So only the size counts, asked over a new connection, and if it stays wrong the file goes once more without encryption (password
        and commands are always encrypted). Only what is refused in both ways is refused for good. One owner reports error 553 on every upload with
        firmware 01.12.00.00 (research/market.md, C): then another "folder" in config.json may help, or nothing."""
        why = []; no = 0
        for clear in (s.clear, not s.clear):
            try: s._send(s.folder + name, raw, clear); s.clear = clear; return
            except (OSError, EOFError, ftplib.Error) as e: why.append(s.hide(str(e) or repr(e))); no += isinstance(e, ftplib.error_perm)
        raise (Halt if no == 2 else Away)('%s: %s' % ('the printer refuses the upload into its folder "%s"' % s.folder if no == 2 else 'upload failed', '; then: '.join(why)))
    def _ftp(s, clear=False):
        f = ImplicitFTPS(context=_ctx())
        try: f.connect(s.host, s.PORT, s.FTP); f.login('bblp', s.code); (f.prot_c if clear else f.prot_p)(); f.voidcmd('TYPE I'); return f
        except BaseException: f.close(); raise
    def _bye(s, f):
        """The printer has room for few connections, so each one is ended, but nobody waits long for the answer."""
        try: f.sock.settimeout(3); f.quit()
        except (OSError, EOFError, AttributeError, ftplib.Error): pass
        f.close()
    def _send(s, path, raw, clear):
        f = s._ftp(clear); said = 'no confirmation'
        try:
            with f.transfercmd('STOR ' + path) as c:
                c.settimeout(s.FTP)
                for i in range(0, len(raw), 65536): c.sendall(raw[i:i + 65536])      # in pieces: the time limit is for one call
                if not clear:
                    try: c.settimeout(min(5., s.FTP)); c.unwrap()
                    except (OSError, ValueError): pass
            try: said = f.voidresp()
            except (OSError, EOFError, ftplib.Error) as e: said = str(e) or repr(e)
        finally: s._bye(f)
        end = time.monotonic() + s.WRITES
        while True:
            try:
                f = s._ftp(clear)
                try: n = f.size(path)
                finally: s._bye(f)
            except (OSError, EOFError, ftplib.Error) as e: n = str(e) or repr(e)      # also "no such file": while it is still being written, that proves nothing
            if n == len(raw) or type(n) is str and n[:3] in ('500', '502') and said[:3] == '226': return      # a printer that does not know the question: then its own "done" has to do
            if time.monotonic() > end: raise OSError('the file has not arrived. Size: %s, expected %d. End of the transfer: %s' % (n, len(raw), said))
            time.sleep(min(5., s.WRITES / 10))
    def still(s, v, who, state):
        """Stops unless the status v shows the same rest as before, the printer still knows how high its bed stands, and our last marker still stands there:
        whoever homes or moves an axis at the screen changes it. Another program shows at once by the printer's answer to its order."""
        resting(v, who, state); homed(v); s.alone()
        if s.mark and v.get('stg_cur') != s.mark: raise Halt('something else has moved the printer since the last step')
    def alone(s):
        if s.foreign: raise Halt('another program has given the printer an order (%s)' % s.foreign)
    def forget(s):
        """From here on nobody else may move the printer: a marker from before does not count."""
        s.mark = 0
    def start(s, name, entry, job):
        """Orders the print. Away: the order may have arrived all the same."""
        s._ack(s._pub('print', command='project_file', param=entry, url='ftp://' + s.folder + name, file='', md5='', subtask_name=job, bed_type='auto', project_id='0', profile_id='0', task_id='0', subtask_id='0',
            timelapse=False, bed_leveling=True, flow_cali=False, vibration_cali=False, layer_inspect=False, use_ams=s.ams, ams_mapping=s.slots))
    def photo(s, t=15.):
        """One JPEG from the printer's camera: RTSPS on port 322, read by the program ffmpeg. "LAN Only Liveview" has to be on at the printer. The chamber
        light is switched on first: without it the picture is black."""
        if s.c: s._pub('system', command='ledctrl', led_node='chamber_light', led_mode='on', led_on_time=500, led_off_time=500, loop_times=0, interval_time=0)
        x = shutil.which(s.ffmpeg)
        if not x: raise OSError('the program "%s" is missing on this computer ("ffmpeg" in config.json)' % s.ffmpeg)
        a = [x, '-nostdin', '-loglevel', 'error', '-rtsp_transport', 'tcp', '-i', 'rtsps://bblp:%s@%s:322/streaming/live/1' % (urllib.parse.quote(s.code, ''), s.host), '-frames:v', '1', '-c:v', 'mjpeg', '-q:v', '3', '-f', 'image2pipe', '-']
        try: r = subprocess.run(a, stdin=subprocess.DEVNULL, capture_output=True, timeout=t)
        except subprocess.TimeoutExpired: raise OSError('the camera sent no picture in %d s' % t) from None      # the error itself would show the address with the code
        except OSError as e: raise OSError('ffmpeg cannot be started: %s' % s.hide(e)) from None
        p = r.stdout
        if r.returncode or p[:2] != b'\xff\xd8' or p[-2:] != b'\xff\xd9': raise OSError('the camera sent no picture: %s' % s.hide(r.stderr.decode('utf8', 'replace').strip()[-200:]))
        return p
    def gcode(s, text): s._ack(s._pub('print', command='gcode_line', param=text + '\n'))
    def quiet(s, who, state, sleep, clock, guard=None):
        """Returns when the printer has just said that it is at rest as before. guard(): the last look at the rest of the machine; it comes after all questions to
        the printer, directly before what follows. Printer and board may come back one after the other: then both are asked again, for a minute."""
        end = clock() + 60
        while True:
            try:
                v = s.fresh(); s.still(v, who, state)
                if guard: guard()
                return v
            except Away:
                if clock() > end: raise
                sleep(1)
    tell = staticmethod(lambda mark: None)
    def moves(s, lines, who, state, sleep=time.sleep, clock=time.monotonic, patience=90., guard=None):
        """Sends moves as one command and returns when the last one is really over. The answer to the command only means "accepted", so the
        printer gets "M400" (wait for the moves) and a marker number behind them, which then shows up in its status (measured on an A1 mini by the bambu-rs project;
        on the X1C still to be shown, docs/MEASURE.md). One lost message changes nothing: the status is asked for again, and an order whose answer is lost is
        not given a second time, because the marker tells whether it was carried out. who, state: name of the last job and state of the printer. If they
        change, somebody else uses it. guard: see quiet. tell(marker): writes down, before the order goes out, that the bed may move from now on, and tell(0) that the end has been
        seen. An order that is late or lost stays written down: only its own marker, or a printer that was switched off, settles it (runner.py)."""
        if not s.mark and lines: s.moves('', who, state, sleep, clock, patience)       # first of all wait for what an earlier, interrupted program may have left moving: its marker must not be taken for ours
        other = lambda n: 200 + (n - 199) % 6 if n in range(200, 206) else 200      # all six in turn: an old report of the last five moves never shows the expected number
        if lines:
            mark = other(s.mark); s.tell(mark)                        # s.mark is what the printer shows now (still)
            try: s.quiet(who, state, sleep, clock, guard)             # directly before the order: nothing that may wait stands between the last look and it
            except BaseException: s.tell(0); raise                    # nothing was sent
        else: mark = other(s.quiet(who, state, sleep, clock, guard).get('stg_cur'))
        s.mark = mark; v = None
        try: s.gcode((lines + '\nM400\nM1002 gcode_claim_action : %d' % mark).strip())
        except Away: pass
        except Halt:                                                  # the printer itself has said no
            if lines: s.tell(0)
            raise
        end = clock() + patience; ask = clock() + 30
        while True:
            if clock() > ask:                                   # in case a message got lost
                ask += 30
                try: v = s.fresh()
                except Away: v = None
            else: v = s.report()
            s.alone()
            if clock() > end: raise Halt('the printer did not report the end of its moves. It may still move, or it never got the order')
            if v:
                resting(v, who, state); homed(v)
                try: over = v.get('stg_cur') == mark and s.agreed(lambda v: v.get('stg_cur') == mark)
                except Away: over = None
                if over:
                    resting(over, who, state); homed(over)
                    if lines: s.tell(0)
                    return
            sleep(.5)
OFF = 'If you cannot wait for that: switch the printer off at its plug, wait half a minute, switch it on, look at its screen (say no if it asks whether to go on with a print) and do not home it. Then "python -m x1cqueue off"'
OTHER = 'Another program has given the printer an order (%s), and this queue cannot see when it is carried out: that may happen at any moment, also after a long time. If a plate change is going on, or a print has been ordered that has not begun, do not wait: switch the printer off at its plug now. Otherwise close that program, and if it began something, let it end, or cancel it at the printer\'s screen. Only when you have seen its end: "python -m x1cqueue closed". '
def strangers(order): return 'HANDS OFF, the plate stays where it is. ' + OTHER % order + OFF
def hands(p, ordered=False, pending='', move=0, other=''):
    """What somebody has to know who goes to the machine after a stop: the queue stands still, but does the printer? ordered: a job is marked as printing. Until the
    printer says so itself, some time may pass after the order. pending: name of a print that was ordered and never seen. move: marker of a move of the bed whose end
    nobody has seen. other: an order of another program. None of the three is taken back by time, or by a printer that says "idle" or nothing at all."""
    other = other or getattr(p, 'foreign', '')
    if other: return strangers(other)
    try:
        v = p.report()
        for _ in range(9):                                            # what the last report says has to be said twice more (agreed)
            if not v: break
            w = p.agreed(lambda x: all(x.get(k) == v.get(k) for k in ('gcode_state', 'subtask_name')))
            if w: v = w; break
            v = p.fresh()
        else: v = {}
    except (Halt, OSError, AttributeError): v = None                  # AttributeError: never connected
    g = v and v.get('gcode_state'); mute = '' if v is not None else 'The printer does not answer, and its screen may say "idle" all the same. '
    if pending and g in (None, 'IDLE', 'FINISH', 'FAILED'): return 'HANDS OFF, the plate stays where it is. %sThe start of %s was ordered, and nobody has seen it begin: it may begin at any moment, also after a long time. If it does, let it end, or cancel it at the printer\'s screen. %s' % (mute, pending, OFF)
    if move: return 'HANDS OFF. %sA move of the bed was ordered, and nobody has seen its end: it may begin or go on at any moment, however long everything has stood still. "python -m x1cqueue still" waits for its end and tells you. %s' % (mute, OFF)
    if v is None: return 'HANDS OFF. Nobody knows what the printer is doing: it does not answer. Look at its screen before you touch anything'
    if ordered and g in ('IDLE', 'FINISH', 'FAILED'): return 'HANDS OFF. A print has been ordered: it may begin at any moment, or it is just over. Cancel it at the printer\'s screen, or wait until the screen shows that it has ended. Then docs/OPERATION.md, "When it stops"'
    if g in ('IDLE', 'FINISH', 'FAILED'): return 'AT REST: the printer says that no job is running, and every move of the bed that this queue has ordered has been seen to end. Look that bed and ladder really stand still, and that the bed is cold. If anybody else may have used the printer, also at its own screen: it cannot be told here what they have started, so look at that screen for two minutes first. Then docs/OPERATION.md, "When it stops"'
    return 'HANDS OFF. Only the queue has stopped, the printer has not (%s). Let the print end, or cancel it at the printer\'s screen and wait until everything stands still and the bed is cold. Then docs/OPERATION.md, "When it stops"' % (g or 'it does not say what it does')
CANCELLED = (0x0300400C, 0x0500400E)      # "print was cancelled": stays in the status until the next print (reported by others)
def name(v): return v.get('subtask_name') or ''
def resting(v, who=None, state=None):
    """Stops unless this status says clearly that no job is running, that nothing is wrong, and (if given) that it is still the same rest after
    the same job."""
    g = v.get('gcode_state'); e = v.get('print_error') or 0
    if g not in ('IDLE', 'FINISH', 'FAILED'): raise Halt('the printer is busy or its state is unknown: %s' % g)
    if who and not name(v): raise Halt('the printer no longer knows its last job: it has probably been switched off since')
    if who is not None and name(v) != who: raise Halt('somebody else used the printer: %s' % name(v))
    if state is not None and g != state: raise Halt('the printer was at "%s" and now says "%s"' % (state, g))
    if e and not (g == 'FAILED' and e in CANCELLED): raise Halt('the printer shows error %s. Clear it there first' % e)
def flags(v):
    try: return int(v.get('home_flag') or 0)
    except (TypeError, ValueError): return 0
def homed(v):
    """Stops unless the printer says that it knows how high its bed stands."""
    if not flags(v) & 4: raise Halt('the printer does not know how high its bed stands (Z is not homed). Home it at its screen first, never with a print on the bed, and with nothing under the bed')
def door(v): return 'open' if flags(v) & 0x800000 else 'closed'      # only reported: one owner saw no change of this bit

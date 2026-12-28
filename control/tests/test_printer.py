"""The X1 Carbon as the network shows it: the real paho-mqtt at a made-up MQTT server, the real upload at a made-up file service, a made-up ffmpeg."""
import json, os, threading, time, pytest
from kit import *
from broker import Broker
from card import Card
from x1cqueue import printer as R
from x1cqueue.printer import Printer, door, homed, resting
CODE = 'se cret/9'
@pytest.fixture
def line(monkeypatch):
    b = Broker(code=CODE); monkeypatch.setattr(Printer, 'MQTT', b.port); monkeypatch.setattr(Printer._ack, '__defaults__', (2,)); p = Printer('127.0.0.1', 'S', CODE); p.connect(); time.sleep(.3); yield b, p
    p.close(); b.h.close()
def test_status_moves_and_start_over_the_real_library(line):
    b, p = line; assert b.logins == [['bblp', CODE]]; v = p.fresh(); assert v['subtask_name'] == 'old'; p.moves('G90\nG1 Z170 F600', 'old', 'FINISH'); assert [o['param'].split('\n') for o in b.orders] == [['M400', 'M1002 gcode_claim_action : 200', ''], ['G90', 'G1 Z170 F600', 'M400', 'M1002 gcode_claim_action : 201', '']] and p.v['stg_cur'] == p.mark == 201
    p.start('a.gcode.3mf', 'Metadata/plate_1.gcode', 'a'); o = b.orders[-1]; assert len(b.orders) == 3 and {k: o[k] for k in ('command', 'param', 'url', 'subtask_name', 'use_ams', 'bed_leveling')} == dict(command='project_file', param='Metadata/plate_1.gcode', url='ftp:///cache/a.gcode.3mf', subtask_name='a', use_ams=False, bed_leveling=True)
def test_the_library_comes_back_by_itself_and_delivers_nothing_late(line):
    """A start that was ordered while the connection was gone must not reach the printer minutes later, when the plate may be gone."""
    b, p = line; b.cut(False); time.sleep(.5)
    with pytest.raises(Away): p.start('a.gcode.3mf', 'x', 'a')
    with pytest.raises(Away): p.fresh(1)
    b.open = True; end = time.monotonic() + 20
    while True:
        try: p.fresh(2); break
        except Away: assert time.monotonic() < end
    time.sleep(1); assert len(b.logins) >= 2 and b.orders == []
def test_a_lost_answer_brings_no_second_order(line):
    b, p = line; b.mute = 'answer'; p.moves('G1 Z170', 'old', 'FINISH', sleep=lambda d: time.sleep(.05)); assert len(b.orders) == 2; b.mute = True
    with pytest.raises(Away): p.start('a', 'x', 'a')
    assert len(b.orders) == 3
def test_an_order_whose_marker_never_comes(line):
    b, p = line; t = [0.]; p.mark = 200; b.v['stg_cur'] = 200; b.mute = 'marker'
    with pytest.raises(Halt, match='did not report the end'): p.moves('G1 Z170', 'old', 'FINISH', sleep=lambda d: t.__setitem__(0, t[0] + 5), clock=lambda: t[0])
    assert len(b.orders) == 1
@pytest.mark.parametrize('kw,why', [(dict(gcode_state='RUNNING'), 'busy'), (dict(subtask_name='other'), 'somebody else'), (dict(gcode_state='IDLE'), 'now says'), (dict(print_error=5), 'error 5'), (dict(home_flag=3), 'not homed'), (dict(stg_cur=0), 'something else has moved')])
def test_nothing_is_sent_when_the_last_report_is_not_as_before(line, kw, why):
    b, p = line; p.mark = 200; b.v['stg_cur'] = 200; b.v.update(kw)
    with pytest.raises(Halt, match=why): p.moves('G1 Z170', 'old', 'FINISH')
    assert b.orders == []
def test_a_wrong_access_code_is_named_but_not_told(monkeypatch):
    b = Broker(code='other'); monkeypatch.setattr(Printer, 'MQTT', b.port); fresh = Printer.fresh; monkeypatch.setattr(Printer, 'fresh', lambda s, t=20: fresh(s, 2)); p = Printer('127.0.0.1', 'S', CODE)
    with pytest.raises(Halt, match='code') as e: p.connect()
    p.close(); b.h.close(); assert CODE not in str(e.value)
def test_complete_and_partial_reports():
    p = Printer('h', 's', 'c'); say = lambda **d: p.feed(json.dumps(dict(print=d))); W = dict(gcode_state='IDLE', stg_cur=0, home_flag=7, print_error=0, subtask_name='a')
    say(**W, bed_temper=25, mc_percent=3); say(bed_temper=30); assert p.v['bed_temper'] == 30 and p.full == 1; say(**W); assert 'bed_temper' not in p.v and p.full == 2      # a value that is no longer told is no longer known
    say(gcode_state='RUNNING', msg=1); assert p.full == 2
    for junk in (b'', b'{', b'[]', b'{"print": 3}', b'{"system": {}}', b'\xff\xfe'): p.feed(junk)
    assert p.v['gcode_state'] == 'RUNNING'
def test_homed_and_door():
    homed(dict(home_flag=4)); homed(dict(home_flag=0x800007)); assert door(dict(home_flag=0x800007)) == 'open' and door(dict(home_flag=7)) == 'closed' == door({})
    for v in ({}, dict(home_flag=None), dict(home_flag=0), dict(home_flag=3), dict(home_flag='?'), dict(home_flag=0x800003)):
        with pytest.raises(Halt, match='not homed'): homed(v)
def test_only_a_cancelled_print_may_leave_its_error_behind():
    resting(dict(gcode_state='FAILED', print_error=0x0300400C))
    for g, e in (('FAILED', 0x0300400D), ('FINISH', 0x0300400C), ('IDLE', 1)):
        with pytest.raises(Halt, match='error'): resting(dict(gcode_state=g, print_error=e))
def test_a_status_from_before_the_computer_slept_is_old(monkeypatch):
    t = [100.]; monkeypatch.setattr(R, 'awake', lambda: t[0]); p = Printer('h', 's', 'c'); p.feed(json.dumps(dict(print=dict(gcode_state='RUNNING', stg_cur=0, home_flag=7, print_error=0, subtask_name='a')))); asked = []
    monkeypatch.setattr(p, 'fresh', lambda *a: (asked.append(1), dict(gcode_state='FINISH'))[1]); assert p.report()['gcode_state'] == 'RUNNING' and not asked; t[0] += 8 * 3600; assert p.report()['gcode_state'] == 'FINISH' and asked
def test_an_old_piece_is_believed_for_a_minute_at_most(monkeypatch):
    """Found by a reviewer: if the printer sends parts, an old one stayed for five minutes, and after two the watch marked the job failed while it printed."""
    t = [100.]; monkeypatch.setattr(R, 'awake', lambda: t[0]); v = dict(gcode_state='RUNNING', stg_cur=0, home_flag=7, print_error=0, subtask_name='a'); p = Printer('h', 's', 'c'); say = lambda **d: p.feed(json.dumps(dict(print=d))); say(**v)
    monkeypatch.setattr(p, 'fresh', lambda *a: (say(**v), dict(p.whole))[1]); t[0] += 5; say(gcode_state='IDLE', msg=1); n = 0
    while p.report()['gcode_state'] == 'IDLE': t[0] += 1; n += 1; say(bed_temper=60, msg=1)
    assert 30 < n <= 60 < Runner.LOST
def test_the_clock_goes_on_while_the_computer_sleeps(monkeypatch):
    from types import SimpleNamespace as N
    assert Runner.__init__.__defaults__[-3] is R.awake
    for have, want in ((dict(CLOCK_BOOTTIME=7, CLOCK_MONOTONIC=1), 7), (dict(CLOCK_MONOTONIC=1), 1), ({}, 'm')): monkeypatch.setattr(R, 'time', N(clock_gettime=lambda n: n, monotonic=lambda: 'm', **have)); assert R.awake() == want
def test_an_order_of_another_program_is_noticed():
    p = Printer('h', 's', 'c'); sent = []; p.c = type('C', (), dict(publish=lambda s, t, m, qos: sent.append(json.loads(m))))(); say = lambda **k: p.feed(json.dumps(dict(print=k))); v = dict(gcode_state='IDLE', stg_cur=0, home_flag=7, print_error=0, subtask_name='a')
    q = p._pub('print', command='gcode_line', param='G1'); say(command='gcode_line', sequence_id=q, result='success'); say(command='extrusion_cali_get', sequence_id='20001', result='success'); say(**v); p.still(v, 'a', 'IDLE')
    say(command='gcode_line', sequence_id='20002', result='success'); assert p.foreign == 'gcode_line'
    with pytest.raises(Halt, match='another program'): p.still(v, 'a', 'IDLE')
    for c in ('back_to_center', 'xyz_ctrl', 'something_new'): say(command=c, sequence_id='20003', result='success'); assert p.foreign == c
    assert int(q) > 10 ** 9
    p.forget(); assert p.foreign == 'something_new'                  # no step of ours takes it back
    say(command='project_file', sequence_id='20004', result='success'); say(command='gcode_line', sequence_id='20005', result='success'); assert p.foreign == 'project_file'      # a start may still come, whatever follows it
    p.foreign = ''; p.still(v, 'a', 'IDLE')
# ---- the upload
def client(c, code='code', folder='cache', ftp=1., writes=2.): p = Printer('127.0.0.1', 's', code, folder=folder); p.PORT = c.port; p.FTP = ftp; p.WRITES = writes; return p
@pytest.mark.parametrize('end,times', [('polite', 1), ('closes', 1), ('silent', 1), ('426', 1), ('slow', 1), ('missing', 1), ('nosize', 1), ('noprot', 1), ('plain', 2)])
def test_upload_believes_only_the_size(end, times):
    c = Card(end); p = client(c); raw = os.urandom(300000)
    try:
        p.upload('a b.gcode.3mf', raw); assert c.files['/cache/a b.gcode.3mf'][1] == raw and c.stored == times and p.clear == (end in ('plain', 'noprot'))
        p.upload('c', raw); assert c.files['/cache/c'][1] == raw and c.stored == times + 1      # it remembers what has worked
    finally: c.close()
@pytest.mark.parametrize('folder,path', [('cache', '/cache/a'), ('/cache/', '/cache/a'), ('', '/a'), ('/', '/a'), ('model/x', '/model/x/a')])
def test_the_folder_can_be_chosen(folder, path):
    c = Card('polite'); client(c, folder=folder).upload('a', b'x' * 1000); c.close(); assert list(c.files) == [path]
def test_upload_that_loses_something_or_is_refused():
    for end, code, kind, why in (('short', 'code', Away, 'Size: 500, expected 1000'), ('refuses', 'code', Halt, 'refuses the upload into its folder "/cache/": 553'), ('polite', 'wrong9', Halt, '530')):
        c = Card(end); p = client(c, code, ftp=5., writes=.3)
        with pytest.raises(kind, match=why) as e: p.upload('a', b'x' * 1000)
        assert type(e.value) is kind and 'wrong9' not in str(e.value); c.close()
# ---- the picture
@pytest.fixture
def ffmpeg(tmp_path, monkeypatch):
    """A made-up ffmpeg: writes down what it was called with and does "do"."""
    monkeypatch.setattr(R.shutil, 'which', lambda n: n if n == 'ffmpeg' else None); real = R.subprocess.run; calls = []
    def run(do, code=CODE):
        monkeypatch.setattr(R.subprocess, 'run', lambda a, **k: (calls.append(a), real([sys.executable, '-c', 'import sys, time; u = sys.argv[1]; o = sys.stdout.buffer\n' + do, a[a.index('-i') + 1]], **k))[1]); return Printer('127.0.0.1', 'S', code)
    run.calls = calls; return run
def test_a_picture(ffmpeg): assert ffmpeg(r"o.write(b'\xff\xd8picture\xff\xd9')").photo() == b'\xff\xd8picture\xff\xd9' and 'rtsps://bblp:se%20cret%2F9@127.0.0.1:322/streaming/live/1' in ffmpeg.calls[0]
@pytest.mark.parametrize('do', ['sys.exit("cannot open " + u)', r"o.write(b'\xff\xd8half')", 'pass', 'time.sleep(9)', r"o.write(b'\xff\xd8x\xff\xd9'); sys.exit('late error ' + u)"])
def test_no_picture_and_the_code_is_not_told(ffmpeg, do):
    import traceback
    with pytest.raises(OSError, match='camera') as e: ffmpeg(do).photo(2.)
    t = ''.join(traceback.format_exception(e.value)); assert CODE not in t and 'se%20cret' not in t and 'cret%2F9' not in t
def test_a_missing_ffmpeg_is_named():
    with pytest.raises(OSError, match='"no-ffmpeg-here" is missing'): Printer('h', 's', CODE, ffmpeg='no-ffmpeg-here').photo()
def test_a_request_that_the_printer_ignores_is_repeated():
    """Found by a reviewer: perhaps a printer answers no second request directly after the first. Nobody knows."""
    import threading
    p = Printer('h', 's', 'c'); p.ASK = .3; n = []; v = dict(gcode_state='IDLE', stg_cur=200, home_flag=7, print_error=0, subtask_name='x', msg=0)
    def pub(cat, **kw): n.append(1); len(n) % 3 == 0 and threading.Timer(.05, lambda: p.feed(json.dumps(dict(print=v)).encode())).start(); return '1'
    p._pub = pub; assert p.agreed(lambda x: x['stg_cur'] == 200)['stg_cur'] == 200 and len(n) == 6
@pytest.mark.parametrize('late', [dict(command='gcode_line'), dict(command='project_file'), {}])
def test_a_refusal_of_an_earlier_program_does_not_cancel_an_order(late):
    """Astra, review 5: the numbers of the orders began at the clock's seconds, and a late copy of an old refusal took the note of a start away that the printer had accepted. The start came 40 s later, on nothing."""
    new = lambda: Printer('h', 's', 'c'); say = lambda p, **k: p.feed(json.dumps(dict(print=k)).encode()); old = []
    for i in range(50):
        p = new(); p.c = type('C', (), dict(publish=lambda *a, **k: None))(); ids = {p._pub('print', command='gcode_line', param='G1') for _ in range(40)}; assert not ids & set(old); old += ids
    q = p._pub('print', command='project_file', param='x')            # and even if the number is the same: only the answer to this very command counts
    if late != dict(command='project_file'):
        say(p, sequence_id=q, result='FAIL', reason='old', **late)
        with pytest.raises(Away): p._ack(q, .1)
        say(p, sequence_id=q, result='success', command='project_file'); p._ack(q, .1)
    else:
        say(p, sequence_id=q, result='FAIL', reason='no', **late)
        with pytest.raises(Halt, match='refused: no'): p._ack(q, .1)

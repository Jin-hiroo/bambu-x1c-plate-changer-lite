"""The commands as somebody types them: answers, locks, refusals, and the access code in none of them."""
import io, json, re, subprocess, threading, time, pytest
from kit import *
import x1cqueue.__main__ as M
from uno import Port, Twin
from x1cqueue import board as X
CODE = 'S3cretCode'; C = dict(printer='127.0.0.1', serial='x', code=CODE, board='COM9', heights=dict(hold=100, clear=175, file=173, hang=200, lay=216, low=245), reach=50.8)
@pytest.fixture
def cli(tmp_path, monkeypatch, capsys):
    """ask(words) -> (exit code, answer). ask.conf(...) writes config.json. The printer and the board behind it are the made-up ones."""
    monkeypatch.setattr(M, 'HOME', str(tmp_path / 'h')); os.makedirs(M.HOME); w = World(); w.sleep(1); w.close = lambda: None; w.connect = lambda: None; w.args = []
    def printer(host, serial, code, *a): w.args.append((host, serial, code) + a); return w
    monkeypatch.setattr(M, 'Printer', printer); monkeypatch.setattr(M, 'Board', lambda port: w); monkeypatch.delenv('BAMBU_ACCESS_CODE', raising=False)
    R = M.Runner; monkeypatch.setattr(M, 'Runner', lambda *a, **k: R(*a, sleep=w.sleep, clock=w.clock, **k)); real = dict(bed=M.bed, ladder=M.ladder)
    monkeypatch.setattr(M, 'bed', lambda *a, **k: real['bed'](*a, sleep=w.sleep, clock=w.clock, **k)); monkeypatch.setattr(M, 'ladder', lambda *a: real['ladder'](*a, sleep=w.sleep, clock=w.clock))
    def ask(*a): capsys.readouterr(); c = M.main(list(a)); o = capsys.readouterr().out; ask.all = o; assert CODE not in o; return c, json.loads(o[o.index('{\n'):] if '{\n' in o else o)
    def conf(**k): json.dump({a: b for a, b in dict(C, **k).items() if b is not None}, open(M.HOME + '/config.json', 'w'))
    ask.conf = conf; ask.w = w; ask.real = R; conf(); return ask
def hears(w, monkeypatch):
    """From now on the person of the made-up world hears the questions of every command."""
    S = M.Store
    class Q(S):
        def __init__(s, f): super().__init__(f); w.store = s
    monkeypatch.setattr(M, 'Store', Q)
def test_files_and_the_queue(cli, tmp_path):
    f = file3mf(tmp_path / 'My part (1).gcode.3mf'); b = file3mf(tmp_path / 'bad.gcode.3mf', sliced(z=170)); x = str(tmp_path / 'cut.gcode.3mf'); open(x, 'wb').write(open(f, 'rb').read()[:900])
    c, o = cli('check', f, b); assert o[f]['ok'] and not o[b]['ok']; c, o = cli('add', x, str(tmp_path / 'none'), f, b); assert c == 0 and len(o['added']) == 1 and o['added'][0].startswith('x1c_My_part_1_') and len(o['refused']) == 3 and 'damaged' in o['refused'][x]
    c, o = cli('status'); assert o['board']['park']['on'] and len(o['jobs']) == 1 and o['new'] == [] and o['ask'] is None
    with M.Lock(): assert cli('add', f)[1]['added']; c, o = cli('status'); assert len(o['jobs']) == 1 and len(o['new']) == 1 and 'already active' in o['board']['error'] and cli('run')[0] == 1 and cli('rail', '2')[1] == {'rail': 2} and cli('status')[1]['said'] == 1
    assert cli('rail', '3')[1] == {'rail': 3} and cli('blanks', '7')[1] == {'blanks': 7, 'look': M.MARKS} and cli('blanks', '0')[1] == {'blanks': 0} and cli('blanks', '7')[0] == 0 and Store(M.HOME).d['rail'] == 3 and Store(M.HOME).d['blanks'] == 7 and len(Store(M.HOME).d['jobs']) == 2 and cli('remove', '1')[0] == 0 and cli('remove', '1')[0] == 1
    q = Store(M.HOME); q.set(q.d['jobs'][0], job_status='printing'); assert 'still marked' in cli('bed', '100')[1]['error'] and 'still marked' in cli('exchange')[1]['error'] and cli('remove', '2')[0] == 0 and Store(M.HOME).d['jobs'][0]['status'] == 'failed'
@pytest.mark.parametrize('words', ['nonsense', 'run now', 'run --ready', 'exchange 2', 'exchange --steps 2', 'ladder in', 'ladder grip', 'ladder in grip --alone', 'ladder --alone', 'ladder in up --alone', 'bed', 'bed up', 'bed 10', 'bed 251', 'bed nan', 'bed inf', 'bed 100 200 300', 'ladder', 'ladder up', 'ladder in out', 'rail', 'rail -1', 'rail x', 'blanks', 'remove', 'remove 9', 'photo bare', 'bed 100 x', 'trial', 'trial a', 'switches x', 'ok 1234', 'no'])
def test_commands_that_make_no_sense_move_nothing(cli, words): z = cli.w.Z; c, o = cli(*words.split()); assert c == 1 and o['error'] and cli.w.Z == z and not cli.w.sent and not cli.w.todo
def test_bed_and_ladder(cli):
    """Every command is a program of its own, and every start of it restarts the UNO: whatever the board knew is gone."""
    w = cli.w; w.bed = None; fresh = lambda: setattr(w, 'ch', type(w.ch)()) or w.sleep(1)
    c, o = cli('bed', '245'); assert c == 0 and w.Z == 245 and o['door'] == 'closed'; fresh()
    assert cli('bed', '100')[0] == 0 and w.Z == 100 and not bad(w); fresh()
    cli.conf(printer=None, code=None); c, o = cli('ladder', 'in', 'grip', 'out', 'in', 'park', '--alone'); assert c == 0 and o['park'] and not o['in'] and [abs(x - y) < 6 for x, y in zip(o['mm'], (56, 8, 317, 324, 56))] == [True] * 5; fresh()
    assert cli('ladder', 'in', '--alone')[0] == 0; fresh(); c, o = cli('ladder', 'in', '--alone'); assert c == 1 and 'not where this order begins' in o['error']; fresh()
    cli.conf(); c, o = cli('bed', '150'); assert c == 1 and 'not parked' in o['error'] and w.Z == 100
def test_after_a_stop_the_bed_stays_low_and_the_ladder_is_moved_by_hand(cli, monkeypatch):
    """Found by a reviewer: a note about the height of the bed from before the change let the bed drive up into the ladder."""
    w = cli.w; hears(w, monkeypatch); assert cli('bed', '100')[0] == 0; w.bed = 'dirty'; cli('blanks', '3'); w.person = lambda a: a['kind'] != 'bare'; w.sleep(1); c, o = cli('exchange'); assert c == 1 and 'said no' in o['error'] and not w.levels()[1]; z = w.Z
    for k in ('100', '175', '245'): c, o = cli('bed', k); assert c == 1 and w.Z == z
    tidy(w); w.bed = None; w.sleep(1); c, o = cli('bed', '100'); assert c == 1 and 'When it stops' in o['error']; assert cli('bed', '175')[0] == 0 and w.Z == 175 and cli('bed', '100')[0] == 1
    w.person = careful(w); assert cli('exchange')[0] == 0 and cli('bed', '150')[0] == 0 and not bad(w)
def test_a_tall_print_that_may_still_stand_there_keeps_the_bed_low(cli, monkeypatch, tmp_path):
    """Found by the second reviewer: the queue knew the height of the last print, and "bed 100" lifted it into the head."""
    w = cli.w; hears(w, monkeypatch); f = careful(w); cli('blanks', '3'); cli('add', file3mf(tmp_path / 'a.gcode.3mf', sliced(z=150, ours=True)), file3mf(tmp_path / 'b.gcode.3mf')); n = []
    w.person = lambda a: (n.append(a['kind']), a['kind'] != 'begin' or n.count('begin') < 2, f(a))[1] and w.bed != 'crooked'
    w.hook = lambda: w.started and w.v.update(bed_temper=60. if len(w.started) == 1 and n.count('begin') < 2 and w.t < 9000 else 25.); c, o = cli('run'); w.hook = lambda: None
    if Store(M.HOME).d['tall'] == 0: Store(M.HOME).set(tall=150)      # it was changed before the no: then as if it had not been
    for k in ('100', '154'): c, o = cli('bed', k); assert c == 1 and '150 mm high' in o['error']
    w.x = P; w.front = w.hung = None; w.sleep(1); assert cli('bed', '155')[0] == 0 and w.Z == 155
def test_a_person_says_that_the_bed_is_empty(cli, monkeypatch):
    """Found by the third reviewer: the message sent people to "run --clean", which does nothing when no job waits, and without a board there was no way at all."""
    w = cli.w; hears(w, monkeypatch); w.person = careful(w); w.bed = None
    for kw in (dict(tall=150), dict(tall=150, phase='peel')):
        Store(M.HOME).set(**kw); w.Z = 200; c, o = cli('bed', '100'); assert c == 1 and w.Z == 200 and 'bed 100 --empty' in o['error']; c, o = cli('bed', '100', '--empty'); assert c == 0 and w.Z == 100 and Store(M.HOME).d['tall'] == 0
    cli.conf(board=None); Store(M.HOME).set(tall=120, phase=''); assert cli('bed', '100')[0] == 1 and cli('bed', '110', '5', '--empty')[0] == 0 and w.Z == 110 and cli('bed', '100')[0] == 0 and cli('bed', '--empty')[0] == 1
def test_a_loose_tall_part_is_not_lifted_into_the_head(cli, monkeypatch):
    """The plate has gone out, a part of its print has stayed: the bed must not go up before somebody has looked."""
    w = cli.w; hears(w, monkeypatch); f = careful(w); cli('blanks', '3'); w.bed = 'dirty'; Store(M.HOME).set(tall=150); z = []; w.person = lambda a: f(a) if a['kind'] != 'bare' else z.append(w.Z) or False
    assert 'said no' in cli('exchange')[1]['error'] and z and min(z) >= 175 and Store(M.HOME).d['tall'] == 150 and cli('bed', '100')[0] == 1 and w.Z >= 175
def test_bed_waits_and_looks_for_its_marker(cli):
    w = cli.w; w.bed = None; t = w.t; assert cli('bed', '150', '300')[0] == 0 and w.t > t + 300; t = w.t; w.hook = lambda: w.t > t + 40 and w.v.update(stg_cur=0); c, o = cli('bed', '100', '60'); assert c == 1 and 'marker of the last move is gone' in o['error']
def test_a_long_pause_between_steps_in_which_somebody_moves_the_bed(cli, monkeypatch):
    """The marker does not change when somebody only moves the bed at the screen."""
    w = cli.w; hears(w, monkeypatch); f = careful(w); cli('blanks', '3'); n = []
    def jog(a):
        if a['kind'] == 'step': n.append(1); w.Z = {'"feed"': 185., '"out"': 200., '"hook"': 215., '"park"': 190.}.get(a['text'].split()[2].strip(':'), w.Z)
        return f(a)
    w.person = jog; c, o = cli('exchange', '--steps'); assert c == 0 and len(n) == 11 and w.bed == 'clean' and not bad(w), (o, w.log)
def test_a_change_step_by_step(cli, monkeypatch):
    w = cli.w; hears(w, monkeypatch); cli('blanks', '3'); n = []; f = careful(w); w.person = lambda a: (n.append((a['kind'], a['text'].split('"')[1] if a['kind'] == 'step' else '', w.t)), f(a))[1]; c, o = cli('exchange', '--steps')
    assert c == 0 and [y or x for x, y, t in n] == ['begin', 'clear', 'hook', 'hang', 'grip', 'out', 'show', 'bare', 'low', 'feed', 'lay', 'park', 'up', 'clean'] and w.bed == 'clean' and not bad(w)
    w.person = lambda a: a['kind'] != 'step' or '"out"' not in a['text']; cli('blanks', '3'); w.bed = 'dirty'; w.sleep(1); x = w.x; c, o = cli('exchange', '--steps'); assert c == 1 and 'said no' in o['error'] and 'at the step "out"' in o['error'] and w.rail == 1 and not bad(w)
def test_switches(cli):
    c, o = cli('switches'); assert c == 0 and o['park']['on'] and not o['in']['on']; w = cli.w; t = w.t; w.hook = lambda: w.t > t + 1 and w.force.update(left=w.t < t + 2); c, o = cli('switches', '4'); assert c == 0 and 'left pressed' in cli.all and 'left open' in cli.all
def test_run_from_the_first_word_to_the_last(cli, tmp_path):
    w = cli.w; cli('blanks', '9'); cli('add', file3mf(tmp_path / 'a.gcode.3mf'), file3mf(tmp_path / 'b.gcode.3mf')); S = M.Store
    class Q(S):
        def __init__(s, f): super().__init__(f); w.store = s
    M.Store = Q
    try: c, o = cli('run')
    finally: M.Store = S
    assert c == 0 and o == dict(stopped=DONE) and len(w.started) == 2 and w.rail == 1 and 'ok ' in cli.all and w.args[0] == ('127.0.0.1', 'x', CODE, False, [0], 'cache', 'ffmpeg')
def test_trial_only_without_a_board(cli, tmp_path):
    f = file3mf(tmp_path / 'a.gcode.3mf'); assert 'no "board"' in cli('trial', f)[1]['error']; cli.conf(board=None); w = cli.w; w.start = lambda n, e, j: (w.started.append(j), setattr(w, 'job', j), setattr(w, 't0', w.t)); c, o = cli('trial', f); assert c == 0 and w.started == [o['printed']]
def test_a_trial_that_begins_late(cli, monkeypatch, tmp_path):
    """Astra, review 2: "no" six seconds after the order, the print begins after 78 s. In between somebody was told that nothing runs, and took the plate."""
    f = file3mf(tmp_path / 'a.gcode.3mf'); cli.conf(board=None); w = cli.w; hears(w, monkeypatch); q = Store(M.HOME)
    w.start = lambda n, e, j: (w.started.append(j), w.late.extend([(w.t + 6, q.refuse), (w.t + 78, lambda: (setattr(w, 'job', j), setattr(w, 't0', w.t)))]))
    c, o = cli('trial', f); n = w.started[0]; assert c == 1 and 'said no' in o['error'] and o['now'].startswith('HANDS OFF, the plate stays') and 'plug' in o['now'] and Store(M.HOME).d['pending'] == n
    z = w.Z; cli.conf()
    for x in (('bed', '100'), ('bed', '100', '--empty'), ('exchange',), ('run',), ('run', '--clean'), ('ladder', 'in', '--alone')): c, o = cli(*x); assert (c == 1 or x[0] == 'run') and 'nobody has seen it begin' in (o.get('stopped') or o['error']) and o.get('now', 'HANDS OFF').startswith('HANDS OFF'), (x, o)
    cli.conf(board=None); assert 'HANDS OFF' in cli('trial', f)[1]['error'] and w.Z == z and not w.sent and len(w.started) == 1 and w.t < 60; w.sleep(90)
    assert w.v['gcode_state'] == 'RUNNING' and plates(w) == ['clean'] and 'busy' in cli('bed', '100')[1]['error'] and Store(M.HOME).d['pending'] == ''; w.sleep(400); assert cli('bed', '150')[0] == 0
def test_only_a_printer_that_was_switched_off_takes_a_start_back(cli, monkeypatch, tmp_path):
    w = cli.w; hears(w, monkeypatch); w.person = careful(w); cli('blanks', '3'); cli('add', file3mf(tmp_path / 'a.gcode.3mf'), file3mf(tmp_path / 'b.gcode.3mf')); w.fault['never'] = 1; t = w.t
    o = cli('run')[1]; assert 'did not start' in o['stopped'] and o['now'].startswith('HANDS OFF, the plate stays'); assert 'nobody has seen it begin' in cli('remove', '1')[1]['error'] and 'did not start' in cli('run')[1]['stopped'] and w.t > t + 480 and len(w.started) == 1 and Store(M.HOME).d['jobs'][0]['status'] == 'printing'
    c, o = cli('off'); assert c == 1 and 'still knows' in o['error'] and Store(M.HOME).d['pending']; assert cli('off', 'x')[0] == 1; w.v.update(gcode_state='IDLE', subtask_name='', home_flag=3); w.mark = 0; w.fault['never'] = None
    assert cli('off')[0] == 0 and Store(M.HOME).d['pending'] == '' and Store(M.HOME).d['jobs'][0]['status'] == 'failed' and 'not homed' in cli('bed', '100')[1]['error']; w.v['home_flag'] = 7; c, o = cli('run', '--clean'); assert o == dict(stopped=DONE) and len(w.started) == 2 and plates(w) == ['clean'] and not bad(w)
    Store(M.HOME).set(pending='x'); assert 'nobody has seen' in cli('bed', '100')[1]['error'] and cli('off', '--sure')[0] == 0 and cli('bed', '100')[0] == 0
OPEN = 'nobody has seen its end'
def slow(w, d):
    """The printer carries out moves of the bed only d seconds after it has accepted them."""
    g = w.gcode; w.gcode = lambda t: w.late.append((w.t + d, lambda: g(t))) if 'G1 ' in t else g(t); return g
def test_a_move_of_the_bed_that_comes_after_everybody_has_given_up(cli, monkeypatch, tmp_path):
    """Astra, review 3: accepted, the program gave up after 90 s and said "wait a minute", and at 155 s the bed went to 245 with somebody at the machine."""
    w = cli.w; hears(w, monkeypatch); cli('blanks', '3'); cli('add', file3mf(tmp_path / 'a.gcode.3mf')); g = slow(w, 320); z = w.Z; t = w.t; c, o = cli('bed', '245')
    assert c == 1 and 'did not report the end' in o['error'] and o['now'].startswith('HANDS OFF. A move of the bed') and Store(M.HOME).d['move'] and w.Z == z; w.gcode = g
    for x in (('bed', '100'), ('exchange',), ('run',), ('ladder', 'in', '--alone'), ('still',)):
        if x[0] in ('run', 'still') and w.t > t + 200: continue
        c, o = cli(*x); assert OPEN in (o.get('stopped') or o['error']) and o.get('now', 'HANDS OFF').startswith('HANDS OFF') and w.Z == z and not w.sent, (x, o)
    w.sleep(max(0, t + 300 - w.t)); c, o = cli('still'); assert c == 0 and w.Z == 245 and Store(M.HOME).d['move'] == 0 and o['now'].startswith('AT REST') and 'HANDS OFF. Waiting' in cli.all, o
    assert cli('bed', '100')[0] == 0 and w.Z == 100
def test_a_program_that_ends_while_the_bed_moves(cli, monkeypatch):
    """Ctrl+C, or a dead computer: the order stays written down and only its own end settles it."""
    w = cli.w; hears(w, monkeypatch); g = w.gcode; w.gcode = lambda t: (g(t), 'G1 ' in t and (_ for _ in ()).throw(KeyboardInterrupt))[0]; c, o = cli('bed', '200'); assert o['now'].startswith('HANDS OFF. A move of the bed') and Store(M.HOME).d['move']
    w.gcode = g; w.fault['silent'] = 1; c, o = cli('still'); assert c == 1 and o['now'].startswith('HANDS OFF') and Store(M.HOME).d['move']; w.fault['silent'] = None; c, o = cli('still'); assert c == 0 and w.Z == 200 and not Store(M.HOME).d['move']
def test_a_move_that_is_lost_is_taken_back_by_the_plug_only(cli, monkeypatch):
    w = cli.w; hears(w, monkeypatch); w.fault['deaf'] = 1; cli('bed', '200'); assert not Store(M.HOME).d['move']      # it did not even get past the empty order: nothing has been sent
    w.fault['deaf'] = None; g = w.gcode; w.gcode = lambda t: None if 'G1 ' in t else g(t); assert cli('bed', '200')[0] == 1 and Store(M.HOME).d['move']; w.gcode = g; w.sleep(1000)
    assert OPEN in cli('still')[1]['error'] and 'still knows' in cli('off')[1]['error']; w.v.update(gcode_state='IDLE', subtask_name='', home_flag=3); assert cli('off')[0] == 0 and not Store(M.HOME).d['move'] and cli('still')[0] == 0
def test_a_move_that_the_printer_refuses_leaves_nothing_open(cli, monkeypatch):
    w = cli.w; hears(w, monkeypatch); g = w.gcode
    def no(t):
        if 'G1 ' in t: raise Halt('the printer refused: x')
        g(t)
    w.gcode = no; assert 'refused' in cli('bed', '200')[1]['error'] and not Store(M.HOME).d['move'] and cli('still')[0] == 0
def test_a_start_that_nobody_has_seen_and_a_printer_that_says_nothing(cli, monkeypatch, tmp_path):
    """Astra, review 3: without an answer the advice was "look at its screen". That screen says idle just as well before a late start."""
    f = file3mf(tmp_path / 'a.gcode.3mf'); cli.conf(board=None); w = cli.w; hears(w, monkeypatch); w.start = lambda n, e, j: (w.started.append(j), w.fault.update(silent=1)); monkeypatch.setattr(cli.real, 'PATIENCE', 300.)
    c, o = cli('trial', f)
    assert c == 1 and o['now'].startswith('HANDS OFF, the plate stays') and 'does not answer' in o['now'] and 'plug' in o['now'] and 'Look at its screen' not in o['now']
def test_a_trial_wants_the_printer_homed(cli, tmp_path):
    """Found by a reviewer: "off" believes that the printer was switched off because it is not homed. So no start may be ordered at one that is not."""
    f = file3mf(tmp_path / 'a.gcode.3mf'); cli.conf(board=None); w = cli.w; w.v['home_flag'] = 3; assert 'not homed' in cli('trial', f)[1]['error'] and not w.started and not Store(M.HOME).d['pending']
def test_settings_that_help(cli, monkeypatch):
    p = M.HOME + '/config.json'; cli.conf(heights=None); assert '"heights" are missing' in cli('run')[1]['error']; cli.conf(heights=dict(C['heights'], lay=100)); assert 'hold, then clear' in cli('run')[1]['error']; cli.conf(board=None); assert "missing in config.json: 'board'" in cli('run')[1]['error']; cli.conf(code=None); assert "'code'" in cli('run')[1]['error']
    cli.conf(eyes='nobody'); assert '"eyes"' in cli('run')[1]['error']; open(p, 'w', encoding='utf-8-sig').write(json.dumps(C)); assert cli('switches')[0] == 0; open(p, 'w').write('{"printer": "1",}'); assert 'commas' in cli('switches')[1]['error']; os.remove(p); assert 'settings missing' in cli('switches')[1]['error']
    L = M.limits; assert L(dict(max_height=140))['z'] == 140 and L({})['z'] == 160 and L(dict(max_grams=300))['grams'] == 300 and L({})['grams'] == 500 and L({})['slots'] == 0 and L(dict(ams=True, slots=[2, 0]))['slots'] == 2 and L(dict(ams=False, slots=[2, 0]))['slots'] == 0 and L(dict(heights=dict(C['heights'], file=171)))['file'] == 171
    e = json.load(open(H + '/../config_example.json')); assert L(e) == G.LIMITS and set(e['heights']) == set(M.Z) and M.heights(e['heights']) == M.Z
def test_the_code_is_in_no_answer_and_no_message(cli, monkeypatch):
    """Whatever goes wrong: the errors of libraries like to tell all they know."""
    w = cli.w
    for e in (OSError('rtsps://bblp:%s@x' % CODE), Halt('login %s refused' % CODE), ValueError(CODE)):
        w.connect = lambda e=e: (_ for _ in ()).throw(e); c, o = cli('run'); assert c == 1 and '***' in o['error']
    monkeypatch.setenv('BAMBU_ACCESS_CODE', 'FromOutside'); w.connect = lambda: (_ for _ in ()).throw(OSError('FromOutside')); assert '***' in cli('bed', '100')[1]['error'] and w.args[-1][2] == 'FromOutside'
def test_photo(cli, monkeypatch):
    w = cli.w; cli.conf(eyes='astra'); n = []; w.photo = lambda: (n.append(1), b'\xff\xd8%d' % len(n))[1]; monkeypatch.setattr(M, 'eyes', lambda *a: lambda k, p: (k == 'clean', open(p, 'rb').read().decode('latin1'))); c, o = cli('photo'); assert c == 0 and open(o['picture'], 'rb').read() == b'\xff\xd82' and re.fullmatch(r'\d\d:\d\d:\d\d', o['asked'])
    c, o = cli('photo', 'ask'); assert o['clean']['yes'] is True and o['bare']['yes'] is False and 'photos' in o['picture'] and len(n) == 4; assert cli('photo', 'keep')[0] == 1; k = cli('photo', 'keep', 'bare')[1]; assert 'completely bare' in k['look'] and k['picture'].endswith('example_bare.jpg') and os.path.isfile(k['picture']) and set(k) == {'picture', 'look', 'asked', 'came'}; del n[4:]; assert cli('photo', 'ask', o['picture'])[1]['clean']['why'] == o['clean']['why'] and len(n) == 4 and cli('photo', 'ask', 'none.jpg')[0] == 1
    w.photo = lambda: (_ for _ in ()).throw(OSError('dark')); c, o = cli('photo'); assert c == 1 and 'no picture' in o['error'] and 'dark' in cli.all
def test_two_programs_at_once(tmp_path):
    """Two real processes. The second one moves nothing; when the first has ended, however that was, the lock is free."""
    e = dict(os.environ, X1CQUEUE_HOME=str(tmp_path)); json.dump(dict(C, board=None), open(tmp_path / 'config.json', 'w')); cwd = H + '/..'
    a = subprocess.Popen([sys.executable, '-c', 'import x1cqueue.__main__ as M, time\nwith M.Lock(): print("in", flush=True); time.sleep(60)'], cwd=cwd, env=e, stdout=subprocess.PIPE, text=True); assert a.stdout.readline() == 'in\n'
    go = lambda *w: json.loads(subprocess.run([sys.executable, '-m', 'x1cqueue', *w], cwd=cwd, env=e, capture_output=True).stdout.decode('utf8'))
    try: assert 'already active' in go('run')['error'] and 'already active' in go('bed', '100')['error'] and go('rail', '1') == dict(rail=1)
    finally:
        import signal
        if os.name == 'nt': subprocess.run(['taskkill', '/T', '/F', '/PID', str(a.pid)], capture_output=True)      # the python of a venv starts another one
        else: os.kill(a.pid, signal.SIGKILL)
        a.wait()
    assert "'board'" in go('run')['error'] and go('check', 'gold\u2011coloured \u6728.gcode.3mf')
def test_ok_and_no_from_another_window(cli, monkeypatch):
    q = Store(M.HOME); q.set(ask=dict(id='4827', kind='clean', text='?')); monkeypatch.setattr(M.time, 'sleep', lambda d: q.answered('4827') and q.set(ask=None)); assert cli('ok', '4827') == (0, dict(question='?', answer='ok'))
    q.set(ask=dict(id='4827', kind='clean', text='?')); monkeypatch.setattr(M.time, 'sleep', lambda d: q.answered('4827') and q.set(ask=dict(id='5513', kind='clean', text='?'))); assert 'ok 5513' in cli('ok')[1]['next']
    q.set(ask=dict(id='4827', kind='clean', text='?')); monkeypatch.setattr(M.time, 'sleep', lambda d: None); assert 'still going on' in cli('ok', '4827')[1]['error']
    with M.Lock(): monkeypatch.setattr(M.time, 'sleep', lambda d: q.calm()); assert 'taken in' in cli('no')[1]['no']; monkeypatch.setattr(M.time, 'sleep', lambda d: None); assert 'pull the plugs' in cli('no')[1]['no'] and q.refused() and q.calm()
def test_a_job_and_a_no_at_the_very_last_moment(cli, monkeypatch, tmp_path):
    f = file3mf(tmp_path / 'a.gcode.3mf'); n = []
    def run(s, clean): n.append((clean, len(s.q.d['jobs']))); len(n) == 1 and Store(M.HOME).add(f, G.LIMITS); len(n) == 3 and (Store(M.HOME).add(f, G.LIMITS), s.q.refuse()); return DONE
    monkeypatch.setattr(cli.real, 'run', run); assert cli('run', '--clean')[0] == 0 and n == [(True, 0), (False, 1)]; assert 'said no' in cli('run')[1]['stopped'] and len(n) == 3 and Store(M.HOME).new() and not Store(M.HOME).refused()
def test_a_window_that_takes_no_text_does_not_hold_the_program(monkeypatch):
    free = threading.Event(); got = []; monkeypatch.setattr('builtins.print', lambda m, **k: (free.wait(3), got.append(json.loads(m)['log']))); l = M.Log(); t = time.monotonic(); [l('message %d' % i) for i in range(5)]; assert time.monotonic() - t < 1 and not got; free.set(); l.close(); assert len(got) == 5

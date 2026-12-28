"""Looks at a sliced .gcode.3mf and decides whether its print can be changed automatically. The file is printed exactly as the slicer
wrote it: the plate change is not in it, the queue sends that separately.

The start code must be the printer maker's own, line for line (folder "profiles"), the end code the maker's or ours (gcode/end_x1c_lite.gcode). Only what
the maker left open may differ, and heights and places in it are checked. And the bed's way is followed through the whole file: in front of the printer
hang the pawls, and a bed that comes down to them with a finished plate would leave it there."""
import functools, hashlib, io, math, os, re, shutil, zipfile, zlib
from . import Halt
LIMITS = dict(x=(10., 246.), y=(5., 250.), z=160., grams=500., bed=80., file=173., hold=100., slots=0)   # file: the deepest place for the bed (Z_FILE), hold: where it stands when a print starts (Z_HOLD). slots: places of the AMS that are set, 0: one filament on the outer holder
TYPES = ('PLA', 'PETG', 'TPU')                # the door stands open: nothing that needs a warm chamber
REACH = dict(X=(-1., 257.), Y=(-4., 266.), Z=(-.1, 250.))      # no move of the print itself may go beyond this. Bambu's own filament change uses Y-3 (cutter) and Y265 (chute)
HERE = os.path.dirname(os.path.abspath(__file__)); PROFILES = os.path.join(HERE, 'profiles'); OUR_END = os.path.join(HERE, '..', '..', 'gcode', 'end_x1c_lite.gcode')
AREA = 2.4053   # mm2 of 1.75 mm filament
NUM = r'-?\d*\.?\d+'
_w = re.compile('([XYZEIJ])(%s)' % NUM)

def read_plate(path):
    """(name of the plate's G-code inside the file, its text). path: a file name, or an open file."""
    try:
        with zipfile.ZipFile(path) as z:
            n = [x for x in z.namelist() if re.fullmatch(r'Metadata/plate_\d+\.gcode', x)]
            if len(n) != 1: raise ValueError('expected exactly one sliced plate in the file, found %d' % len(n))
            return n[0], z.read(n[0]).decode('utf8')
    except (zipfile.BadZipFile, zlib.error, EOFError, RuntimeError) as e: raise ValueError('not a sliced .gcode.3mf file, or a damaged one (%s)' % e)

# ---- the maker's start and end code
def bare(text):
    """Only the commands: without comments, blank lines and the slicer's progress reports."""
    L = (' '.join(l.split(';', 1)[0].split()) for l in text.splitlines()); return [l for l in L if l and not re.match(r'M73 [PR]', l)]
def _line(l):
    """One line of a template: (regular expression, what has to be checked in it). Where the maker's file says {...} or [...], the slicer
    has put a number or a word. A height is checked against the print, a place against the plate."""
    out = ''; at = 0; check = []; l = ' '.join(l.split())
    for m in re.finditer(r'\{[^{}]*\}|\[\w+\]', l):
        out += re.escape(l[at:m.start()]); at = m.end(); z = re.search(r'max_layer_z\s*([+-])\s*([\d.]+)', m[0])
        if z: out += '(%s)' % NUM; check.append(float(z[1] + z[2]))
        elif l[m.start() - 1] in 'XYIJ': out += '(%s)' % NUM; check.append(None)
        else: out += r'[\w.+-]+'
    return re.compile(out + re.escape(l[at:])), check
def template(text):
    """A list. A line is (regular expression, checks), a choice is (condition, lines if it is true, lines if not)."""
    here = [[]]; choice = []
    for l in text.splitlines():
        l = l.split(';', 1)[0].strip()
        if l.startswith('{if'): c = (l[3:-1].strip(), [], []); here[-1].append(c); choice.append(c); here.append(c[1])
        elif l == '{else}': here[-1] = choice[-1][2]
        elif l == '{endif}': here.pop(); choice.pop()
        elif l: here[-1].append(_line(l))
    return here[0]
def _fit(T, L, i, h, far):
    """Yields every place in L that can be reached by reading the template T from line i on. h = height of the print, None: heights are not
    looked at. far[0]: the line at which the best attempt failed."""
    for n, a in enumerate(T):
        if len(a) == 3:
            c = re.fullmatch(r'\(max_layer_z \+ ([\d.]+)\) < ([\d.]+)', a[0]); d = h + float(c[1]) - float(c[2]) if c and h is not None else 0.
            for way in ([a[1]] if d < -.06 else [a[2]] if d > .06 else [a[1], a[2]]):
                for j in _fit(way, L, i, h, far): yield from _fit(T[n + 1:], L, j, h, far)
            return
        m = a[0].fullmatch(L[i]) if i < len(L) else None
        if not m or any(not -5 <= float(v) <= 261 if k is None else h is not None and abs(float(v) - h - k) > .06 for v, k in zip(m.groups(), a[1])): far[0] = max(far[0], i); return
        i += 1
    yield i
@functools.lru_cache
def profiles(*folders):
    """{name: (start template, [its own end template, ours])}"""
    def load(*p):
        with open(os.path.join(*p), encoding='utf8') as f: return template(f.read())
    return {p[:-12]: (load(d, p), [load(d, p[:-12] + '.end.gcode'), load(OUR_END)]) for d in (PROFILES,) + folders if os.path.isdir(d) for p in sorted(os.listdir(d)) if p.endswith('.start.gcode')}
def split(text, known):
    """(all commands, a function that finds the start and the end code for a height). Raises ValueError if the start code is unknown."""
    L = bare(text); a = next((i for i, l in enumerate(L) if not re.match(r'M20[1345]\b|M106 (P2 )?S0$', l)), 0); far = [a]; fits = []
    for name, (start, E) in known.items():
        b = next(_fit(start, L, a, None, far), None)
        if b is not None: fits += [(name, b, end) for end in E]
    if not fits: raise ValueError('unknown start code: line "%s" is not in the official X1 Carbon 0.4 profile (control/README.md, "New profile")' % L[min(far[0], len(L) - 1)] if L else 'the file has no commands')
    def ends(h=None):
        """(profile, line after the start code, line at which the end code begins, ''), or ('', 0, 0, the line that does not fit)."""
        best = (0, len(L) - 1)
        for name, b, end in fits:
            size = len(end) + sum(max(len(c[1]), len(c[2])) for c in end if len(c) == 3)
            for i in range(len(L) - 1, max(b, len(L) - size - 5), -1):
                far = [i]
                if len(L) in _fit(end, L, i, h, far): return name, b, i, ''
                best = max(best, (far[0] - i, far[0]))
        return '', 0, 0, L[min(best[1], len(L) - 1)]
    return L, ends

# ---- the bed's way through the whole file, start and end code included
def way(L, z):
    """(deepest place of the bed, last one), if it stands at z when the file begins. Raises ValueError for anything that hides where it is."""
    deep = z; absolute = True
    for line in L:
        c = line.split()[0]
        if c in ('G90', 'G91'): absolute = c == 'G90'
        elif c == 'G92' and not re.fullmatch('G92 E%s' % NUM, line): raise ValueError('unexpected change of the coordinates: ' + line)
        elif c == 'G28' and (line == c or 'Z' in line) or c == 'G29': z = 0.
        elif c in ('G0', 'G1', 'G2', 'G3', 'G380'):
            for v in re.findall('Z(%s)' % NUM, line):
                if c == 'G380' and absolute: raise ValueError('a move that cannot be followed: ' + line)
                z = float(v) if absolute else z + (max(0., float(v)) if c == 'G380' else float(v))      # G380 ends at a touch: on its way up, it may have ended at once
        deep = max(deep, z)
    return round(deep, 2), round(z, 2)

# ---- the print itself
ALLOWED = set('G0 G1 G2 G3 G4 G17 G21 G90 G91 G92 M73 M82 M83 M104 M106 M107 M109 M140 M190 M142 M201 M203 M204 M205 M220 M221 M400 M412 M620 M620.1 M620.3 M620.10 M620.11 '
  'M621 M622 M622.1 M623 M624 M625 M628 M629 M900 M971 M975 M976 M981 M983 M991 M1002 M1003 M1004'.split())      # what Bambu's profile and the slicers write between start and end
_move = re.compile('G[0-3]( [XYZEFIJP]%s)+' % NUM)
def measure(L, dens=1.27):
    """Outline, height and weight of what is printed, from the moves that extrude. Raises ValueError for anything that could move the machine
    in another way than a print does, and for everything that cannot be followed."""
    pos = dict(X=None, Y=None, Z=None, E=0.); absE = False; absP = True; lo = [1e9, 1e9]; hi = [-1e9, -1e9]; top = 0.; mm = 0.
    for line in L:
        c = line.split()[0]
        if c not in ALLOWED and not re.fullmatch(r'T(\d|1[0-5]|1000)', c): raise ValueError('unexpected command in the middle of the print: %s' % line)
        if c in ('M82', 'M83'): absE = c == 'M82'
        elif c in ('G90', 'G91'): absP = c == 'G90'
        elif c == 'G92':
            if not re.fullmatch('G92 E%s' % NUM, line): raise ValueError('unexpected change of the coordinates: ' + line)
            pos['E'] = float(line[5:])
        elif c in ('G0', 'G1', 'G2', 'G3'):
            if not _move.fullmatch(line): raise ValueError('a move that cannot be followed: %s' % line)
            w = {k: float(v) for k, v in _w.findall(line)}; old = dict(pos)
            for k in 'XYZ':
                if k in w:
                    if not absP and pos[k] is None: raise ValueError('a move that cannot be followed: %s' % line)
                    pos[k] = w[k] if absP else pos[k] + w[k]
            de = 0.
            if 'E' in w: de = w['E'] - pos['E'] if absE else w['E']; pos['E'] += de
            arc = c in ('G2', 'G3'); goes = arc or any(old[k] != pos[k] for k in 'XY')
            if goes and (arc or de > 0) and None in [old['X'], old['Y'], pos['X'], pos['Y'], pos['Z']]: raise ValueError('a move that cannot be followed: %s' % line)
            P = [(old['X'], old['Y']), (pos['X'], pos['Y'])]
            if arc:
                cx, cy = old['X'] + w.get('I', 0.), old['Y'] + w.get('J', 0.); r = math.hypot(w.get('I', 0.), w.get('J', 0.)); a0 = math.atan2(old['Y'] - cy, old['X'] - cx); a1 = math.atan2(pos['Y'] - cy, pos['X'] - cx)
                s = (a0 - a1 if c == 'G2' else a1 - a0) % (2 * math.pi) or 2 * math.pi; n = max(2, int(s / .1))
                P += [(cx + r * math.cos(a0 + (-1 if c == 'G2' else 1) * s * i / n), cy + r * math.sin(a0 + (-1 if c == 'G2' else 1) * s * i / n)) for i in range(n + 1)]
            for k, V in (('X', [p[0] for p in P[1:]]), ('Y', [p[1] for p in P[1:]]), ('Z', [pos['Z']])):
                if any(v is not None and not REACH[k][0] <= v <= REACH[k][1] for v in V): raise ValueError('a move leaves the plate: %s' % line)
            if de > 0 and goes:
                mm += de; top = max(top, pos['Z'])
                for x, y in P: lo = [min(lo[0], x), min(lo[1], y)]; hi = [max(hi[0], x), max(hi[1], y)]
    if mm <= 0: raise ValueError('nothing is printed in this file')
    return dict(x=[round(lo[0], 3), round(hi[0], 3)], y=[round(lo[1], 3), round(hi[1], 3)], height=round(top, 3), grams=round(mm * AREA * dens / 1000, 1))

def over(m, limits=LIMITS):
    """Reasons why a print with these measures cannot be changed automatically. Asked when it is added and again before it starts."""
    p = []
    for k in 'xy':
        if m[k][0] < limits[k][0] or m[k][1] > limits[k][1]: p.append('print reaches %s %.2f to %.2f, allowed %g to %g' % (k.upper(), *m[k], *limits[k]))
    if m['height'] > limits['z']: p.append('print is %.2f mm high, allowed %g' % (m['height'], limits['z']))
    if m['grams'] > limits['grams']: p.append('print weighs %.0f g, allowed %g' % (m['grams'], limits['grams']))
    n = limits['slots']; t = m['tools']
    if not n and len(t) > 1: p.append('print needs %d filaments, and no AMS is set ("ams", "slots" in config.json)' % len(t))
    if n and t[-1] >= n: p.append('print needs filament %d of the file, but "slots" in config.json names only %d' % (t[-1] + 1, n))
    if m['bed'] > limits['bed']: p.append('bed is heated to %g C, allowed %g' % (m['bed'], limits['bed']))
    if m['hold'] != limits['hold']: p.append('the bed\'s place at the start of a print has changed in config.json. Add the file again')
    if m['deep'] > limits['file'] and m['height'] <= limits['z']: p.append('the bed would go down to Z%g, allowed %g. Give the slicer our end code: gcode/end_x1c_lite.gcode as "Machine end G-code"' % (m['deep'], limits['file']))
    return p

def problems(text, limits=LIMITS, folder=''):
    """(what is printed, list of reasons why not). Raises ValueError for files that cannot be understood. folder: more start and end codes."""
    p = []; L, ends = split(text, profiles(folder)); said = lambda k: (re.findall(r'^; ?%s *[:=] *(.*?) *$' % k, text, re.M) or [''])[-1]
    dens = max([float(v) for v in re.findall(r'\d+(?:\.\d+)?', said('filament_density'))] or [1.27])      # of several filaments the heaviest
    if said('printer_model') != 'Bambu Lab X1 Carbon' or set(said('nozzle_diameter').split(',')) != {'0.4'}: p.append('not sliced for the X1 Carbon with 0.4 mm nozzle (printer_model: %s, nozzle_diameter: %s)' % (said('printer_model') or 'missing', said('nozzle_diameter') or 'missing'))
    if said('print_sequence') != 'by layer': p.append('print sequence is "%s", allowed is only "by layer"' % (said('print_sequence') or 'missing'))
    _, b, e, odd = ends()
    if odd: raise ValueError('unknown end code: line "%s" is neither in the official X1 Carbon profile nor in gcode/end_x1c_lite.gcode' % odd)
    m = measure(L[b:e], dens); name, *_, odd = ends(m['height'])
    if odd: raise ValueError('the end code does not fit a print %.2f mm high: line "%s"' % (m['height'], odd))
    deep, rest = way(L, limits['hold']); tools = sorted({int(l[1:]) for l in L if re.fullmatch(r'T\d{1,2}', l)}); F = [x.strip(' "') for x in said('filament_type').split(';')]
    for t in {F[t] if t < len(F) else '' for t in tools} - set(TYPES): p.append('material "%s", allowed: %s' % (t or 'missing', ', '.join(TYPES)))
    m = dict(m, profile=name, tools=tools, bed=max([float(t) for l in L for t in re.findall(r'^M1[49]0\b.*\bS([\d.]+)', l)] or [0.]), deep=deep, rest=rest, hold=limits['hold']); return m, p + over(m, limits)

def take(src, dst, limits=LIMITS, folder=''):
    """Copies a file into the queue's folder and checks the copy. Returns what is printed and the copy's checksum."""
    tmp = dst + '.part'; shutil.copyfile(src, tmp)
    try:
        with open(tmp, 'rb') as f: raw = f.read()
        m, p = problems(read_plate(io.BytesIO(raw))[1], limits, folder)
        if p: raise ValueError('; '.join(p))
        os.replace(tmp, dst); return m, hashlib.sha256(raw).hexdigest()
    finally:
        if os.path.exists(tmp): os.remove(tmp)

def snapshot(path, digest):
    """The queued copy, read once: (name of the plate's G-code inside, all its bytes). So what was checked is what is sent."""
    try:
        with open(path, 'rb') as f: raw = f.read()
    except OSError as e: raise Halt('the file %s cannot be read: %s' % (path, e))
    if hashlib.sha256(raw).hexdigest() != digest: raise Halt('the file %s was changed after it was checked' % path)
    return read_plate(io.BytesIO(raw))[0], raw

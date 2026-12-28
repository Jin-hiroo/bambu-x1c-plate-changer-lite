"""A made-up MQTT server with encryption, as small as the printer's own: one client, only what paho-mqtt needs. It stands in for the printer's
status and orders, so that the real library is tested and not our idea of it."""
import json, os, socket, ssl, struct, tempfile, threading
from card import PEM
def text(b): return struct.pack('>H', len(b)) + b
class Broker:
    def __init__(s, serial='S', code='c'):
        s.serial = serial; s.code = code; s.orders = []; s.logins = []; s.c = None; s.open = True; s.mute = False; s.v = dict(gcode_state='FINISH', subtask_name='old', stg_cur=255, print_error=0, home_flag=7, bed_temper=25)
        s.h = socket.create_server(('127.0.0.1', 0)); s.port = s.h.getsockname()[1]; s.ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, 'made-up.pem'); open(p, 'w').write(PEM); s.ctx.load_cert_chain(p)
        threading.Thread(target=s._accept, daemon=True).start()
    def _accept(s):
        while True:
            try: c, _ = s.h.accept()
            except OSError: return
            if not s.open: c.close(); continue
            try: s.c = s.ctx.wrap_socket(c, server_side=True); s._serve(s.c)
            except (OSError, struct.error, IndexError): pass
    def cut(s, back):
        """The connection ends without a word. back: a new one is accepted."""
        s.open = back
        try: s.c.shutdown(socket.SHUT_RDWR); s.c.close()
        except OSError: pass
    def _get(s, c, n):
        b = b''
        while len(b) < n:
            x = c.recv(n - len(b))
            if not x: raise OSError('gone')
            b += x
        return b
    def _serve(s, c):
        while True:
            k = s._get(c, 1)[0]; n = i = 0
            while True:
                b = s._get(c, 1)[0]; n |= (b & 127) << i; i += 7
                if b < 128: break
            d = s._get(c, n); t = k >> 4
            if t == 1:
                at = 10; f = []
                while at < len(d): l = struct.unpack('>H', d[at:at + 2])[0]; f.append(d[at + 2:at + 2 + l].decode()); at += 2 + l
                s.logins.append(f[1:]); c.sendall(bytes([0x20, 2, 0, 0 if f[1:] == ['bblp', s.code] else 5]))
            elif t == 8: c.sendall(bytes([0x90, 3]) + d[:2] + b'\0')
            elif t == 12: c.sendall(b'\xd0\0')
            elif t == 14: return
            elif t == 3: l = struct.unpack('>H', d[:2])[0]; assert d[2:2 + l].decode() == 'device/%s/request' % s.serial; s._order(json.loads(d[2 + l:]))
    def say(s, d):
        b = text(('device/%s/report' % s.serial).encode()) + json.dumps(dict(print=d)).encode(); n = len(b); h = b''
        while True:
            h += bytes([n & 127 | (128 if n > 127 else 0)]); n >>= 7
            if not n: break
        s.c.sendall(b'\x30' + h + b)
    def _order(s, d):
        """Answers as the printer is reported to: a complete status when asked, a result for every order, the marker when the moves are over. mute: True, or only "answer" or "marker"."""
        if 'pushing' in d: s.say(s.v); return
        if 'print' not in d: return                                   # the chamber light
        p = d['print']; s.orders.append(p)
        if s.mute is True: return
        if s.mute != 'answer': s.say(dict(sequence_id=p['sequence_id'], command=p['command'], result='success'))
        for l in p.get('param', '').splitlines():
            if l.startswith('M1002') and s.mute != 'marker': s.v['stg_cur'] = int(l.split(':')[1]); s.say(dict(stg_cur=s.v['stg_cur']))

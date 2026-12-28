"""A made-up file service like the printer's (FTPS, encrypted from the first byte), for the test of the upload. How it ends a transfer can be
chosen: programs that serve many Bambu printers report that the real one often does not end it politely."""
import os, socket, ssl, tempfile, threading, time
PEM = '''This key belongs to nobody. It was made for this test only and protects nothing.
-----BEGIN PRIVATE KEY-----
MIGHAgEAMBMGByqGSM49AgEGCCqGSM49AwEHBG0wawIBAQQg/0xjoFLnH6TyM+0k
odb79kAoW57OScf48V0EvUIhbemhRANCAAQ4ycHPYzxTWvUXGUSiGitG9vDXjuNJ
5HppzRYiAvVyftsodxqZ0WSH9MWQfrNjB1y30S9DwMmk9J+G8ybsESQL
-----END PRIVATE KEY-----
-----BEGIN CERTIFICATE-----
MIIBjDCCATGgAwIBAgIUa+VLUDL1diz2DrLkKZYpOKDzoQ0wCgYIKoZIzj0EAwIw
GjEYMBYGA1UEAwwPbWFkZS11cCBwcmludGVyMCAXDTI2MTIyMzE1NDkwOVoYDzIx
MjYxMTI5MTU0OTA5WjAaMRgwFgYDVQQDDA9tYWRlLXVwIHByaW50ZXIwWTATBgcq
hkjOPQIBBggqhkjOPQMBBwNCAAQ4ycHPYzxTWvUXGUSiGitG9vDXjuNJ5HppzRYi
AvVyftsodxqZ0WSH9MWQfrNjB1y30S9DwMmk9J+G8ybsESQLo1MwUTAdBgNVHQ4E
FgQUOsLf+Ir+YneDEL7P/firmkbwLW0wHwYDVR0jBBgwFoAUOsLf+Ir+YneDEL7P
/firmkbwLW0wDwYDVR0TAQH/BAUwAwEB/zAKBggqhkjOPQQDAgNJADBGAiEApijC
KNbiWgw3XanxUIC6QvCXwKfLN779nKy5zfGf1VcCIQC+appWa678sQ46vg/g4fQe
CsEeaxt3qIbTN0bi+aOzHg==
-----END CERTIFICATE-----
'''
class Card:
    """end: polite, closes (no good-bye), silent (never answers), 426 (says that it failed, although all has arrived), slow (still writing for
    a while), missing (says "no such file" while it is still writing), nosize (does not know the question for the size), plain (cannot encrypt the
    file's own connection), noprot (says so at once), short (loses the rest), refuses"""
    def __init__(s, end):
        s.end = end; s.files = {}; s.stored = 0; s.open = 0; s.keep = []; s.h = socket.create_server(('127.0.0.1', 0)); s.port = s.h.getsockname()[1]; s.ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, 'made-up.pem'); open(p, 'w').write(PEM); s.ctx.load_cert_chain(p)
        threading.Thread(target=s._accept, daemon=True).start()
    def close(s): s.h.close()
    def _accept(s):
        while True:
            try: c, _ = s.h.accept()
            except OSError: return
            threading.Thread(target=s._session, args=(c,), daemon=True).start()
    def _session(s, c):
        s.open += 1; prot = 'C'; pasv = None
        try:
            c = s.ctx.wrap_socket(c, server_side=True); say = lambda t: c.sendall((t + '\r\n').encode()); say('220 made-up printer')
            for l in c.makefile('r', encoding='utf8'):
                k, _, a = l.strip().partition(' ')
                if k == 'USER': say('331 password')
                elif k == 'PASS': say('230 ok' if a == 'code' else '530 wrong')
                elif k == 'PROT' and a == 'P' and s.end == 'noprot': say('536 not supported')
                elif k == 'PROT': prot = a; say('200 ok')
                elif k == 'SIZE' and s.end == 'nosize': say('502 unknown')
                elif k in ('PBSZ', 'TYPE'): say('200 ok')
                elif k == 'PASV': pasv = socket.create_server(('127.0.0.1', 0)); p = pasv.getsockname()[1]; say('227 (127,0,0,1,%d,%d)' % (p >> 8, p & 255))
                elif k == 'SIZE': t, d = s.files.get(a, (0, b'')); n = len(d) if time.monotonic() >= t else 0; say('213 %d' % n if a in s.files and (n or s.end != 'missing') else '550 no such file')
                elif k == 'STOR' and s.end == 'refuses': say('553 cannot be written')
                elif k == 'STOR':
                    d, _ = pasv.accept(); pasv.close(); say('150 go'); s.stored += 1; raw = b''
                    if s.end == 'plain' and prot == 'P': s.keep.append(d); continue
                    if prot == 'P': d = s.ctx.wrap_socket(d, server_side=True)
                    while True:
                        try: x = d.recv(65536)
                        except OSError: break
                        if not x: break
                        raw += x
                    s.files[a] = (time.monotonic() + dict(slow=2.8, missing=1.).get(s.end, 0), raw[:len(raw) // 2] if s.end == 'short' else raw)
                    if s.end in ('silent', 'slow'): s.keep.append(d); continue
                    if s.end == 'polite' and prot == 'P': d.unwrap()
                    d.close(); say('426 failure' if s.end == '426' else '226 done')
                elif k == 'QUIT': say('221 bye'); break
                else: say('502 unknown')
        except (OSError, ValueError): pass
        finally: s.open -= 1; c.close()

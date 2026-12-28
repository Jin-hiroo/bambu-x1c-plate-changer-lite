"""No test may reach anything outside of this computer: above all no real printer."""
import socket, pytest
@pytest.fixture(autouse=True)
def only_this_computer(monkeypatch):
    real = socket.socket.connect
    def connect(s, a):
        assert not isinstance(a, tuple) or a[0] in ('127.0.0.1', 'localhost', '::1'), 'a test wants to reach %s' % (a,)
        return real(s, a)
    monkeypatch.setattr(socket.socket, 'connect', connect)

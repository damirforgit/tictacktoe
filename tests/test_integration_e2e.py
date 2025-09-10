import json
import socket
import threading
import time

from app.server_main import SessionServer


def recv_lines(sock: socket.socket, timeout: float = 1.0):
    sock.settimeout(timeout)
    buffer = ''
    lines = []
    start = time.time()
    while time.time() - start < timeout:
        try:
            data = sock.recv(4096)
            if not data:
                break
            buffer += data.decode()
            while '\n' in buffer:
                line, buffer = buffer.split('\n', 1)
                line = line.strip()
                if line:
                    lines.append(line)
        except socket.timeout:
            break
    return lines


def open_client(host: str, port: int) -> socket.socket:
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.connect((host, port))
    return s


def test_e2e_two_clients_moves():
    server = SessionServer(host='127.0.0.1', port=0)
    t = threading.Thread(target=server.start, daemon=True)
    t.start()

    # wait server bind
    time.sleep(0.2)
    host, port = '127.0.0.1', server.port

    c1 = open_client(host, port)
    c2 = open_client(host, port)

    # both should get startup payload
    lines1 = recv_lines(c1, 1.0)
    lines2 = recv_lines(c2, 1.0)
    assert any(l.startswith('Symbol:') for l in lines1)
    assert any(l.startswith('Symbol:') for l in lines2)
    assert any(l.startswith('Board') for l in lines1)
    assert any(l.startswith('Board') for l in lines2)
    assert any(l.startswith('Turn:') for l in lines1 + lines2)

    # X plays 1 1
    c1.send(b'1 1')
    b1 = recv_lines(c1, 1.0)
    b2 = recv_lines(c2, 1.0)
    assert any(l.startswith('Board') for l in b1)
    assert any(l.startswith('Board') for l in b2)
    assert any(l == 'Turn:O' for l in b1 + b2)

    # O plays 0 0
    c2.send(b'0 0')
    b1 = recv_lines(c1, 1.0)
    b2 = recv_lines(c2, 1.0)
    assert any(l.startswith('Board') for l in b1)
    assert any(l.startswith('Board') for l in b2)
    assert any(l == 'Turn:X' for l in b1 + b2)

    # stop server
    server.stop()
    t.join(timeout=1.0)
    try:
        c1.close()
        c2.close()
    except Exception:
        pass



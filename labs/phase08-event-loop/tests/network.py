"""Small socket primitives; services still have independent learner contracts."""
import socket
import struct
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "labs/phase04-ipc-signals/tests"))
from session import Session

def start(case, binary, *args):
    service = Session([binary, *map(str, args)])
    case.addCleanup(service.close)
    line = service.line().decode("ascii").strip().split()
    case.assertEqual(len(line), 2, "expected READY PORT handshake")
    case.assertEqual(line[0], "READY")
    port = int(line[1])
    case.assertTrue(1 <= port <= 65535)
    return service, port

def connect(case, port):
    connection = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    case.addCleanup(connection.close)
    connection.settimeout(3)
    connection.connect(("127.0.0.1", port))
    return connection

def exact(connection, size):
    result = bytearray()
    while len(result) < size:
        part = connection.recv(size-len(result))
        if not part:
            raise AssertionError("unexpected EOF inside response")
        result.extend(part)
    return bytes(result)

def frame(payload):
    return struct.pack("!I", len(payload)) + payload

def receive_frame(connection):
    size = struct.unpack("!I", exact(connection, 4))[0]
    if size > 65536:
        raise AssertionError(f"oversized response {size}")
    return exact(connection, size)

def request(connection, identity, opcode, payload=b""):
    connection.sendall(frame(struct.pack("!IB", identity, opcode) + payload))

def response(case, connection, identity, status=0, payload=None):
    body = receive_frame(connection)
    case.assertGreaterEqual(len(body), 5)
    actual_id, actual_status = struct.unpack("!IB", body[:5])
    case.assertEqual(actual_id, identity)
    case.assertEqual(actual_status, status)
    if payload is not None:
        case.assertEqual(body[5:], payload)
    return body[5:]

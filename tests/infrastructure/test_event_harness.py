"""Independent tests of event-lab network test primitives."""
import importlib.util
import socket
import struct
import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[2]
if sys.platform.startswith("linux"):
    SPEC = importlib.util.spec_from_file_location(
        "event_network", ROOT / "labs/phase08-event-loop/tests/network.py")
    net = importlib.util.module_from_spec(SPEC)
    SPEC.loader.exec_module(net)


@unittest.skipUnless(sys.platform.startswith("linux"), "network service harness requires Linux resource APIs")
class EventHarnessTests(unittest.TestCase):
    def peer(self, *chunks):
        peer = Mock()
        peer.recv.side_effect = chunks
        return peer

    def test_ready_handshake_returns_port_and_tracks_cleanup(self):
        service = Mock()
        service.line.return_value = b"READY 12345\n"
        with patch.object(net, "Session", return_value=service) as session:
            actual, port = net.start(self, "/test/peer", "--port", 0)
        self.assertIs(actual, service)
        self.assertEqual(port, 12345)
        session.assert_called_once_with(["/test/peer", "--port", "0"])

    def test_malformed_handshake_cannot_look_ready(self):
        service = Mock()
        service.line.return_value = b"READY 12 extra\n"
        with patch.object(net, "Session", return_value=service), self.assertRaises(AssertionError):
            net.start(self, "/test/peer")

    def test_wrong_handshake_keyword_is_rejected(self):
        service = Mock()
        service.line.return_value = b"STARTED 12\n"
        with patch.object(net, "Session", return_value=service), self.assertRaises(AssertionError):
            net.start(self, "/test/peer")

    def test_out_of_range_port_is_rejected(self):
        service = Mock()
        service.line.return_value = b"READY 65536\n"
        with patch.object(net, "Session", return_value=service), self.assertRaises(AssertionError):
            net.start(self, "/test/peer")

    def test_socket_connects_only_to_local_test_listener(self):
        with socket.socket() as listener:
            listener.bind(("127.0.0.1", 0))
            listener.listen(1)
            client = net.connect(self, listener.getsockname()[1])
            self.assertEqual(client.getpeername(), listener.getsockname())
            accepted, _ = listener.accept()
            accepted.close()

    def test_exact_reassembles_partial_reads(self):
        self.assertEqual(net.exact(self.peer(b"a", b"b\x00"), 3), b"ab\x00")

    def test_empty_exact_does_not_require_a_socket_read(self):
        peer = self.peer()
        self.assertEqual(net.exact(peer, 0), b"")
        peer.recv.assert_not_called()

    def test_eof_inside_exact_is_an_error(self):
        with self.assertRaisesRegex(AssertionError, "unexpected EOF"):
            net.exact(self.peer(b"a", b""), 2)

    def test_frame_uses_network_length_and_preserves_nul(self):
        self.assertEqual(net.frame(b"a\x00"), b"\x00\x00\x00\x02a\x00")

    def test_receive_frame_respects_binary_length(self):
        self.assertEqual(net.receive_frame(self.peer(b"\x00\x00\x00\x03", b"a\x00b")), b"a\x00b")

    def test_oversized_peer_response_is_rejected_before_body_read(self):
        peer = self.peer(b"\x00\x01\x00\x01")
        with self.assertRaisesRegex(AssertionError, "oversized response"):
            net.receive_frame(peer)
        peer.recv.assert_called_once_with(4)

    def test_request_encoding_has_independent_golden_bytes(self):
        peer = Mock()
        net.request(peer, 7, 2, b"x")
        peer.sendall.assert_called_once_with(b"\x00\x00\x00\x06\x00\x00\x00\x07\x02x")

    def test_valid_response_matches_identity_status_and_payload(self):
        packet = b"\x00\x00\x00\x06\x00\x00\x00\x07\x00x"
        with patch.object(net, "receive_frame", return_value=packet[4:]):
            self.assertEqual(net.response(self, Mock(), 7, payload=b"x"), b"x")

    def test_response_can_return_payload_for_independent_json_validation(self):
        body = struct.pack("!IB", 7, 0) + b'{"running":0}'
        with patch.object(net, "receive_frame", return_value=body):
            self.assertEqual(net.response(self, Mock(), 7), b'{"running":0}')

    def test_response_identity_mismatch_is_not_silent(self):
        with patch.object(net, "receive_frame", return_value=struct.pack("!IB", 8, 0)), self.assertRaises(AssertionError):
            net.response(self, Mock(), 7)

    def test_response_status_mismatch_is_not_silent(self):
        with patch.object(net, "receive_frame", return_value=struct.pack("!IB", 7, 2)), self.assertRaises(AssertionError):
            net.response(self, Mock(), 7)

    def test_response_payload_mismatch_is_not_silent(self):
        with patch.object(net, "receive_frame", return_value=struct.pack("!IB", 7, 0)+b"bad"), self.assertRaises(AssertionError):
            net.response(self, Mock(), 7, payload=b"expected")

    def test_short_response_body_is_rejected(self):
        with patch.object(net, "receive_frame", return_value=b"\x00"), self.assertRaises(AssertionError):
            net.response(self, Mock(), 7)


if __name__ == "__main__":
    unittest.main()

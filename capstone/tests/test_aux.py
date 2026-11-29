"""Completed client/benchmark infrastructure. Scripted peer is not learner acceptance."""
import argparse
import contextlib
import importlib.util
import io
import json
import os
from pathlib import Path
import socket
import struct
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'capstone/tools'))
import taskctl as client
from peer import Peer,normal,response,stats_payload
SPEC=importlib.util.spec_from_file_location('taskd_bench',ROOT/'benchmarks/taskd_bench.py')
bench=importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(bench)

class ClientTests(unittest.TestCase):
    def test_frame_known_wire_vector(self): self.assertEqual(client.frame(2,b'a\0'),b'\0\0\0\3\2a\0')
    def test_minimum_frame_has_opcode(self): self.assertEqual(client.frame(1),b'\0\0\0\1\1')
    def test_maximum_frame_payload_is_65535(self): self.assertEqual(len(client.frame(2,b'x'*65535)),65540)
    def test_oversized_payload_rejected(self):
        with self.assertRaises(client.ProtocolError): client.frame(2,b'x'*65536)
    def test_tag_and_payload_types_checked(self):
        for tag,payload in ((True,b''),('1',b''),(256,b''),(1,'text')):
            with self.subTest(tag=tag),self.assertRaises(client.ProtocolError): client.frame(tag,payload)
    def test_fnv_known_empty_vector(self): self.assertEqual(client.fnv1a64(b''),b'cbf29ce484222325')
    def test_fnv_known_hello_vector(self): self.assertEqual(client.fnv1a64(b'hello'),b'a430d84680aabd0b')
    def test_all_commands_against_independent_fragmented_peer(self):
        with Peer(fragment=1) as peer,client.Client(port=peer.port) as channel:
            self.assertEqual(channel.perform('ping'),b'PONG')
            self.assertEqual(channel.perform('echo',b'a\0b'),b'a\0b')
            self.assertEqual(channel.perform('count','汉字'.encode()),b'6')
            self.assertEqual(channel.perform('hash',b'hello'),b'a430d84680aabd0b')
            self.assertIn('workers',json.loads(channel.perform('stats')))
    def test_binary_echo_empty_and_maximum(self):
        with Peer() as peer,client.Client(port=peer.port) as channel:
            self.assertEqual(channel.perform('echo',b''),b'')
            payload=bytes(range(255))*257
            self.assertEqual(len(payload),65535)
            self.assertEqual(channel.perform('echo',payload),payload)
    def test_remote_error_preserves_status_and_payload(self):
        with Peer(lambda *args:response(3,b'full')) as peer,client.Client(port=peer.port) as channel:
            with self.assertRaises(client.RemoteError) as caught: channel.perform('ping')
            self.assertEqual((caught.exception.status,caught.exception.payload),(client.Status.BUSY,b'full'))
            self.assertIsNone(channel.channel)
    def test_wrong_echo_is_not_success(self):
        with Peer(lambda *args:response(0,b'wrong')) as peer,client.Client(port=peer.port) as channel:
            with self.assertRaisesRegex(client.ProtocolError,'oracle'): channel.perform('echo',b'expected')
    def test_zero_response_length_rejected(self):
        with Peer(lambda *args:b'\0'*4) as peer,client.Client(port=peer.port) as channel:
            with self.assertRaisesRegex(client.ProtocolError,'length'): channel.perform('ping')
    def test_oversized_response_length_rejected(self):
        with Peer(lambda *args:struct.pack('!I',65537)) as peer,client.Client(port=peer.port) as channel:
            with self.assertRaisesRegex(client.ProtocolError,'length'): channel.perform('ping')
    def test_unknown_status_rejected(self):
        with Peer(lambda *args:response(99)) as peer,client.Client(port=peer.port) as channel:
            with self.assertRaisesRegex(client.ProtocolError,'status'): channel.perform('ping')
    def test_truncated_response_rejected(self):
        fake=mock.Mock()
        fake.recv.side_effect=[b'\0\0\0\5',b'\0x',b'']
        with self.assertRaisesRegex(client.ProtocolError,'truncated'): client.read_response(fake,time.monotonic()+1)
    def test_fixed_deadline_not_renewed_by_partial_progress(self):
        fake=mock.Mock()
        fake.recv.return_value=b'x'
        with mock.patch.object(client.time,'monotonic',side_effect=[1,3]),self.assertRaises(TimeoutError):
            client.read_exact(fake,2,2)
    def test_socket_timeout_closes_client(self):
        with Peer(lambda *args:None) as peer,client.Client(port=peer.port,timeout=.02) as channel:
            with self.assertRaises(TimeoutError): channel.perform('ping')
            self.assertIsNone(channel.channel)
    def test_client_rejects_public_hosts_invalid_ports_and_deadlines(self):
        for values in ({'host':'example.com'},{'port':0},{'port':True},{'timeout':0},{'timeout':float('nan')}):
            with self.subTest(values=values),self.assertRaises(ValueError): client.Client(**values)
    def test_not_connected_is_explicit_error(self):
        with self.assertRaisesRegex(client.ProtocolError,'not connected'): client.Client().exchange(1)
    def test_double_open_rejected(self):
        with Peer() as peer,client.Client(port=peer.port) as channel:
            with self.assertRaisesRegex(client.ProtocolError,'already'): channel.open()
    def test_unknown_command_rejected(self):
        with self.assertRaises(ValueError): client.Client().perform('shell',b'whoami')
    def test_ping_payload_is_not_accepted(self):
        with self.assertRaises(ValueError): client.Client().perform('ping',b'x')
    def test_stats_validates_full_shape(self): self.assertIsInstance(client.validate_stats(stats_payload()),dict)
    def test_stats_malformed_utf8_rejected(self):
        with self.assertRaises(client.ProtocolError): client.validate_stats(b'\xff')
    def test_stats_invalid_json_rejected(self):
        with self.assertRaises(client.ProtocolError): client.validate_stats(b'{')
    def test_stats_missing_counters_rejected(self):
        with self.assertRaises(client.ProtocolError): client.validate_stats(b'{}')
    def test_stats_invalid_worker_state_rejected(self):
        data=json.loads(stats_payload()); data['workers']=['unknown']
        with self.assertRaises(client.ProtocolError): client.validate_stats(json.dumps(data).encode())
    def test_stats_invalid_latency_rejected(self):
        data=json.loads(stats_payload()); data['latency_us']['sum']=-1
        with self.assertRaises(client.ProtocolError): client.validate_stats(json.dumps(data).encode())

    def cli(self,arguments):
        output=io.BytesIO()
        error=io.StringIO()
        with mock.patch.object(sys,'stdout',mock.Mock(buffer=output)),contextlib.redirect_stderr(error):
            code=client.main(arguments)
        return code,output.getvalue(),error.getvalue()
    def test_cli_ping_and_binary_echo(self):
        with Peer() as peer:
            self.assertEqual(self.cli(['--port',str(peer.port),'ping'])[:2],(0,b'PONG\n'))
            self.assertEqual(self.cli(['--port',str(peer.port),'--payload-hex','610062','echo'])[:2],(0,b'a\0b'))
    def test_cli_text_count(self):
        with Peer() as peer:
            self.assertEqual(self.cli(['--port',str(peer.port),'count','hello'])[:2],(0,b'5\n'))
    def test_cli_conflicting_payload_is_usage_error(self):
        self.assertEqual(self.cli(['--payload-hex','00','echo','text'])[0],2)
    def test_cli_invalid_hex_is_usage_error(self): self.assertEqual(self.cli(['--payload-hex','xyz','echo'])[0],2)
    def test_cli_server_protocol_error_nonzero(self):
        with Peer(lambda *args:response(4)) as peer:
            self.assertEqual(self.cli(['--port',str(peer.port),'ping'])[0],1)
    def test_cli_connection_error_nonzero(self):
        with socket.socket() as reserved:
            reserved.bind(('127.0.0.1',0))
            self.assertEqual(self.cli(['--port',str(reserved.getsockname()[1]),'ping'])[0],1)

class BenchmarkTests(unittest.TestCase):
    def test_nearest_rank_percentiles(self):
        self.assertIsNone(bench.percentile([],.95))
        self.assertEqual(bench.percentile([9,1,3,7,5],.50),5)
        self.assertEqual(bench.percentile([9,1,3,7,5],.95),9)
    def test_scales_validate_unique_bounded_counts(self):
        self.assertEqual(bench.scales('1,8,128'),[1,8,128])
        for value in ('','x','0','129','1,1'):
            with self.subTest(value=value),self.assertRaises(argparse.ArgumentTypeError): bench.scales(value)
    def test_actual_proc_measurement_is_read_only(self):
        data=bench.proc_snapshot(os.getpid())
        self.assertGreater(data['rss_kib'],0)
        self.assertGreaterEqual(data['peak_rss_kib'],data['rss_kib'])
        self.assertGreater(data['fd_count'],0)
    def test_persistent_concurrent_echo_measurement(self):
        with Peer() as peer:
            data=bench.measure(peer.port,3,12,pid=os.getpid())
        self.assertEqual((data['correct_responses'],data['failed_requests']),(12,0))
        self.assertEqual(data['failure_rate'],0)
        self.assertGreater(data['requests_per_second'],0)
        self.assertGreaterEqual(data['max_latency_ms'],data['p95_latency_ms'])
        self.assertIsNotNone(data['cpu_percent'])
    def test_wrong_responses_are_failures_not_latency_samples(self):
        with Peer(lambda *args:response(0,b'wrong')) as peer:
            data=bench.measure(peer.port,2,6)
        self.assertEqual((data['correct_responses'],data['failed_requests'],data['abandoned_requests']),(0,6,4))
        self.assertIsNone(data['mean_latency_ms'])
        self.assertIsNone(data['cpu_percent'])
    def test_run_deadline_abandons_remaining_work(self):
        with Peer() as peer,mock.patch.object(bench.time,'monotonic',side_effect=[1,3]):
            data=bench.measure(peer.port,1,2,max_seconds=1)
        self.assertEqual((data['failed_requests'],data['abandoned_requests']),(2,2))
    def test_measure_input_budget_validation(self):
        for arguments in ((1,0,10),(1,129,130),(1,2,1)):
            with self.assertRaises(ValueError): bench.measure(*arguments)
        with self.assertRaises(ValueError): bench.measure(1,1,1,max_seconds=0)

    def main(self,arguments):
        output=io.StringIO()
        with contextlib.redirect_stdout(output): code=bench.main(arguments)
        return code,json.loads(output.getvalue())
    def test_main_records_actual_measurements_and_environment(self):
        row=dict(failed_requests=0,correct_responses=10000)
        with mock.patch.object(bench,'measure',return_value=row),mock.patch.object(bench.platform,'platform',return_value='test-only'):
            code,data=self.main(['--concurrency','1','--requests','10000'])
        self.assertEqual(code,0)
        self.assertEqual(data['results'],[row])
    def test_main_stops_on_failure_and_writes_reviewable_report(self):
        with tempfile.TemporaryDirectory() as directory,mock.patch.object(bench,'measure',side_effect=OSError('refused')):
            path=Path(directory)/'results.json'
            code,data=self.main(['--concurrency','1,8','--output',str(path)])
            self.assertEqual(json.loads(path.read_text()),data)
        self.assertEqual(code,1)
        self.assertIn('refused',data['errors'][0]['error'])
    def test_main_failed_correctness_returns_nonzero(self):
        with mock.patch.object(bench,'measure',return_value={'failed_requests':1}):
            self.assertEqual(self.main(['--concurrency','1'])[0],1)
    def test_cli_requires_reference_request_budget(self):
        with contextlib.redirect_stderr(io.StringIO()),self.assertRaises(SystemExit) as caught:
            bench.main(['--requests','99'])
        self.assertEqual(caught.exception.code,2)

    def test_owned_server_lifecycle_uses_real_ephemeral_listener(self):
        with tempfile.TemporaryDirectory() as directory:
            binary=Path(directory)/'readiness-fixture'
            binary.write_text('#!/usr/bin/env python3\nimport signal,socket\ns=socket.socket();s.bind(("127.0.0.1",0));s.listen(1)\nprint("READY 127.0.0.1",s.getsockname()[1],flush=True)\nsignal.pause()\n')
            binary.chmod(0o700)
            server=bench.Server(binary,'unused')
            try:
                port=server.ready()
                self.assertTrue(1<=port<=65535)
            finally: server.close()
            self.assertIsNotNone(server.process.poll())

    def test_owned_server_invalid_ready_is_error(self):
        with tempfile.TemporaryDirectory() as directory:
            binary=Path(directory)/'bad-ready'
            binary.write_text('#!/usr/bin/env python3\nimport sys\nprint("WRONG",flush=True);print("fixture failure",file=sys.stderr)\n')
            binary.chmod(0o700)
            server=bench.Server(binary,'unused')
            try:
                with self.assertRaisesRegex(RuntimeError,'readiness failed'): server.ready()
            finally: server.close()

    def test_ready_port_zero_is_rejected(self):
        server=bench.Server.__new__(bench.Server)
        server.process=mock.Mock(stdout=mock.Mock())
        server.log=io.BytesIO()
        with mock.patch.object(bench.selectors,'DefaultSelector') as factory, \
             mock.patch.object(bench.os,'read',return_value=b'READY 127.0.0.1 0\n'):
            factory.return_value.__enter__.return_value.select.return_value=[True]
            with self.assertRaisesRegex(RuntimeError,'invalid READY'): server.ready()

    def test_no_ready_bytes_times_out(self):
        server=bench.Server.__new__(bench.Server)
        server.process=mock.Mock(stdout=mock.Mock())
        server.log=io.BytesIO()
        with mock.patch.object(bench.selectors,'DefaultSelector') as factory:
            factory.return_value.__enter__.return_value.select.return_value=[]
            with self.assertRaisesRegex(RuntimeError,'5 seconds'): server.ready()

    def test_early_exit_before_ready_is_not_success(self):
        server=bench.Server.__new__(bench.Server)
        server.process=mock.Mock(stdout=mock.Mock())
        server.log=io.BytesIO(b'NOT_IMPLEMENTED')
        with mock.patch.object(bench.selectors,'DefaultSelector') as factory, \
             mock.patch.object(bench.os,'read',return_value=b''):
            factory.return_value.__enter__.return_value.select.return_value=[True]
            with self.assertRaisesRegex(RuntimeError,'NOT_IMPLEMENTED'): server.ready()

    def test_stuck_owned_server_escalates_only_its_own_group(self):
        server=bench.Server.__new__(bench.Server)
        server.process=mock.Mock(pid=12345)
        server.process.poll.return_value=None
        server.process.wait.side_effect=[subprocess.TimeoutExpired('fixture',6),0]
        server.log=mock.Mock()
        with mock.patch.object(bench.os,'killpg') as kill:
            server.close()
        kill.assert_called_once_with(12345,bench.signal.SIGKILL)
        self.assertEqual(server.process.wait.call_count,2)

    def test_already_exited_owned_server_is_closed(self):
        server=bench.Server.__new__(bench.Server)
        server.process=mock.Mock()
        server.process.poll.return_value=77
        server.log=mock.Mock()
        server.close()
        server.process.send_signal.assert_not_called()
        server.log.close.assert_called_once()

    def test_main_owns_and_stops_a_server_per_scale(self):
        with mock.patch.object(bench,'Server') as server, \
             mock.patch.object(bench,'measure',return_value={'failed_requests':0}):
            server.return_value.ready.return_value=9090
            code,_=self.main(['--server','fixture','--concurrency','1'])
        self.assertEqual(code,0)
        server.return_value.close.assert_called_once()

    def test_child_log_and_core_limits_are_process_local(self):
        import resource
        with mock.patch.object(resource,'setrlimit') as setlimit:
            bench.child_limits()
        self.assertEqual(setlimit.call_args_list,[mock.call(resource.RLIMIT_CORE,(0,0)),
            mock.call(resource.RLIMIT_FSIZE,(16777216,16777216))])

if __name__=='__main__': unittest.main()

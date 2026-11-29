"""Network benchmark helper validation: actual loopback and injected I/O failures."""
import contextlib
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import sys
import unittest
from unittest import mock

ROOT=Path(__file__).resolve().parents[2]
PATH=ROOT/'labs/phase07-network/lab-34-byteorder-options/tests/bench.py'
SPEC=importlib.util.spec_from_file_location('lsl_network_bench',PATH)
bench=importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(bench)

class NetworkBenchTests(unittest.TestCase):
    def test_real_loopback_trials_accept_only_correct_echo(self):
        for setting in (0,1):
            self.assertGreater(bench.trial(3,setting),0)

    def test_fragmented_exact_receive(self):
        channel=mock.Mock()
        channel.recv.side_effect=[b'a',b'bcd']
        self.assertEqual(bench.receive_exact(channel,4),b'abcd')

    def test_truncated_receive_rejected(self):
        channel=mock.Mock()
        channel.recv.side_effect=[b'a',b'']
        with self.assertRaisesRegex(RuntimeError,'early EOF'):
            bench.receive_exact(channel,4)

    def test_peer_echo_preserves_binary_bytes(self):
        payload=bytes(range(64))
        channel=mock.MagicMock()
        channel.__enter__.return_value=channel
        channel.recv.side_effect=[payload[:3],payload[3:]]
        listener=mock.Mock()
        listener.accept.return_value=(channel,('127.0.0.1',1))
        errors=[]
        bench.echo_peer(listener,1,errors)
        channel.sendall.assert_called_once_with(payload)
        self.assertEqual(errors,[])

    def test_peer_failure_recorded_for_main_thread(self):
        listener=mock.Mock()
        listener.accept.side_effect=OSError('injected accept failure')
        errors=[]
        bench.echo_peer(listener,1,errors)
        self.assertEqual(errors,['injected accept failure'])

    def fake_trial(self,reply=None,alive=False,peer_error=False):
        listener=mock.MagicMock()
        listener.__enter__.return_value=listener
        channel=mock.MagicMock()
        channel.__enter__.return_value=channel
        channel.recv.return_value=bytes(range(64)) if reply is None else reply
        worker=mock.Mock()
        worker.is_alive.return_value=alive
        def make_thread(*args,**kwargs):
            if peer_error: kwargs['args'][2].append('injected peer fault')
            return worker
        with mock.patch.object(bench.socket,'socket',return_value=listener), \
             mock.patch.object(bench.socket,'create_connection',return_value=channel), \
             mock.patch.object(bench.threading,'Thread',side_effect=make_thread):
            return bench.trial(1,1)

    def test_wrong_response_aborts_measurement(self):
        with self.assertRaisesRegex(RuntimeError,'incorrect response'):
            self.fake_trial(reply=b'x'*64)

    def test_unjoined_worker_aborts_measurement(self):
        with self.assertRaises(RuntimeError):
            self.fake_trial(alive=True)

    def test_peer_error_aborts_measurement(self):
        with self.assertRaisesRegex(RuntimeError,'injected peer fault'):
            self.fake_trial(peer_error=True)

    def main(self,*args):
        output=io.StringIO()
        with mock.patch.object(sys,'argv',['bench','--binary','probe',*args]),contextlib.redirect_stdout(output):
            bench.main()
        return output.getvalue()

    def test_main_reports_five_actual_samples_per_setting(self):
        def result(command,**unused):
            setting=int(command[command.index('--nodelay')+1])
            return subprocess.CompletedProcess(command,0,json.dumps({'nodelay':setting}),'')
        with mock.patch.object(bench.subprocess,'run',side_effect=result), \
             mock.patch.object(bench,'trial',side_effect=[1,2,3,4,5]*2), \
             mock.patch.object(bench.platform,'platform',return_value='isolated-test-environment'):
            report=json.loads(self.main('--count','3'))
        self.assertEqual(report['repeats'],5)
        self.assertEqual(len(report['results']),2)
        for row in report['results']:
            self.assertEqual(row['median_seconds'],3)
            self.assertEqual(row['seconds'],[1,2,3,4,5])

    def test_main_rejects_invalid_request_budget(self):
        with contextlib.redirect_stderr(io.StringIO()),self.assertRaises(SystemExit) as caught:
            self.main('--count','0')
        self.assertEqual(caught.exception.code,2)

    def test_unimplemented_probe_is_not_benchmark_success(self):
        result=subprocess.CompletedProcess([],77,'','NOT_IMPLEMENTED')
        with mock.patch.object(bench.subprocess,'run',return_value=result),self.assertRaisesRegex(SystemExit,'NOT_IMPLEMENTED'):
            self.main()

    def test_option_mismatch_is_not_silently_measured(self):
        result=subprocess.CompletedProcess([],0,'{"nodelay": 1}','')
        with mock.patch.object(bench.subprocess,'run',return_value=result),self.assertRaisesRegex(SystemExit,'mismatch'):
            self.main()

if __name__=='__main__': unittest.main()

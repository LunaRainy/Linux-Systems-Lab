"""Strict learner Taskd acceptance. No mocks, skips or expected failures here."""
import configparser
import importlib.util
import json
import os
from pathlib import Path
import signal
import socket
import struct
import sys
import tempfile
import time
import unittest

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'capstone/tools'))
from taskctl import Client,ProtocolError,RemoteError,Status,frame,read_response
SPEC=importlib.util.spec_from_file_location('taskd_bench_acceptance',ROOT/'benchmarks/taskd_bench.py')
bench=importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(bench)
BINARY=Path(os.environ['TASKD_BINARY']).resolve()
ACTIVE=[]

def stop_owned_servers(signum,unused):
    for server in ACTIVE: server.close()
    raise SystemExit(128+signum)

signal.signal(signal.SIGTERM,stop_owned_servers)

class Controller:
    def __init__(self,path):
        self.channel=socket.socket(socket.AF_UNIX,socket.SOCK_STREAM)
        self.channel.settimeout(5)
        self.channel.connect(str(path))
    def call(self,command):
        self.channel.sendall(command.encode('ascii')+b'\n')
        data=bytearray()
        while not data.endswith(b'\n') and len(data)<1024:
            block=self.channel.recv(1024-len(data))
            if not block: raise AssertionError('test-control closed before acknowledgement')
            data.extend(block)
        if data!=b'OK\n': raise AssertionError('test-control failure: '+repr(bytes(data)))
    def close(self): self.channel.close()

class TaskdAcceptance(unittest.TestCase):
    def setUp(self):
        self.temporary=tempfile.TemporaryDirectory(prefix='taskd-acceptance-')
        self.addCleanup(self.temporary.cleanup)
        self.directory=Path(self.temporary.name)

    def start(self,**overrides):
        config=configparser.ConfigParser()
        config.read(ROOT/'capstone/config.ini')
        for key,value in overrides.items(): config['server'][key]=str(value)
        path=self.directory/'config.ini'
        with path.open('w') as stream: config.write(stream)
        control=self.directory/'control.sock'
        self.server=bench.Server(BINARY,path,('--test-control',control))
        ACTIVE.append(self.server)
        def cleanup():
            self.server.close()
            ACTIVE.remove(self.server)
        self.addCleanup(cleanup)
        try: self.port=self.server.ready()
        except RuntimeError as error: self.fail(str(error))
        self.controller=Controller(control)
        self.addCleanup(self.controller.close)
        return self.port

    def connect(self):
        return socket.create_connection(('127.0.0.1',self.port),timeout=5)

    def test_ping_echo_count_hash_and_stats(self):
        self.start()
        with Client(port=self.port) as client:
            self.assertEqual(client.perform('ping'),b'PONG')
            self.assertEqual(client.perform('echo',b'a\0b'),b'a\0b')
            self.assertEqual(client.perform('count',b'a\0b'),b'3')
            self.assertEqual(client.perform('hash',b'hello'),b'a430d84680aabd0b')
            self.controller.call('WAIT_IDLE')
            data=json.loads(client.perform('stats'))
            self.assertEqual(data['accepted_tasks'],3)
            self.assertEqual(data['completed_tasks'],3)

    def test_zero_and_maximum_payload(self):
        self.start()
        with Client(port=self.port) as client:
            self.assertEqual(client.perform('echo',b''),b'')
            payload=bytes(range(255))*257
            self.assertEqual(client.perform('echo',payload),payload)

    def test_fragmented_header_and_coalesced_frames_preserve_order(self):
        self.start()
        wire=frame(2,b'first')+frame(3,b'1234')+frame(1)
        with self.connect() as channel:
            channel.sendall(wire[:1]); self.controller.call('WAIT_RX 1')
            channel.sendall(wire[1:3]); self.controller.call('WAIT_RX 3')
            channel.sendall(wire[3:])
            expected=(b'first',b'4',b'PONG')
            self.assertEqual(tuple(read_response(channel,time.monotonic()+5) for _ in expected),expected)

    def test_invalid_opcode_does_not_desynchronize_connection(self):
        self.start()
        with self.connect() as channel:
            channel.sendall(frame(255))
            with self.assertRaises(RemoteError) as error: read_response(channel,time.monotonic()+2)
            self.assertEqual(error.exception.status,Status.BAD_OPCODE)
            channel.sendall(frame(1))
            self.assertEqual(read_response(channel,time.monotonic()+2),b'PONG')

    def test_ping_payload_returns_bad_argument(self):
        self.start()
        with self.connect() as channel:
            channel.sendall(frame(1,b'not-empty'))
            with self.assertRaises(RemoteError) as error: read_response(channel,time.monotonic()+2)
            self.assertEqual(error.exception.status,Status.BAD_ARGUMENT)

    def test_thousand_malformed_lengths_do_not_crash_service(self):
        self.start()
        deadline=time.monotonic()+30
        for index in range(1000):
            self.assertLess(time.monotonic(),deadline,'malformed-frame test exceeded bounded 30-second budget')
            with self.connect() as channel:
                channel.sendall(struct.pack('!I',(0,65537,0xffffffff)[index%3]))
                with self.assertRaises(RemoteError) as error: read_response(channel,time.monotonic()+1)
                self.assertEqual(error.exception.status,Status.BAD_LENGTH)
                self.assertEqual(channel.recv(1),b'')
        with Client(port=self.port) as client: self.assertEqual(client.perform('ping'),b'PONG')

    def test_eof_mid_request_isolated_from_next_connection(self):
        self.start()
        with self.connect() as channel:
            channel.sendall(struct.pack('!I',12)+b'\2short')
            channel.shutdown(socket.SHUT_WR)
            with self.assertRaises(RemoteError) as error: read_response(channel,time.monotonic()+2)
            self.assertEqual(error.exception.status,Status.BAD_LENGTH)
        with Client(port=self.port) as client: self.assertEqual(client.perform('ping'),b'PONG')

    def test_128_connections_and_ten_thousand_correct_requests(self):
        self.start()
        row=bench.measure(self.port,128,10000,pid=self.server.process.pid,max_seconds=45)
        print('ACTUAL_TASKD_ACCEPTANCE_METRICS '+json.dumps(row,sort_keys=True))
        self.assertEqual(row['correct_responses'],10000)
        self.assertEqual(row['failed_requests'],0)

    def test_full_queue_rejection_uses_worker_barrier(self):
        self.start(workers=1,queue_capacity=1)
        self.controller.call('PAUSE_WORKERS')
        with self.connect() as accepted,self.connect() as rejected:
            accepted.sendall(frame(2,b'accepted'))
            self.controller.call('WAIT_QUEUED 1')
            rejected.sendall(frame(2,b'rejected'))
            with self.assertRaises(RemoteError) as error: read_response(rejected,time.monotonic()+2)
            self.assertEqual(error.exception.status,Status.BUSY)
            self.controller.call('RESUME_WORKERS')
            self.assertEqual(read_response(accepted,time.monotonic()+2),b'accepted')

    def test_timeout_discards_late_result_without_duplicate_reply(self):
        self.start(workers=1,queue_capacity=1,task_timeout_ms=50)
        self.controller.call('PAUSE_WORKERS')
        with self.connect() as channel:
            channel.sendall(frame(2,b'late'))
            self.controller.call('WAIT_QUEUED 1')
            with self.assertRaises(RemoteError) as error: read_response(channel,time.monotonic()+2)
            self.assertEqual(error.exception.status,Status.TIMEOUT)
            self.controller.call('RESUME_WORKERS')
            self.controller.call('WAIT_IDLE')
            channel.sendall(frame(1))
            self.assertEqual(read_response(channel,time.monotonic()+2),b'PONG')

    def test_reconnect_file_descriptors_return_to_stable_baseline(self):
        self.start()
        with Client(port=self.port) as retained:
            retained.perform('ping')
            self.controller.call('WAIT_CONNECTIONS 1')
            baseline=bench.proc_snapshot(self.server.process.pid)['fd_count']
            for _ in range(64):
                with Client(port=self.port) as client: client.perform('ping')
            self.controller.call('WAIT_CONNECTIONS 1')
            self.controller.call('WAIT_IDLE')
            self.assertEqual(bench.proc_snapshot(self.server.process.pid)['fd_count'],baseline)

    def test_sigterm_drains_accepted_request_joins_workers_and_exits(self):
        self.start()
        self.controller.call('PAUSE_WORKERS')
        with self.connect() as channel:
            channel.sendall(frame(2,b'before-shutdown'))
            self.controller.call('WAIT_QUEUED 1')
            self.server.process.send_signal(signal.SIGTERM)
            self.assertEqual(read_response(channel,time.monotonic()+5),b'before-shutdown')
            self.assertEqual(channel.recv(1),b'')
        self.assertEqual(self.server.process.wait(timeout=6),0)

if __name__=='__main__': unittest.main()

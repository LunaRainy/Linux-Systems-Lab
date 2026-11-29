import ctypes
import json
import os
from pathlib import Path
import selectors
import signal
import socket
import struct
import subprocess
import sys
import tempfile
import threading
import time
import unittest

BINARY = Path(os.environ['LSL_BINARY']).resolve()
# Process-local Linux containment: a broken probe may not orphan its children.
if ctypes.CDLL(None,use_errno=True).prctl(36,1,0,0,0)==-1:
    raise OSError(ctypes.get_errno(),'PR_SET_CHILD_SUBREAPER')

def owned_children():
    return {int(value) for value in Path('/proc/self/task',str(os.getpid()),'children').read_text().split()}

def reap_owned(baseline,exclude=()):
    # These are direct children of this isolated unittest process and cannot
    # reuse their PID before this parent has waited for them.
    for pid in owned_children()-set(baseline)-set(exclude):
        try:
            os.kill(pid,signal.SIGKILL)
            os.waitpid(pid,0)
        except (ProcessLookupError,ChildProcessError):
            pass

def command(*args, input=None, timeout=6):
    baseline=owned_children()
    process = subprocess.Popen([str(BINARY),*map(str,args)],stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
    try:
        output,error = process.communicate(input=input,timeout=timeout)
    except BaseException:
        try: os.killpg(process.pid,signal.SIGKILL)
        except ProcessLookupError: pass
        reap_owned(baseline,(process.pid,))
        process.communicate()
        raise
    if owned_children()-baseline:
        reap_owned(baseline)
        raise AssertionError("probe left an unreaped descendant")
    return subprocess.CompletedProcess(process.args,process.returncode,output,error)

def start_server(case, *args):
    process = subprocess.Popen([str(BINARY),'serve','--port','0',*map(str,args)],
        stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
    def cleanup():
        if process.poll() is None:
            os.killpg(process.pid,signal.SIGKILL)
        process.communicate(timeout=3)
    case.addCleanup(cleanup)
    data=bytearray()
    deadline=time.monotonic()+3
    with selectors.DefaultSelector() as selector:
        selector.register(process.stdout,selectors.EVENT_READ)
        while b'\n' not in data and len(data)<1024:
            remaining=deadline-time.monotonic()
            case.assertGreater(remaining,0,'server readiness deadline exceeded')
            case.assertTrue(selector.select(remaining),'server did not publish bound ephemeral port')
            block=os.read(process.stdout.fileno(),1024-len(data))
            if not block: break
            data.extend(block)
    ready=bytes(data).splitlines()[0].split() if data else []
    case.assertEqual(len(ready),2,'expected PORT N; TODO stub must fail acceptance')
    case.assertEqual(ready[0],b'PORT')
    port = int(ready[1])
    case.assertTrue(1 <= port <= 65535)
    return process,port

def recv_exact(channel, size):
    data = bytearray()
    while len(data) < size:
        block = channel.recv(size-len(data))
        if not block: raise AssertionError('connection closed before expected byte count')
        data.extend(block)
    return bytes(data)

class Acceptance(unittest.TestCase):
    def frame(self,payload):
        return struct.pack('!I',len(payload))+payload

    def test_empty_stream_has_no_frame(self):
        result = command('filter','--chunk',1,input=b'')
        self.assertEqual((result.returncode,result.stdout),(0,b''))

    def test_zero_length_payload_is_valid(self):
        wire = self.frame(b'')
        result = command('filter','--chunk',1,input=wire)
        self.assertEqual((result.returncode,result.stdout),(0,wire))

    def test_maximum_binary_payload(self):
        wire = self.frame(bytes(range(256))*256)
        result = command('filter','--chunk',31,input=wire)
        self.assertEqual((result.returncode,result.stdout),(0,wire))

    def test_every_header_and_payload_byte_fragmented(self):
        wire = self.frame(b'abc\x00def')
        result = command('filter','--chunk',1,input=wire)
        self.assertEqual((result.returncode,result.stdout),(0,wire))

    def test_coalesced_multiple_frames(self):
        wire = self.frame(b'first')+self.frame(b'')+self.frame(b'last')
        result = command('filter','--chunk',65540,input=wire)
        self.assertEqual((result.returncode,result.stdout),(0,wire))

    def test_oversized_length_rejected_before_body(self):
        result = command('filter','--chunk',4,input=struct.pack('!I',65537))
        self.assertEqual((result.returncode,result.stdout),(2,b''))
        self.assertTrue(result.stderr)

    def test_eof_mid_payload_is_protocol_error(self):
        result = command('filter','--chunk',2,input=struct.pack('!I',4)+b'ab')
        self.assertEqual((result.returncode,result.stdout),(2,b''))
        self.assertTrue(result.stderr)

    def test_eof_mid_header_is_protocol_error(self):
        result = command('filter','--chunk',1,input=b'\x00\x01')
        self.assertEqual(result.returncode,2)
        self.assertTrue(result.stderr)

    def test_tcp_split_and_combined_frames(self):
        process,port = start_server(self,'--requests',3)
        payloads = (b'ab\x00',b'',b'last')
        wire = b''.join(map(self.frame,payloads))
        with socket.create_connection(('127.0.0.1',port),timeout=2) as channel:
            channel.sendall(wire[:1]); channel.sendall(wire[1:3]); channel.sendall(wire[3:])
            self.assertEqual(recv_exact(channel,len(wire)),wire)
        self.assertEqual(process.wait(timeout=3),0)

if __name__ == '__main__':
    unittest.main()

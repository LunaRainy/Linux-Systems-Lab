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
    def options(self,**overrides):
        values = dict(reuseaddr=1,keepalive=1,nodelay=1,sndbuf=4096,rcvbuf=4096)
        values.update(overrides)
        args = [value for key,item in values.items() for value in ('--'+key,str(item))]
        result = command('options',*args)
        self.assertEqual(result.returncode,0,result.stderr)
        return json.loads(result.stdout)

    def test_known_byte_order_vector(self):
        result = command('encode','--u32',305419896,'--u16',43981)
        self.assertEqual((result.returncode,result.stdout),(0,bytes.fromhex('12345678abcd')))

    def test_zero_encoding(self):
        result = command('encode','--u32',0,'--u16',0)
        self.assertEqual((result.returncode,result.stdout),(0,b'\x00'*6))

    def test_unsigned_maximum_encoding(self):
        result = command('encode','--u32',4294967295,'--u16',65535)
        self.assertEqual((result.returncode,result.stdout),(0,b'\xff'*6))

    def test_enabled_options_read_back(self):
        observed = self.options()
        self.assertEqual([observed[k] for k in ('reuseaddr','keepalive','nodelay')],[1,1,1])
        self.assertGreaterEqual(observed['sndbuf'],4096)
        self.assertGreaterEqual(observed['rcvbuf'],4096)

    def test_disabled_options_read_back(self):
        observed = self.options(reuseaddr=0,keepalive=0,nodelay=0)
        self.assertEqual([observed[k] for k in ('reuseaddr','keepalive','nodelay')],[0,0,0])

    def test_overflow_input_not_silently_truncated(self):
        result = command('encode','--u32',4294967296,'--u16',1)
        self.assertEqual((result.returncode,result.stdout),(2,b''))
        self.assertTrue(result.stderr)

    def test_invalid_boolean_and_buffer_rejected(self):
        result = command('options','--reuseaddr',2,'--keepalive',0,'--nodelay',0,'--sndbuf',0,'--rcvbuf',4096)
        self.assertEqual(result.returncode,2)
        self.assertTrue(result.stderr)

if __name__ == '__main__':
    unittest.main()

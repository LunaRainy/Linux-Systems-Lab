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
    def probe(self,mode):
        result = command('probe',mode)
        self.assertEqual(result.returncode,0,result.stderr)
        observed = json.loads(result.stdout)
        self.assertEqual(observed['mode'],mode)
        self.assertTrue(1<=observed['port']<=65535)
        self.assertTrue(0<=observed['elapsed_ms']<=3000)
        return observed

    def test_refused_connection_reports_actual_errno(self):
        self.assertEqual(self.probe('refused')['connect_errno'],'ECONNREFUSED')

    def test_half_close_keeps_response_direction(self):
        observed = self.probe('half-close')
        self.assertEqual((observed['sent'],observed['received'],observed['server_saw_eof']),
                         (4,'after-fin',True))

    def test_reset_is_distinguished_from_orderly_eof(self):
        self.assertEqual(self.probe('reset')['recv_errno'],'ECONNRESET')

    def test_backpressure_is_bounded(self):
        observed = self.probe('backpressure')
        self.assertIs(observed['saw_eagain'],True)
        self.assertEqual(observed['buffer_limit'],1048576)
        self.assertTrue(0<observed['bytes_accepted']<=1048576)

    def test_invalid_mode_rejected(self):
        result = command('probe','public-server')
        self.assertEqual(result.returncode,2)
        self.assertTrue(result.stderr)

    def test_missing_probe_mode_rejected(self):
        result = command('probe')
        self.assertEqual(result.returncode,2)
        self.assertTrue(result.stderr)

    def test_repeated_diagnostics_do_not_leave_children(self):
        for _ in range(4):
            observed = self.probe('half-close')
            self.assertEqual(observed['received'],'after-fin')

if __name__ == '__main__':
    unittest.main()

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
    def proxy(self, mode, expected_requests):
        channel = socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
        channel.bind(('127.0.0.1',0)); channel.settimeout(0.1)
        stop = threading.Event()
        seen,errors = [],[]
        def worker():
            deadline = time.monotonic()+3
            try:
                while not stop.is_set() and time.monotonic()<deadline:
                    try: data,peer = channel.recvfrom(2048)
                    except socket.timeout: continue
                    except OSError: break
                    seen.append(data)
                    if mode=='drop-first' and len(seen)==1: continue
                    if mode=='timeout': continue
                    if mode=='reorder': channel.sendto(struct.pack('!I',999)+b'wrong',peer)
                    channel.sendto(data,peer)
                    if mode=='duplicate': channel.sendto(data,peer)
                    if len(seen)>=expected_requests: break
            except BaseException as error: errors.append(error)
        thread = threading.Thread(target=worker)
        thread.start()
        def cleanup():
            stop.set(); thread.join(timeout=1); channel.close(); thread.join(timeout=1)
            self.assertFalse(thread.is_alive(),'proxy thread leaked')
            self.assertFalse(errors,errors)
        self.addCleanup(cleanup)
        return channel.getsockname()[1],seen

    def request(self,port,retries=0,payload='610062'):
        return command('request','--port',port,'--id',7,'--payload',payload,
                       '--timeout-ms',50,'--retries',retries)

    def test_datagram_boundaries_preserved(self):
        process,port = start_server(self,'--messages',2)
        with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as channel:
            channel.settimeout(2)
            for message in (struct.pack('!I',1)+b'A',struct.pack('!I',2)+b'BC'):
                channel.sendto(message,('127.0.0.1',port))
                self.assertEqual(channel.recvfrom(2048)[0],message)
        self.assertEqual(process.wait(timeout=3),0)

    def test_empty_application_payload_is_valid(self):
        port,_ = self.proxy('normal',1)
        result = self.request(port,payload='')
        self.assertEqual((result.returncode,result.stdout),(0,b'\n'))

    def test_first_drop_requires_same_id_retry(self):
        port,seen = self.proxy('drop-first',2)
        result = self.request(port,retries=2)
        self.assertEqual((result.returncode,result.stdout),(0,b'610062\n'))
        self.assertEqual(seen,[struct.pack('!I',7)+b'a\x00b']*2)

    def test_out_of_order_id_is_ignored(self):
        port,_ = self.proxy('reorder',1)
        result = self.request(port)
        self.assertEqual((result.returncode,result.stdout),(0,b'610062\n'))

    def test_duplicate_response_delivered_once(self):
        port,_ = self.proxy('duplicate',1)
        result = self.request(port)
        self.assertEqual((result.returncode,result.stdout),(0,b'610062\n'))

    def test_timeout_budget_and_attempt_limit(self):
        port,seen = self.proxy('timeout',3)
        result = self.request(port,retries=2)
        self.assertEqual(result.returncode,3)
        self.assertIn(b'TIMEOUT',result.stderr)
        self.assertEqual(len(seen),3)

    def test_truncated_datagram_discarded(self):
        process,port = start_server(self,'--messages',1,'--max-datagram',8)
        with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as channel:
            channel.settimeout(0.2)
            channel.sendto(struct.pack('!I',7)+b'x'*20,('127.0.0.1',port))
            self.assertEqual(process.wait(timeout=3),0)
            with self.assertRaises(socket.timeout): channel.recvfrom(2048)
        self.assertIn(b'TRUNCATED',process.stderr.read())

    def test_invalid_retry_limit_rejected(self):
        result = command('request','--port',1,'--id',7,'--payload','00','--timeout-ms',50,'--retries',99)
        self.assertEqual(result.returncode,2)
        self.assertTrue(result.stderr)

if __name__ == '__main__':
    unittest.main()

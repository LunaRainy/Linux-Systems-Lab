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
    def test_binary_echo_with_partial_io(self):
        process,port = start_server(self,'--max-connections',1,'--io-chunk',3)
        payload = bytes(range(256))*32
        with socket.create_connection(('127.0.0.1',port),timeout=2) as channel:
            channel.sendall(payload)
            channel.shutdown(socket.SHUT_WR)
            self.assertEqual(recv_exact(channel,len(payload)),payload)
            self.assertEqual(channel.recv(1),b'')
        self.assertEqual(process.wait(timeout=3),0)

    def test_empty_connection_half_close(self):
        process,port = start_server(self,'--max-connections',1)
        with socket.create_connection(('127.0.0.1',port),timeout=2) as channel:
            channel.shutdown(socket.SHUT_WR)
            self.assertEqual(channel.recv(1),b'')
        self.assertEqual(process.wait(timeout=3),0)

    def test_repeated_connections_do_not_close_listener(self):
        process,port = start_server(self,'--max-connections',3)
        for payload in (b'first',b'second',b'third'):
            with socket.create_connection(('127.0.0.1',port),timeout=2) as channel:
                channel.sendall(payload)
                channel.shutdown(socket.SHUT_WR)
                self.assertEqual(recv_exact(channel,len(payload)),payload)
        self.assertEqual(process.wait(timeout=3),0)

    def test_client_handles_fragmented_peer_writes(self):
        with socket.socket() as listener:
            listener.bind(('127.0.0.1',0)); listener.listen(1); listener.settimeout(3)
            errors = []
            def peer():
                try:
                    with listener.accept()[0] as channel:
                        channel.settimeout(2)
                        while True:
                            data = channel.recv(17)
                            if not data: break
                            for offset in range(0,len(data),2): channel.sendall(data[offset:offset+2])
                except BaseException as error: errors.append(error)
            thread = threading.Thread(target=peer)
            thread.start()
            try:
                payload = b'a\x00b'*1000
                result = command('connect','--port',listener.getsockname()[1],'--io-chunk',7,input=payload)
                self.assertEqual((result.returncode,result.stdout),(0,payload),result.stderr)
            finally:
                listener.close(); thread.join(timeout=4)
            self.assertFalse(thread.is_alive())
            self.assertFalse(errors,errors)

    def test_client_connection_refused_is_error(self):
        with socket.socket() as reserved:
            reserved.bind(('127.0.0.1',0))
            result = command('connect','--port',reserved.getsockname()[1],input=b'')
        self.assertEqual(result.returncode,2)
        self.assertTrue(result.stderr)

    def test_invalid_connection_limit_rejected(self):
        result = command('serve','--port',0,'--max-connections',0)
        self.assertEqual(result.returncode,2)
        self.assertTrue(result.stderr)

    def test_midstream_reset_does_not_kill_server(self):
        process,port = start_server(self,'--max-connections',2)
        with socket.create_connection(('127.0.0.1',port),timeout=2) as channel:
            channel.setsockopt(socket.SOL_SOCKET,socket.SO_LINGER,struct.pack('ii',1,0))
            channel.sendall(b'interrupted')
        with socket.create_connection(('127.0.0.1',port),timeout=2) as channel:
            channel.sendall(b'healthy'); channel.shutdown(socket.SHUT_WR)
            self.assertEqual(recv_exact(channel,7),b'healthy')
        self.assertEqual(process.wait(timeout=3),0)

if __name__ == '__main__':
    unittest.main()

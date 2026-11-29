"""Scripted loopback peer for auxiliary tests only; never a Taskd implementation."""
import json
import socket
import struct
import threading

def response(status,payload=b''):
    return struct.pack('!I',len(payload)+1)+bytes([status])+payload

def stats_payload():
    result={key:0 for key in ('uptime_ms','current_connections','total_connections','queue_length',
        'accepted_tasks','completed_tasks','failed_tasks','rejected_tasks','timed_out_tasks','bytes_received','bytes_sent')}
    result.update(workers=['idle'],latency_us=dict(count=0,sum=0,min=0,max=0))
    return json.dumps(result).encode()

def normal(opcode,payload,index):
    if opcode==1: return response(0,b'PONG')
    if opcode==2: return response(0,payload)
    if opcode==3: return response(0,str(len(payload)).encode())
    if opcode==4 and payload==b'hello': return response(0,b'a430d84680aabd0b')
    if opcode==5: return response(0,stats_payload())
    return response(1)

class Peer:
    def __init__(self,handler=normal,fragment=0):
        self.handler=handler
        self.fragment=fragment
        self.stop=threading.Event()
        self.listener=socket.socket()
        self.listener.bind(('127.0.0.1',0))
        self.listener.listen(128)
        self.listener.settimeout(.1)
        self.port=self.listener.getsockname()[1]
        self.channels=[]
        self.workers=[]
        self.requests=[]
        self.lock=threading.Lock()
        self.acceptor=threading.Thread(target=self.accept)

    def __enter__(self):
        self.acceptor.start()
        return self

    def accept(self):
        while not self.stop.is_set():
            try: channel,_=self.listener.accept()
            except socket.timeout: continue
            except OSError: break
            channel.settimeout(.1)
            with self.lock:
                self.channels.append(channel)
                worker=threading.Thread(target=self.serve,args=(channel,))
                self.workers.append(worker)
            worker.start()

    def receive(self,channel,size):
        data=bytearray()
        while len(data)<size and not self.stop.is_set():
            try: block=channel.recv(size-len(data))
            except socket.timeout: continue
            if not block: return None
            data.extend(block)
        return bytes(data) if len(data)==size else None

    def serve(self,channel):
        try:
            for index in range(100000):
                header=self.receive(channel,4)
                if header is None: break
                length=struct.unpack('!I',header)[0]
                if not 1<=length<=65536: break
                body=self.receive(channel,length)
                if body is None: break
                with self.lock: self.requests.append((body[0],body[1:]))
                wire=self.handler(body[0],body[1:],index)
                if wire is None:
                    self.stop.wait(1)
                    break
                if self.fragment:
                    for offset in range(0,len(wire),self.fragment): channel.sendall(wire[offset:offset+self.fragment])
                else: channel.sendall(wire)
        except OSError:
            pass
        finally:
            channel.close()

    def __exit__(self,*unused):
        self.stop.set()
        self.listener.close()
        self.acceptor.join(timeout=2)
        with self.lock: workers=list(self.workers)
        for worker in workers: worker.join(timeout=2)
        if self.acceptor.is_alive() or any(worker.is_alive() for worker in workers):
            raise RuntimeError('scripted peer did not release its threads')

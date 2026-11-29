#!/usr/bin/env python3
"""Bounded Python loopback harness; measures this driver, not a C server benchmark."""
import argparse
import json
import platform
import socket
import statistics
import subprocess
import threading
import time

def receive_exact(channel,size):
    data=bytearray()
    while len(data)<size:
        part=channel.recv(size-len(data))
        if not part: raise RuntimeError('early EOF')
        data.extend(part)
    return bytes(data)

def echo_peer(listener,count,errors):
    try:
        with listener.accept()[0] as channel:
            channel.settimeout(3)
            for _ in range(count): channel.sendall(receive_exact(channel,64))
    except BaseException as error: errors.append(str(error))

def trial(count,nodelay):
    errors=[]
    with socket.socket() as listener:
        listener.bind(('127.0.0.1',0)); listener.listen(1); listener.settimeout(3)
        worker=threading.Thread(target=echo_peer,args=(listener,count,errors))
        worker.start()
        started=time.perf_counter()
        try:
            with socket.create_connection(listener.getsockname(),timeout=3) as channel:
                channel.setsockopt(socket.IPPROTO_TCP,socket.TCP_NODELAY,nodelay)
                payload=bytes(range(64))
                for _ in range(count):
                    channel.sendall(payload)
                    if receive_exact(channel,64)!=payload: raise RuntimeError('incorrect response')
        finally:
            worker.join(timeout=4)
        if worker.is_alive() or errors: raise RuntimeError(str(errors) or 'thread leak')
        return time.perf_counter()-started

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--binary',required=True)
    parser.add_argument('--count',type=int,default=1000)
    args=parser.parse_args()
    if not 1<=args.count<=100000: parser.error('count must be 1..100000')
    rows=[]
    for enabled in (0,1):
        result=subprocess.run([args.binary,'options','--reuseaddr','1','--keepalive','0',
            '--nodelay',str(enabled),'--sndbuf','4096','--rcvbuf','4096'],capture_output=True,text=True,timeout=5)
        if result.returncode: raise SystemExit('student option probe failed: '+result.stderr)
        observed=json.loads(result.stdout)
        if observed['nodelay']!=enabled: raise SystemExit('option readback mismatch')
        values=[trial(args.count,enabled) for _ in range(5)]
        rows.append(dict(nodelay=enabled,observed=observed,seconds=values,
                         median_seconds=statistics.median(values),min_seconds=min(values),max_seconds=max(values)))
    print(json.dumps(dict(environment=platform.platform(),driver='Python loopback 64-byte request/reply',
        requests_per_trial=args.count,repeats=5,results=rows),ensure_ascii=False,indent=2))
if __name__=='__main__': main()

#!/usr/bin/env python3
"""Local Taskd benchmark. Every successful response is checked against its request."""
from concurrent.futures import ThreadPoolExecutor
import argparse
import json
import math
import os
from pathlib import Path
import platform
import selectors
import signal
import struct
import subprocess
import sys
import tempfile
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'capstone/tools'))
from taskctl import Client

def percentile(values,fraction):
    if not values: return None
    ordered=sorted(values)
    return ordered[max(0,math.ceil(fraction*len(ordered))-1)]

def proc_snapshot(pid,proc_root=Path('/proc')):
    root=Path(proc_root)/str(pid)
    fields=(root/'stat').read_text().rsplit(')',1)[1].split()
    status={line.split(':',1)[0]:line.split(':',1)[1].split() for line in (root/'status').read_text().splitlines() if ':' in line}
    return dict(cpu_seconds=(int(fields[11])+int(fields[12]))/os.sysconf('SC_CLK_TCK'),
        rss_kib=int(status['VmRSS'][0]),peak_rss_kib=int(status['VmHWM'][0]),fd_count=len(list((root/'fd').iterdir())))

def measure(port,concurrency,requests,timeout=5,pid=None,max_seconds=60):
    if not 1<=concurrency<=128 or not concurrency<=requests<=1000000:
        raise ValueError('invalid concurrency/request budget')
    if not 0.01<=timeout<=60 or not 1<=max_seconds<=300:
        raise ValueError('invalid timeout/run budget')
    clients=[]
    setup=time.perf_counter()
    try:
        for _ in range(concurrency): clients.append(Client(port=port,timeout=timeout).open())
        setup_seconds=time.perf_counter()-setup
        before=proc_snapshot(pid) if pid is not None else None
        started=time.perf_counter()
        deadline=time.monotonic()+max_seconds
        def worker(index):
            latencies=[]
            failures=abandoned=0
            error=None
            ordinals=range(index,requests,concurrency)
            for offset,ordinal in enumerate(ordinals):
                remaining=deadline-time.monotonic()
                if remaining<0.01:
                    abandoned+=len(ordinals)-offset
                    failures+=len(ordinals)-offset
                    error='run deadline reached'
                    break
                client=clients[index]
                client.timeout=min(timeout,remaining)
                payload=struct.pack('!Q',ordinal)+b'x'*24
                tick=time.perf_counter_ns()
                try: client.perform('echo',payload)
                except (OSError,ValueError) as problem:
                    failures+=len(ordinals)-offset
                    abandoned+=len(ordinals)-offset-1
                    error=str(problem)[:512]
                    break
                latencies.append((time.perf_counter_ns()-tick)/1000000)
            return latencies,failures,abandoned,error
        with ThreadPoolExecutor(max_workers=concurrency) as executor:
            rows=list(executor.map(worker,range(concurrency)))
        elapsed=time.perf_counter()-started
        after=proc_snapshot(pid) if pid is not None else None
        values=[value for row in rows for value in row[0]]
        failures=sum(row[1] for row in rows)
        cpu=(after['cpu_seconds']-before['cpu_seconds'])/elapsed*100 if before is not None else None
        return dict(concurrency=concurrency,planned_requests=requests,correct_responses=len(values),
            failed_requests=failures,abandoned_requests=sum(row[2] for row in rows),
            failure_rate=failures/requests,setup_seconds=setup_seconds,elapsed_seconds=elapsed,
            requests_per_second=len(values)/elapsed,mean_latency_ms=sum(values)/len(values) if values else None,
            p50_latency_ms=percentile(values,.50),p95_latency_ms=percentile(values,.95),
            p99_latency_ms=percentile(values,.99),max_latency_ms=max(values) if values else None,
            cpu_percent=cpu,peak_rss_kib=after['peak_rss_kib'] if after else None,
            active_fd_count=after['fd_count'] if after else None,
            resource_source='/proc/PID/stat,status,fd; VmHWM is process lifetime peak' if after else 'not supplied: --server-pid required',
            errors=[row[3] for row in rows if row[3]])
    finally:
        for client in clients: client.close()

def child_limits():
    import resource
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    resource.setrlimit(resource.RLIMIT_FSIZE,(16777216,16777216))

class Server:
    def __init__(self,binary,config,extra_args=()):
        self.log=tempfile.TemporaryFile()
        self.process=subprocess.Popen([str(binary),'--config',str(config),'--port','0',*map(str,extra_args)],
            stdout=subprocess.PIPE,stderr=self.log,start_new_session=True,preexec_fn=child_limits)

    def ready(self):
        data=bytearray()
        deadline=time.monotonic()+5
        with selectors.DefaultSelector() as selector:
            selector.register(self.process.stdout,selectors.EVENT_READ)
            while b'\n' not in data and len(data)<1024:
                remaining=deadline-time.monotonic()
                if remaining<=0 or not selector.select(remaining):
                    raise RuntimeError('Taskd did not become ready within 5 seconds')
                block=os.read(self.process.stdout.fileno(),1024-len(data))
                if not block: break
                data.extend(block)
        line=bytes(data).splitlines()[0].split() if data else []
        if len(line)!=3 or line[:2]!=[b'READY',b'127.0.0.1']:
            self.log.seek(0)
            raise RuntimeError('Taskd readiness failed (core may be NOT_IMPLEMENTED): '+self.log.read(4096).decode(errors='replace'))
        port=int(line[2])
        if not 1<=port<=65535: raise RuntimeError('invalid READY port')
        return port

    def close(self):
        if self.process.poll() is None:
            self.process.send_signal(signal.SIGTERM)
            try: self.process.wait(timeout=6)
            except subprocess.TimeoutExpired:
                os.killpg(self.process.pid,signal.SIGKILL)
                self.process.wait(timeout=2)
        self.process.stdout.close()
        self.log.close()

def scales(value):
    try: result=[int(part) for part in value.split(',')]
    except ValueError as error: raise argparse.ArgumentTypeError('expected comma-separated client counts') from error
    if not result or len(set(result))!=len(result) or any(not 1<=number<=128 for number in result):
        raise argparse.ArgumentTypeError('client counts must be unique integers 1..128')
    return result

def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--server',type=Path,help='own and stop a fresh server per scale (recommended)')
    parser.add_argument('--config',type=Path,default=Path(__file__).resolve().parents[1]/'capstone/config.ini')
    parser.add_argument('--port',type=int,default=9090)
    parser.add_argument('--server-pid',type=int)
    parser.add_argument('--concurrency',type=scales,default=scales('1,8,32,64,128'))
    parser.add_argument('--requests',type=int,default=10000)
    parser.add_argument('--timeout',type=float,default=5)
    parser.add_argument('--max-seconds',type=float,default=60)
    parser.add_argument('--output',type=Path)
    args=parser.parse_args(argv)
    if not 10000<=args.requests<=1000000: parser.error('requests must be 10000..1000000 per scale')
    report=dict(schema=1,environment=platform.platform(),logical_cpus=os.cpu_count(),
        client_driver='Python validated 32-byte ECHO, persistent loopback connections',
        server_binary=str(args.server) if args.server else None,results=[],errors=[])
    for concurrency in args.concurrency:
        server=None
        try:
            port,pid=args.port,args.server_pid
            if args.server:
                server=Server(args.server,args.config)
                port,pid=server.ready(),server.process.pid
            report['results'].append(measure(port,concurrency,args.requests,args.timeout,pid,args.max_seconds))
        except (OSError,ValueError,RuntimeError,subprocess.SubprocessError) as error:
            report['errors'].append(dict(concurrency=concurrency,error=str(error)))
            break
        finally:
            if server is not None: server.close()
    output=json.dumps(report,ensure_ascii=False,indent=2)+'\n'
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(output,encoding='utf-8')
    print(output,end='')
    return int(bool(report['errors']) or any(row['failed_requests'] for row in report['results']))

if __name__=='__main__': raise SystemExit(main())

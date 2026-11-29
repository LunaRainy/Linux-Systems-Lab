#!/usr/bin/env python3
"""Bounded loopback Taskd client and independent protocol oracle (not the C server)."""
from __future__ import annotations
import argparse
from enum import IntEnum
import json
import math
import socket
import struct
import sys
import time

MAX_FRAME=65536

class Opcode(IntEnum):
    PING=1
    ECHO=2
    COUNT=3
    HASH=4
    STATS=5

class Status(IntEnum):
    OK=0
    BAD_OPCODE=1
    BAD_LENGTH=2
    BUSY=3
    TIMEOUT=4
    INTERNAL=5
    SHUTDOWN=6
    BAD_ARGUMENT=7

class ProtocolError(ValueError):
    """A peer response failed the published wire contract or operation oracle."""

class RemoteError(ProtocolError):
    def __init__(self,status,payload):
        self.status=Status(status)
        self.payload=payload
        super().__init__(self.status.name+': '+payload.decode('utf-8',errors='replace'))

def frame(tag,payload=b''):
    if type(tag) is not int and not isinstance(tag,IntEnum):
        raise ProtocolError('tag must be a byte integer')
    if not 0<=tag<=255 or not isinstance(payload,bytes):
        raise ProtocolError('invalid tag/payload type')
    length=1+len(payload)
    if length>MAX_FRAME:
        raise ProtocolError('frame body exceeds 65536 bytes')
    return struct.pack('!I',length)+bytes([tag])+payload

def read_exact(channel,length,deadline):
    data=bytearray()
    while len(data)<length:
        remaining=deadline-time.monotonic()
        if remaining<=0: raise TimeoutError('response deadline exceeded')
        channel.settimeout(remaining)
        block=channel.recv(length-len(data))
        if not block: raise ProtocolError('truncated response')
        data.extend(block)
    return bytes(data)

def read_response(channel,deadline):
    length=struct.unpack('!I',read_exact(channel,4,deadline))[0]
    if not 1<=length<=MAX_FRAME:
        raise ProtocolError('response length must be 1..65536')
    body=read_exact(channel,length,deadline)
    try: status=Status(body[0])
    except ValueError as error: raise ProtocolError('unknown response status') from error
    if status!=Status.OK: raise RemoteError(status,body[1:])
    return body[1:]

def fnv1a64(payload):
    value=14695981039346656037
    for byte in payload:
        value=((value^byte)*1099511628211)&0xffffffffffffffff
    return f'{value:016x}'.encode('ascii')

def validate_stats(payload):
    try: stats=json.loads(payload.decode('utf-8'))
    except (UnicodeError,json.JSONDecodeError) as error: raise ProtocolError('STATS is not UTF-8 JSON') from error
    counters=('uptime_ms','current_connections','total_connections','queue_length','accepted_tasks',
        'completed_tasks','failed_tasks','rejected_tasks','timed_out_tasks','bytes_received','bytes_sent')
    if not isinstance(stats,dict) or any(type(stats.get(key)) is not int or stats[key]<0 for key in counters):
        raise ProtocolError('STATS has missing/invalid counters')
    workers=stats.get('workers')
    if (not isinstance(workers,list) or not 1<=len(workers)<=32 or
        any(state not in ('idle','busy','stopping','stopped') for state in workers)):
        raise ProtocolError('STATS has invalid worker states')
    latency=stats.get('latency_us')
    if (not isinstance(latency,dict) or any(type(latency.get(key)) is not int or latency[key]<0
        for key in ('count','sum','min','max'))):
        raise ProtocolError('STATS has invalid latency counters')
    return stats

class Client:
    def __init__(self,host='127.0.0.1',port=9090,timeout=5):
        if host!='127.0.0.1': raise ValueError('only 127.0.0.1 is supported')
        if type(port) is not int or not 1<=port<=65535: raise ValueError('port must be 1..65535')
        if not isinstance(timeout,(int,float)) or not math.isfinite(timeout) or not 0.01<=timeout<=60:
            raise ValueError('timeout must be 0.01..60 seconds')
        self.host,self.port,self.timeout=host,port,timeout
        self.channel=None

    def open(self):
        if self.channel is not None: raise ProtocolError('client is already connected')
        self.channel=socket.create_connection((self.host,self.port),timeout=self.timeout)
        return self

    def close(self):
        if self.channel is not None:
            self.channel.close()
            self.channel=None

    def __enter__(self):
        return self.open()

    def __exit__(self,*unused):
        self.close()

    def exchange(self,opcode,payload=b''):
        if self.channel is None: raise ProtocolError('client is not connected')
        wire=frame(opcode,payload)
        deadline=time.monotonic()+self.timeout
        try:
            self.channel.settimeout(self.timeout)
            self.channel.sendall(wire)
            return read_response(self.channel,deadline)
        except (OSError,ProtocolError):
            self.close()
            raise

    def perform(self,command,payload=b''):
        commands={'ping':Opcode.PING,'echo':Opcode.ECHO,'count':Opcode.COUNT,'hash':Opcode.HASH,'stats':Opcode.STATS}
        if command not in commands: raise ValueError('unknown command')
        if command in ('ping','stats') and payload: raise ValueError(command+' requires an empty payload')
        output=self.exchange(commands[command],payload)
        expected={'ping':b'PONG','echo':payload,'count':str(len(payload)).encode('ascii'),'hash':fnv1a64(payload)}
        if command=='stats': validate_stats(output)
        elif output!=expected[command]:
            self.close()
            raise ProtocolError(command+' response does not match independent oracle')
        return output

def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--host',default='127.0.0.1')
    parser.add_argument('--port',type=int,default=9090)
    parser.add_argument('--timeout',type=float,default=5)
    parser.add_argument('--payload-hex',help='binary payload, mutually exclusive with text')
    parser.add_argument('command',choices=('ping','echo','count','hash','stats'))
    parser.add_argument('text',nargs='?')
    args=parser.parse_args(argv)
    try:
        if args.payload_hex is not None and args.text is not None: raise ValueError('choose text or --payload-hex')
        payload=bytes.fromhex(args.payload_hex) if args.payload_hex is not None else (args.text or '').encode('utf-8')
        with Client(args.host,args.port,args.timeout) as client:
            result=client.perform(args.command,payload)
        sys.stdout.buffer.write(result)
        if args.command!='echo': sys.stdout.buffer.write(b'\n')
        sys.stdout.buffer.flush()
        return 0
    except ValueError as error:
        print('taskctl: '+str(error),file=sys.stderr)
        return 1 if isinstance(error,ProtocolError) else 2
    except OSError as error:
        print('taskctl: '+str(error),file=sys.stderr)
        return 1

if __name__=='__main__': raise SystemExit(main())

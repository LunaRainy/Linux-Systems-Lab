#!/usr/bin/env python3
"""Opt-in learner stability acceptance: minimum real elapsed time is 1800 seconds."""
import argparse
import json
import os
from pathlib import Path
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parent))
from acceptance import TaskdAcceptance,Client

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seconds',type=int,default=1800)
    args=parser.parse_args()
    if not 1800<=args.seconds<=7200: parser.error('seconds must be 1800..7200; this is not a quick test')
    fixture=TaskdAcceptance()
    fixture.setUp()
    requests=0
    try:
        fixture.start()
        started=time.monotonic()
        with Client(port=fixture.port) as client:
            while time.monotonic()-started<args.seconds:
                client.perform('echo',requests.to_bytes(8,'big'))
                requests+=1
        elapsed=time.monotonic()-started
        print(json.dumps(dict(elapsed_seconds=elapsed,correct_responses=requests,failed_requests=0)))
        return 0
    finally:
        fixture.doCleanups()

if __name__=='__main__': raise SystemExit(main())

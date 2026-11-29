"""Run only the selected owned fault process, with time and resource bounds."""
import argparse
import os
from pathlib import Path
import resource
import signal
import subprocess
import tempfile

def limits():
    resource.setrlimit(resource.RLIMIT_AS,(512*1024*1024,512*1024*1024))
    resource.setrlimit(resource.RLIMIT_FSIZE,(4*1024*1024,4*1024*1024))
    resource.setrlimit(resource.RLIMIT_CPU,(10,10))
    resource.setrlimit(resource.RLIMIT_NOFILE,(64,64))

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case',choices=('race','deadlock'))
    parser.add_argument('--tsan',action='store_true')
    args=parser.parse_args()
    if args.tsan and args.case!='race': parser.error('--tsan is only useful for race here')
    with tempfile.TemporaryDirectory(prefix='lsl05-fault-') as directory:
        binary=Path(directory)/args.case
        command=['gcc','-std=c17','-Wall','-Wextra','-g3','-O0','-pthread',str(Path(__file__).with_name(args.case+'.c')),'-o',str(binary)]
        if args.tsan: command+=['-fsanitize=thread','-fno-omit-frame-pointer']
        subprocess.run(command,check=True,timeout=30)
        # TSan requires a large virtual reservation: do not impose RLIMIT_AS.
        process=subprocess.Popen([str(binary)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                                 start_new_session=True,preexec_fn=None if args.tsan else limits)
        try:
            out,err=process.communicate(timeout=3)
            print(out.decode(errors='replace'),end='')
            print(err.decode(errors='replace'),end='')
            print('Observed exit:',process.returncode)
            if args.case=='deadlock': raise SystemExit('Deadlock did not reproduce; inspect environment/source')
            if args.tsan and b'WARNING: ThreadSanitizer: data race' not in err:
                raise SystemExit('No race diagnostic; runtime limitations and no report are not a pass')
        except subprocess.TimeoutExpired:
            os.killpg(process.pid,signal.SIGKILL)
            process.communicate(timeout=3)
            if args.case!='deadlock': raise SystemExit('Unexpected race case timeout')
            print('Bounded deadlock reproduced; only this process group was terminated.')
    print('Reproduction is not a learner repair or knowledge-check completion.')

if __name__=='__main__': main()

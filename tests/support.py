"""Bounded Linux-only test subprocesses. Never signal an unrelated process."""
import os
import math
import resource
import selectors
import signal
import subprocess
import time


def limits(*, sanitized=False):
    os.setsid()
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    resource.setrlimit(resource.RLIMIT_CPU, (15, 16))
    resource.setrlimit(resource.RLIMIT_FSIZE, (16 * 1024 * 1024, 16 * 1024 * 1024))
    resource.setrlimit(resource.RLIMIT_NOFILE, (256, 256))
    resource.setrlimit(resource.RLIMIT_NPROC, (128, 128))
    if not sanitized:
        resource.setrlimit(resource.RLIMIT_AS, (512 * 1024 * 1024, 512 * 1024 * 1024))


class OutputLimitExceeded(subprocess.SubprocessError):
    """The test child exceeded its combined stdout/stderr budget."""


def run_bounded(argv, *, timeout=10, cwd=None, input=None, env=None, sanitized=False,
                max_output=16*1024*1024):
    # Call this helper only from a single-threaded test orchestrator. POSIX
    # preexec_fn cannot safely run Python after fork in a multithreaded parent.
    if timeout <= 0 or not math.isfinite(timeout) or type(max_output) is not int or max_output <= 0:
        raise ValueError('timeout and output limit must be positive')
    if input is not None and not isinstance(input,(bytes,bytearray)):
        raise TypeError('binary test input must be bytes or bytearray')
    output = {'stdout': bytearray(), 'stderr': bytearray()}
    pending = memoryview(input or b'')
    deadline = time.monotonic()+timeout
    selector = None
    process = subprocess.Popen(argv, cwd=cwd, env=env,
                               stdin=subprocess.PIPE if input is not None else subprocess.DEVNULL,
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               preexec_fn=lambda: limits(sanitized=sanitized))
    try:
        selector = selectors.DefaultSelector()
        for name in ('stdout','stderr'):
            stream = getattr(process,name)
            os.set_blocking(stream.fileno(),False)
            selector.register(stream,selectors.EVENT_READ,name)
        if pending:
            os.set_blocking(process.stdin.fileno(),False)
            selector.register(process.stdin,selectors.EVENT_WRITE,'stdin')
        elif process.stdin is not None:
            process.stdin.close()
        while selector.get_map():
            remaining = deadline-time.monotonic()
            if remaining <= 0:
                raise subprocess.TimeoutExpired(argv,timeout)
            for key,_ in selector.select(remaining):
                if key.data == 'stdin':
                    try:
                        pending=pending[os.write(key.fd,pending[:65536]):]
                    except (BrokenPipeError,ConnectionResetError):
                        pending=pending[:0]
                    except BlockingIOError:
                        continue
                    if not pending:
                        selector.unregister(key.fileobj)
                        key.fileobj.close()
                else:
                    budget=max_output-sum(map(len,output.values()))
                    try:
                        chunk=os.read(key.fd,min(65536,budget+1))
                    except BlockingIOError:
                        continue
                    if not chunk:
                        selector.unregister(key.fileobj)
                        key.fileobj.close()
                    else:
                        output[key.data].extend(chunk)
                        if sum(map(len,output.values())) > max_output:
                            raise OutputLimitExceeded(f'child stdout/stderr exceeded {max_output} bytes')
        process.wait(timeout=max(0,deadline-time.monotonic()))
        return subprocess.CompletedProcess(argv,process.returncode,bytes(output['stdout']),bytes(output['stderr']))
    except subprocess.TimeoutExpired:
        raise subprocess.TimeoutExpired(argv,timeout,output=bytes(output['stdout']),stderr=bytes(output['stderr'])) from None
    finally:
        if selector is not None:
            selector.close()
        # A descendant may outlive a successfully exited parent. Session ownership
        # is ours; kill only that process group, even on a normal parent exit.
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        process.wait(timeout=3)
        for stream in (process.stdin,process.stdout,process.stderr):
            if stream is not None:
                stream.close()

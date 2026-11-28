"""Bounded Linux-only test subprocesses. Never signal an unrelated process."""
import os
import resource
import signal
import subprocess


def limits(*, sanitized=False):
    os.setsid()
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    resource.setrlimit(resource.RLIMIT_CPU, (15, 16))
    resource.setrlimit(resource.RLIMIT_FSIZE, (16 * 1024 * 1024, 16 * 1024 * 1024))
    resource.setrlimit(resource.RLIMIT_NOFILE, (256, 256))
    resource.setrlimit(resource.RLIMIT_NPROC, (128, 128))
    if not sanitized:
        resource.setrlimit(resource.RLIMIT_AS, (512 * 1024 * 1024, 512 * 1024 * 1024))


def run_bounded(argv, *, timeout=10, cwd=None, input=None, env=None, sanitized=False):
    # Call this helper only from a single-threaded test orchestrator. POSIX
    # preexec_fn cannot safely run Python after fork in a multithreaded parent.
    process = subprocess.Popen(argv, cwd=cwd, env=env, stdin=subprocess.PIPE,
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               preexec_fn=lambda: limits(sanitized=sanitized))
    try:
        out, err = process.communicate(input=input, timeout=timeout)
        return subprocess.CompletedProcess(argv, process.returncode, out, err)
    except subprocess.TimeoutExpired:
        os.killpg(process.pid, signal.SIGKILL)
        process.communicate()
        raise
    finally:
        # A descendant may outlive a successfully exited parent. Session ownership
        # is ours; kill only that process group, even on a normal parent exit.
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        process.wait()

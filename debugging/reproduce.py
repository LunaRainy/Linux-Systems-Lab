"""Bounded, isolated fault observations; never certifies learner repairs."""
import argparse
import ctypes
import json
import os
from pathlib import Path
import re
import resource
import selectors
import shutil
import signal
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ("plain", "gdb", "asan", "ubsan", "tsan", "valgrind", "strace")


def catalog(root=ROOT):
    entries = json.loads((root / "debugging/cases.json").read_text(encoding="utf-8"))
    result = {}
    for case in entries:
        required = {"id", "source", "target", "tool", "timeout_seconds", "max_memory_mib",
                    "max_threads", "max_processes", "max_output_kib", "expected"}
        if not isinstance(case, dict) or not required.issubset(case):
            raise ValueError("fault entry lacks required metadata")
        ident = case["id"]
        source = (root / case["source"]).resolve()
        if not re.fullmatch(r"f[0-9]{2}-[a-z-]+", ident) or ident in result:
            raise ValueError("invalid or duplicate fault id")
        if not source.is_relative_to(root.resolve()) or not source.is_file():
            raise ValueError("fault source must exist within this repository")
        if case["tool"] not in TOOLS:
            raise ValueError("unknown fault tool")
        for key in ("timeout_seconds", "max_memory_mib", "max_threads", "max_processes", "max_output_kib"):
            if type(case[key]) is not int or case[key] <= 0:
                raise ValueError("positive resource limit required: " + key)
        result[ident] = case
    if not result:
        raise ValueError("empty fault catalog")
    return result


def child_limits(sanitized, case):
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    resource.setrlimit(resource.RLIMIT_NOFILE, (128, 128))
    resource.setrlimit(resource.RLIMIT_FSIZE, (4 * 1024 * 1024,) * 2)
    resource.setrlimit(resource.RLIMIT_STACK, (2 * 1024 * 1024,) * 2)
    resource.setrlimit(resource.RLIMIT_CPU, (case["timeout_seconds"] + 1,) * 2)
    # Sanitizers reserve huge virtual ranges. Their resident memory is bounded
    # by the supervisor; virtual reservation is not charged as real RAM.
    if not sanitized:
        resource.setrlimit(resource.RLIMIT_AS, (case["max_memory_mib"] * 1024 * 1024,) * 2)


def process_identity(pid):
    """Linux start-time identity prevents signaling a reused PID."""
    try:
        fields = (Path("/proc") / str(pid) / "stat").read_text().rsplit(")", 1)[1].split()
        return int(fields[19])
    except (FileNotFoundError, ProcessLookupError):
        return None


def direct_children():
    children = set()
    for task in (Path("/proc") / str(os.getpid()) / "task").iterdir():
        try:
            children.update(map(int, (task / "children").read_text().split()))
        except (FileNotFoundError, ProcessLookupError):
            pass
    return children


def set_subreaper(enabled):
    libc = ctypes.CDLL(None, use_errno=True)
    old = ctypes.c_int()
    if libc.prctl(37, ctypes.byref(old), 0, 0, 0) != 0 or libc.prctl(36, int(enabled), 0, 0, 0) != 0:
        raise OSError(ctypes.get_errno(), "prctl child subreaper")
    return bool(old.value)


def signal_owned(pid, identity):
    if identity is not None and process_identity(pid) == identity:
        try:
            os.kill(pid, signal.SIGKILL)
        except ProcessLookupError:
            pass


def owned_usage(pid, proc_root=Path("/proc"), identities=None):
    """Inspect only the root process and descendants it created."""
    pending, seen = [pid], set()
    rss_kib = threads = 0
    while pending:
        current = pending.pop()
        if current in seen:
            continue
        base = proc_root / str(current)
        try:
            status = (base / "status").read_text()
            task_ids = list((base / "task").iterdir())
        except (FileNotFoundError, ProcessLookupError):
            continue
        seen.add(current)
        if identities is not None:
            identity = process_identity(current)
            if identity is not None:
                identities[current] = identity
        match = re.search(r"^VmRSS:\s+(\d+)\s+kB", status, re.M)
        rss_kib += int(match[1]) if match else 0
        threads += len(task_ids)
        for task in task_ids:
            try:
                pending.extend(map(int, (task / "children").read_text().split()))
            except (FileNotFoundError, ProcessLookupError):
                pass
    return rss_kib, threads, len(seen)


def observe(command, case, sanitized=False):
    # An isolated, single-threaded orchestrator has no other children. Temporary
    # subreaper status adopts even descendants that setsid then outlive a parent.
    # No unrelated child is signaled or accidentally reaped with waitpid(-1).
    if direct_children():
        raise ValueError("isolated fault supervisor requires no pre-existing children")
    prior_subreaper = set_subreaper(True)
    identities = {}
    try:
        process = subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE, start_new_session=True,
                                   preexec_fn=lambda: child_limits(sanitized, case))
    except BaseException:
        set_subreaper(prior_subreaper)
        raise
    selector = selectors.DefaultSelector()
    selector.register(process.stdout, selectors.EVENT_READ, "stdout")
    selector.register(process.stderr, selectors.EVENT_READ, "stderr")
    output = {"stdout": bytearray(), "stderr": bytearray()}
    deadline = time.monotonic() + case["timeout_seconds"]
    termination = "exit"
    peak_rss = 0
    try:
        while selector.get_map():
            if time.monotonic() >= deadline:
                termination = "timeout"
                break
            rss = threads = processes = 0
            for child in direct_children():
                memory, count, descendants = owned_usage(child, identities=identities)
                rss += memory
                threads += count
                processes += descendants
            peak_rss = max(peak_rss, rss)
            if (rss > case["max_memory_mib"] * 1024 or threads > case["max_threads"] or
                    processes > case["max_processes"]):
                termination = "resource-limit"
                break
            for key, _ in selector.select(min(.05, max(0, deadline - time.monotonic()))):
                chunk = os.read(key.fileobj.fileno(), 4096)
                if not chunk:
                    selector.unregister(key.fileobj)
                    continue
                output[key.data].extend(chunk)
                if sum(map(len, output.values())) > case["max_output_kib"] * 1024:
                    termination = "output-limit"
                    break
            if termination != "exit":
                break
    finally:
        selector.close()
        # Discover/reap adopted children even if the root exited before the
        # first sample. Each signal checks starttime, independent of PGID/SID.
        cleanup_deadline = time.monotonic() + 3
        try:
            while True:
                children = direct_children()
                for child in children:
                    owned_usage(child, identities=identities)
                for pid, identity in list(identities.items()):
                    signal_owned(pid, identity)
                try:
                    process.wait(timeout=.05)
                except subprocess.TimeoutExpired:
                    pass
                for child in direct_children():
                    if child != process.pid:
                        try:
                            os.waitpid(child, os.WNOHANG)
                        except ChildProcessError:
                            pass
                if not direct_children():
                    break
                if time.monotonic() > cleanup_deadline:
                    raise ValueError("owned descendant cleanup did not finish")
        finally:
            set_subreaper(prior_subreaper)
            process.stdout.close()
            process.stderr.close()
    return dict(stdout=bytes(output["stdout"]), stderr=bytes(output["stderr"]),
                returncode=process.returncode, termination=termination, peak_rss_kib=peak_rss)


def build_case(case, tool, directory):
    sanitizer = tool if tool in ("asan", "ubsan", "tsan") else "none"
    compile_case = dict(case, timeout_seconds=30, max_processes=16)
    commands = (["cmake", "-S", str(ROOT / "debugging"), "-B", str(directory),
                 "-DCMAKE_BUILD_TYPE=Debug", "-DLSL_FAULT_SANITIZER=" + sanitizer],
                ["cmake", "--build", str(directory), "--target", case["target"], "--parallel", "2"])
    for command in commands:
        result = observe(command, compile_case)
        if result["returncode"] or result["termination"] != "exit":
            raise ValueError("fault CMake build failed: " +
                             (result["stdout"] + result["stderr"]).decode(errors="replace"))
    return Path(directory) / "debugging" / case["target"]


def diagnostic(case, tool, result):
    if result["termination"] in ("resource-limit", "output-limit"):
        return False
    if case["expected"] == "timeout":
        return result["termination"] == "timeout"
    text = (result["stdout"] + result["stderr"]).decode(errors="replace")
    if tool == "asan":
        return "ERROR: AddressSanitizer:" in text
    if tool == "ubsan":
        return "runtime error:" in text
    if tool == "tsan":
        return "WARNING: ThreadSanitizer: data race" in text
    if tool == "gdb":
        return result["returncode"] == 0 and "Program received signal" in text and "internal-error" not in text and "A fatal error internal to GDB" not in text
    if case["id"] == "f42-leak":
        return bool(re.search(r"definitely lost:\s+[1-9][0-9,]* bytes", text))
    if case["id"] == "f43-fd-leak":
        return "FILE DESCRIPTORS:" in text and "Open file descriptor" in text
    return result["termination"] == "exit" and "OBSERVATION:" in text


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", nargs="?")
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--tool", choices=TOOLS)
    parser.add_argument("--binary", type=Path, help="Reuse an existing nonsanitized CMake target for plain/gdb/valgrind/strace")
    args = parser.parse_args(argv)
    try:
        entries = catalog()
        if args.list:
            for case in entries.values():
                print(case["id"], case["tool"], case["symptom"])
            return 0
        if args.case not in entries:
            raise ValueError("select a valid case with --list")
        case = entries[args.case]
        tool = args.tool or case["tool"]
        if tool not in ("plain", "asan", "ubsan", "tsan") and shutil.which(tool) is None:
            raise ValueError("required diagnostic tool is unavailable: " + tool)
        with tempfile.TemporaryDirectory(prefix="lsl-fault-") as directory:
            sanitized = tool in ("asan", "ubsan", "tsan")
            if args.binary:
                if sanitized or not args.binary.is_file():
                    raise ValueError("--binary requires an existing nonsanitized diagnostic target")
                binary = args.binary.resolve()
            else:
                binary = build_case(case, tool, directory)
            command = [str(binary)]
            if tool == "gdb":
                command = ["gdb", "--batch", "-ex", "set backtrace limit 32", "-ex", "run", "-ex", "bt 32", "--args", *command]
            elif tool == "valgrind":
                command = ["valgrind", "--leak-check=full", "--track-fds=yes", "--error-exitcode=97", *command]
            elif tool == "strace":
                command = ["strace", "-f", "-c", *command]
            result = observe(command, case, sanitized or tool == "valgrind")
            print(result["stdout"].decode(errors="replace"), end="")
            print(result["stderr"].decode(errors="replace"), end="", file=sys.stderr)
            print(json.dumps(dict(case=case["id"], tool=tool, exit=result["returncode"],
                                  termination=result["termination"], sampled_peak_rss_kib=result["peak_rss_kib"])))
            if not diagnostic(case, tool, result):
                raise ValueError("expected evidence was not observed; initialization failure/no report is not a pass")
        print("Fault baseline observed; learner repair, report and knowledge checks remain uncompleted.")
        return 0
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        print("fault reproduction failed: " + str(error), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

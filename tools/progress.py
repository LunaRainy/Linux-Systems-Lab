#!/usr/bin/env python3
"""Local learning evidence. No command can declare a test passed without running it."""

from __future__ import annotations

import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
import tempfile
import time
from typing import Callable


SCHEMA = 1
MAX_OUTPUT = 16000
STATES = (
    "NOT_STARTED", "IN_PROGRESS", "TEST_FAILED", "TEST_PASSED",
    "REVIEW_PENDING", "COMPLETED",
)


class ProgressError(ValueError):
    """Invalid input or missing/corrupt learning evidence; never silently discarded."""


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def lab_id(value: str | int) -> str:
    text = str(value)
    if not re.fullmatch(r"[0-9]{1,2}", text) or not 1 <= int(text) <= 50:
        raise ProgressError("实验编号必须为 01–50")
    return f"{int(text):02d}"


def sha256_file(path: Path) -> str:
    try:
        digest = hashlib.sha256()
        with path.open("rb") as source:
            for block in iter(lambda: source.read(65536), b""):
                digest.update(block)
        return digest.hexdigest()
    except OSError as error:
        raise ProgressError(f"无法读取 {path}: {error}") from error


def atomic_write(path: Path, text: str) -> None:
    """Replace only the requested file. Failed writes leave its old contents intact."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", newline="\n", dir=path.parent,
            prefix=f".{path.name}.", delete=False,
        ) as stream:
            temporary = Path(stream.name)
            stream.write(text)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def run_acceptance(lab: Path, binary: Path, timeout: float) -> dict:
    """Own process group; on timeout terminate only this invocation and its children."""
    environment = os.environ.copy()
    environment["LSL_BINARY"] = str(binary)
    command = [sys.executable, "-m", "unittest", "discover", "-s",
               str(lab / "tests"), "-p", "acceptance.py", "-v"]
    started = time.monotonic()
    with subprocess.Popen(
        command, cwd=lab, env=environment, stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace",
        start_new_session=(os.name == "posix"),
    ) as process:
        timed_out = False
        try:
            output, _ = process.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:
            timed_out = True
            if os.name == "posix":
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass  # It exited between communicate's timeout and cancellation.
            else:
                process.kill()
            output, _ = process.communicate()
        matches = re.findall(r"Ran ([0-9]+) tests? in", output)
        count = int(matches[-1]) if matches else 0
        # An empty suite or skipped acceptance is not evidence that core tests pass.
        complete_suite = bool(re.search(r"^OK\s*$", output, re.MULTILINE))
        passed = process.returncode == 0 and count > 0 and not timed_out and complete_suite
        return {
            "passed": passed, "returncode": process.returncode,
            "test_count": count, "timed_out": timed_out,
            "duration_seconds": round(time.monotonic() - started, 6),
            "output": output[-MAX_OUTPUT:],
        }


class ProgressStore:
    """One repository's personal progress, saved only by explicit mutation commands.

    executor is an internal test seam. The public CLI exposes no test-result override.
    """

    def __init__(self, root: str | Path, executor: Callable = run_acceptance):
        self.root = Path(root).resolve()
        self.path = self.root / "progress" / "progress.json"
        self.lock_path = self.path.with_suffix(".lock")
        self.executor = executor
        self.catalog = self._discover()
        self.data = self._read()

    def _discover(self) -> dict:
        catalog = {}
        for metadata in sorted(self.root.glob("labs/phase*/lab*/lab.json")):
            try:
                item = json.loads(metadata.read_text(encoding="utf-8"))
                number = lab_id(item["id"])
                if number in catalog:
                    raise ProgressError(f"重复实验编号 {number}")
                if not isinstance(item["title"], str) or not item["title"].strip():
                    raise ProgressError(f"{metadata}: title 不能为空")
                if not re.fullmatch(r"[0-9]{2}", item["phase"]):
                    raise ProgressError(f"{metadata}: phase 应为两位数字")
                prerequisites = item.get("prerequisites", [])
                if not isinstance(prerequisites, list):
                    raise ProgressError(f"{metadata}: prerequisites 应为数组")
                item["prerequisites"] = [lab_id(value) for value in prerequisites]
                item["path"] = metadata.parent
                catalog[number] = item
            except (OSError, json.JSONDecodeError, KeyError, TypeError) as error:
                raise ProgressError(f"实验元数据无效 {metadata}: {error}") from error
        return dict(sorted(catalog.items()))

    def _read(self) -> dict:
        if not self.path.exists():
            return {"schema": SCHEMA, "labs": {}}
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            if (not isinstance(data, dict) or type(data.get("schema")) is not int
                    or data["schema"] != SCHEMA):
                raise ProgressError("进度文件 schema 不受支持；请保留原文件后迁移")
            if not isinstance(data.get("labs"), dict):
                raise ProgressError("进度文件 labs 必须为对象")
            for number, record in data["labs"].items():
                if lab_id(number) != number or not isinstance(record, dict):
                    raise ProgressError("进度条目格式无效")
                test = record.get("test")
                if test is not None and (
                    not isinstance(test, dict) or type(test.get("passed")) is not bool
                    or not isinstance(test.get("fingerprint"), str)
                    or not isinstance(test.get("binary"), str)
                    or not isinstance(test.get("binary_sha256"), str)
                ):
                    raise ProgressError(f"Lab {number} 测试证据格式无效")
                if not isinstance(record.get("notes", []), list):
                    raise ProgressError(f"Lab {number} 笔记格式无效")
                for note in record.get("notes", []):
                    if (not isinstance(note, dict) or not isinstance(note.get("timestamp"), str)
                            or not isinstance(note.get("text"), str)):
                        raise ProgressError(f"Lab {number} 笔记条目格式无效")
                for key in ("started_at", "completed_at", "knowledge_confirmed", "debug_confirmed"):
                    if key in record and not isinstance(record[key], str):
                        raise ProgressError(f"Lab {number} 的 {key} 时间格式无效")
                report = record.get("report")
                if report is not None and (
                    not isinstance(report, dict)
                    or any(not isinstance(report.get(key), str) for key in ("path", "sha256", "confirmed"))
                ):
                    raise ProgressError(f"Lab {number} 报告证据格式无效")
            return data
        except (OSError, json.JSONDecodeError) as error:
            raise ProgressError(f"无法读取进度文件；未覆盖原文件: {error}") from error

    @contextmanager
    def _locked(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        try:
            descriptor = os.open(self.lock_path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        except FileExistsError as error:
            raise ProgressError(f"进度文件正在写入；若上次意外终止，请核实后移除 {self.lock_path}") from error
        try:
            os.close(descriptor)
            self.data = self._read()
            yield
            atomic_write(self.path, json.dumps(self.data, ensure_ascii=False, indent=2) + "\n")
        finally:
            self.lock_path.unlink(missing_ok=True)

    def _lab(self, number: str | int) -> tuple[str, dict]:
        number = lab_id(number)
        if number not in self.catalog:
            raise ProgressError(f"实验 {number} 尚不存在于当前仓库")
        return number, self.catalog[number]

    def fingerprint(self, number: str | int) -> str:
        """Hash source, fixtures, tests and build inputs; exclude personal reports."""
        _, item = self._lab(number)
        lab = item["path"]
        paths = set()
        directories = [lab / "src", lab / "include", lab / "tests", lab / "fixtures",
                       lab.parent / "tests", self.root / "tests", self.root / "tools",
                       self.root / "common", self.root / "include", self.root / "cmake"]
        build_inputs = [lab / "lab.json", lab / "CMakeLists.txt", self.root / "CMakeLists.txt",
                        self.root / "CMakePresets.json"]
        if item["phase"] == "10":
            capstone = self.root / "capstone"
            directories.extend(capstone / name for name in
                               ("src", "include", "common", "tests", "tools", "cmake", "config"))
            build_inputs.extend(path for path in capstone.glob("*")
                                if path.is_file() and path.suffix != ".md")
        for directory in directories:
            if directory.exists():
                paths.update(path for path in directory.rglob("*") if path.is_file()
                             and "__pycache__" not in path.parts
                             and path.suffix not in (".pyc", ".gcda", ".gcno"))
        for path in build_inputs:
            if path.is_file():
                paths.add(path)
        digest = hashlib.sha256()
        for path in sorted(paths):
            digest.update(path.relative_to(self.root).as_posix().encode("utf-8") + b"\0")
            digest.update(sha256_file(path).encode("ascii") + b"\0")
        return digest.hexdigest()

    def _test_current(self, number: str, record: dict) -> bool:
        test = record.get("test")
        if not test or test["fingerprint"] != self.fingerprint(number):
            return False
        binary = Path(test["binary"])
        return binary.is_file() and sha256_file(binary) == test["binary_sha256"]

    def _report_current(self, record: dict) -> bool:
        report = record.get("report", {})
        if not isinstance(report, dict) or not report.get("confirmed"):
            return False
        path = self.root / report.get("path", "")
        return path.is_file() and sha256_file(path) == report.get("sha256")

    def status(self, number: str | int) -> dict:
        number, item = self._lab(number)
        record = self.data["labs"].get(number)
        result = {"id": number, "title": item["title"], "phase": item["phase"],
                  "prerequisites": item["prerequisites"], "status": "NOT_STARTED",
                  "test_stale": False, "knowledge_confirmed": False,
                  "debug_confirmed": False, "report_confirmed": False}
        if record is None:
            return result
        result["started_at"] = record.get("started_at")
        current = self._test_current(number, record)
        test = record.get("test")
        result["test_stale"] = test is not None and not current
        if test is None or not current:
            result["status"] = "IN_PROGRESS"
            return result
        if not test["passed"]:
            result["status"] = "TEST_FAILED"
            return result
        result["status"] = "TEST_PASSED"
        result["knowledge_confirmed"] = bool(record.get("knowledge_confirmed"))
        result["debug_confirmed"] = bool(record.get("debug_confirmed"))
        result["report_confirmed"] = self._report_current(record)
        flags = [result[key] for key in ("knowledge_confirmed", "debug_confirmed", "report_confirmed")]
        if any(flags):
            result["status"] = "REVIEW_PENDING"
        if all(flags) and record.get("completed_at"):
            result["status"] = "COMPLETED"
            result["completed_at"] = record["completed_at"]
        return result

    def summary(self) -> dict:
        labs = [self.status(number) for number in self.catalog]
        complete = {item["id"] for item in labs if item["status"] == "COMPLETED"}
        remaining = [item for item in labs if item["id"] not in complete]
        recommended = next((item for item in remaining
                            if set(item["prerequisites"]).issubset(complete)), None)
        if recommended is None and remaining:
            recommended = remaining[0]
        current = next((item for item in remaining if item["status"] != "NOT_STARTED"), recommended)
        return {"schema": SCHEMA, "generated_at": utc_now(), "completed": len(complete),
                "total": len(labs), "percent": round(100 * len(complete) / len(labs), 1) if labs else 0,
                "current_lab": current["id"] if current else None,
                "current_phase": current["phase"] if current else None,
                "recommended_next": recommended["id"] if recommended else None, "labs": labs}

    def _record(self, number: str) -> dict:
        return self.data["labs"].setdefault(number, {"started_at": utc_now(), "notes": []})

    def start(self, number: str | int) -> dict:
        number, _ = self._lab(number)
        with self._locked():
            self._record(number)
        return self.status(number)

    def check(self, number: str | int, binary: str | Path, timeout: float = 120) -> dict:
        number, item = self._lab(number)
        binary = Path(binary).resolve()
        if not binary.is_file():
            raise ProgressError(f"找不到实验可执行程序 {binary}；请先构建")
        if not 1 <= timeout <= 3600:
            raise ProgressError("测试超时范围为 1–3600 秒")
        if not (item["path"] / "tests" / "acceptance.py").is_file():
            raise ProgressError("缺少 tests/acceptance.py，不能记录测试通过")
        before = self.fingerprint(number)
        binary_hash = sha256_file(binary)
        outcome = self.executor(item["path"], binary, timeout)
        if before != self.fingerprint(number) or binary_hash != sha256_file(binary):
            raise ProgressError("测试过程中代码、测试或可执行程序发生变化；结果未记录，请重新验证")
        if not isinstance(outcome, dict) or type(outcome.get("passed")) is not bool:
            raise ProgressError("测试执行器返回无效证据")
        evidence = dict(outcome, timestamp=utc_now(), fingerprint=before,
                        binary=str(binary), binary_sha256=binary_hash)
        with self._locked():
            record = self._record(number)
            record["test"] = evidence
            for field in ("knowledge_confirmed", "debug_confirmed", "report", "completed_at"):
                record.pop(field, None)
        return evidence

    def _require_pass(self, number: str, record: dict) -> None:
        if not self._test_current(number, record) or not record["test"]["passed"]:
            raise ProgressError("核心测试尚未通过或结果已失效；先运行 check 重新验证")

    def confirm(self, number: str | int, kind: str, confirmed: bool) -> dict:
        number, _ = self._lab(number)
        if kind not in ("knowledge", "debug"):
            raise ProgressError("确认类型必须是 knowledge 或 debug")
        if confirmed is not True:
            raise ProgressError("必须由学习者显式添加 --confirm 确认完成")
        with self._locked():
            record = self._record(number)
            self._require_pass(number, record)
            record[f"{kind}_confirmed"] = utc_now()
        return self.status(number)

    def report(self, number: str | int, path: str | Path, confirmed: bool) -> dict:
        number, _ = self._lab(number)
        if confirmed is not True:
            raise ProgressError("必须由学习者用 --confirm 确认报告为本人完成")
        path = Path(path).resolve()
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as error:
            raise ProgressError(f"无法读取报告 {path}: {error}") from error
        if not text.strip():
            raise ProgressError("报告不能为空")
        try:
            saved_path = path.relative_to(self.root).as_posix()
        except ValueError:
            saved_path = str(path)
        with self._locked():
            record = self._record(number)
            self._require_pass(number, record)
            record["report"] = {"path": saved_path, "sha256": sha256_file(path),
                                "confirmed": utc_now()}
            record.pop("completed_at", None)
        return self.status(number)

    def note(self, number: str | int, text: str) -> dict:
        number, _ = self._lab(number)
        if not text.strip():
            raise ProgressError("笔记不能为空")
        with self._locked():
            self._record(number).setdefault("notes", []).append({"timestamp": utc_now(), "text": text})
        return self.status(number)

    def complete(self, number: str | int) -> dict:
        number, _ = self._lab(number)
        with self._locked():
            record = self._record(number)
            self._require_pass(number, record)
            if not record.get("knowledge_confirmed") or not record.get("debug_confirmed"):
                raise ProgressError("尚未由学习者确认知识检查和调试任务")
            if not self._report_current(record):
                raise ProgressError("报告尚未确认或内容发生变化；请重新确认")
            record["completed_at"] = utc_now()
        return self.status(number)

    def export(self, format: str = "json") -> str:
        report = self.summary()
        if format == "json":
            return json.dumps(dict(report, evidence=self.data["labs"]), ensure_ascii=False, indent=2) + "\n"
        if format != "markdown":
            raise ProgressError("导出格式必须为 json 或 markdown")
        lines = ["# Linux Systems Lab 学习进度", "", f"生成时间：{report['generated_at']}", "",
                 f"完成：{report['completed']} / {report['total']}（{report['percent']}%）", "",
                 f"当前阶段：{report['current_phase'] or '无'}；当前实验：{report['current_lab'] or '无'}；"
                 f"推荐下一实验：{report['recommended_next'] or '无'}", "",
                 "| 实验 | 状态 | 测试可能失效 |", "|---|---|---|"]
        lines.extend(f"| {item['id']} {item['title'].replace('|', '/')} | {item['status']} | "
                     f"{'是' if item['test_stale'] else '否'} |" for item in report["labs"])
        for number, record in sorted(self.data["labs"].items()):
            for note in record.get("notes", []):
                lines.extend(["", f"## Lab {number} 笔记（{note['timestamp']}）", "", note["text"]])
        return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="本地学习进度：测试证据与学习者确认分别记录")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("list", help="列出实验、状态和前置实验")
    sub.add_parser("status", help="当前阶段、实际进度和推荐下一实验")
    for command in ("start", "check", "review", "debug", "report", "note", "complete"):
        action = sub.add_parser(command)
        action.add_argument("lab", help="实验编号 01–50")
        if command == "check":
            action.add_argument("--binary", type=Path, required=True)
            action.add_argument("--timeout", type=float, default=120)
        if command in ("review", "debug", "report"):
            action.add_argument("--confirm", action="store_true", help="由学习者本人显式确认")
        if command == "report":
            action.add_argument("--file", type=Path, required=True)
        if command == "note":
            action.add_argument("--text", required=True)
    export = sub.add_parser("export")
    export.add_argument("--format", choices=("json", "markdown"), default="markdown")
    export.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    try:
        store = ProgressStore(args.root)
        command = args.command
        if command == "list":
            for item in store.summary()["labs"]:
                print(f"{item['id']} {item['title']}  {item['status']}  "
                      f"前置: {','.join(item['prerequisites']) or '无'}")
        elif command == "status":
            summary = store.summary()
            print("Linux Systems Lab\n")
            print(f"Phase: {summary['current_phase'] or '无'}")
            print(f"Completed: {summary['completed']} / {summary['total']}")
            print(f"Progress: {summary['percent']}%")
            print(f"Current Lab: {summary['current_lab'] or '无'}")
            print(f"Recommended Next Lab: {summary['recommended_next'] or '无'}")
            for item in summary["labs"]:
                if item["test_stale"]:
                    print(f"Lab {item['id']}: 代码或程序已变化，旧测试结果可能失效")
        elif command == "export":
            output = store.export(args.format)
            if args.output:
                atomic_write(args.output, output)
                print(f"已导出 {args.output}")
            else:
                print(output, end="")
        else:
            if command == "start":
                result = store.start(args.lab)
            elif command == "check":
                result = store.check(args.lab, args.binary, args.timeout)
                print(result["output"], end="")
                print("TEST_PASSED" if result["passed"] else "TEST_FAILED")
                return 0 if result["passed"] else 1
            elif command in ("review", "debug"):
                result = store.confirm(args.lab, "knowledge" if command == "review" else "debug", args.confirm)
            elif command == "report":
                result = store.report(args.lab, args.file, args.confirm)
            elif command == "note":
                result = store.note(args.lab, args.text)
            else:
                result = store.complete(args.lab)
            print(f"Lab {result['id']}: {result['status']}")
        return 0
    except (ProgressError, OSError) as error:
        print(f"progress: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())

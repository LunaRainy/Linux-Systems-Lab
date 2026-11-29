#!/usr/bin/env python3
"""Linux Systems Lab 操作入口；基础设施与学生验收始终分开。"""
import argparse
import ast
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = ("README.md", "THEORY.md", "TASK.md", "HINTS.md", "DEBUGGING.md", "REVIEW.md", "report.md", "CMakeLists.txt", "src/main.c", "tests/acceptance.py")


def identifier(value):
    if not str(value).isdigit() or not 1 <= int(value) <= 50:
        raise ValueError("LAB 必须是 01–50")
    return f"{int(value):02d}"


def catalog(root=ROOT):
    result = {}
    for path in sorted((root / "labs").glob("phase*/lab-*/lab.json")):
        item = json.loads(path.read_text(encoding="utf-8"))
        lab_id = identifier(item["id"])
        if lab_id in result:
            raise ValueError(f"重复实验 {lab_id}")
        item = dict(item, path=path.parent)
        result[lab_id] = item
    return result


def audit(root=ROOT, complete=False, phase=None):
    labs = catalog(root)
    errors = []
    if not labs:
        errors.append("没有实验元数据")
    if complete and set(labs) != {f"{n:02d}" for n in range(1, 51)}:
        errors.append(f"完整课程应有50个实验，实际{len(labs)}")
    cases = 0
    for lab_id, meta in labs.items():
        if phase and meta["phase"] != phase:
            continue
        directory = meta["path"]
        for field in ("schema_version", "id", "phase", "title", "slug", "prerequisites", "example", "example_expected", "tests", "capabilities"):
            if field not in meta:
                errors.append(f"{lab_id}: 缺少字段 {field}")
        if meta.get("schema_version") != 1:
            errors.append(f"{lab_id}: schema_version 必须为1")
        expected_phase = f"{(int(lab_id)-1)//5+1:02d}"
        if meta["phase"] != expected_phase:
            errors.append(f"{lab_id}: 阶段应为{expected_phase}")
        for relative in REQUIRED:
            if not (directory / relative).is_file():
                errors.append(f"{lab_id}: 缺少 {relative}")
        for subdir in ("include", "fixtures"):
            if not (directory / subdir).is_dir():
                errors.append(f"{lab_id}: 缺少目录 {subdir}")
        for dependency in meta.get("prerequisites", []):
            if identifier(dependency) >= lab_id:
                errors.append(f"{lab_id}: 前置关系必须指向较早实验")
        example = root / meta.get("example", "missing")
        if not example.is_file() or root.resolve() not in example.resolve().parents:
            errors.append(f"{lab_id}: 示例不存在或越界")
        test_file = directory / "tests/acceptance.py"
        if test_file.is_file():
            tree = ast.parse(test_file.read_text(encoding="utf-8"))
            names = [n.name for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name.startswith("test_")]
            cases += len(names)
            if len(set(names)) < 6:
                errors.append(f"{lab_id}: 独立测试方法少于6")
            if set(names) != set(meta.get("tests", [])):
                errors.append(f"{lab_id}: 元数据测试名与实际方法不一致")
    if phase and len([m for m in labs.values() if m["phase"] == phase]) != 5:
        errors.append(f"Phase {phase} 应有5个实验")
    if errors:
        raise ValueError("\n".join(errors))
    print(f"结构审计：{len(labs)}/50 实验，所选范围 {cases} 个测试方法。此计数不证明教学质量或验收已通过。")
    return labs


def run(command, cwd=ROOT, env=None, input=None):
    print("+ " + " ".join(map(str, command)), flush=True)
    subprocess.run(list(map(str, command)), cwd=cwd, env=env, input=input, check=True, timeout=900)


def configure(preset):
    run(["cmake", "--preset", preset])


def build(preset, target=None):
    configure(preset)
    command = ["cmake", "--build", "--preset", preset, "--parallel", "4"]
    if target:
        command.extend(["--target", target])
    run(command)


def doctor():
    required = ("gcc", "cmake", "make", "python3", "git")
    optional = ("clang", "gdb", "valgrind", "strace", "perf", "readelf", "nm", "objdump", "tcpdump", "ss")
    missing = []
    print(platform.platform())
    for name in required + optional:
        found = shutil.which(name)
        print(f"{name:12} {found or 'MISSING'} {'(required)' if name in required else '(optional)'}")
        if not found and name in required:
            missing.append(name)
    if platform.system() != "Linux":
        missing.append("Linux kernel (use WSL2)")
    if missing:
        raise ValueError("开发环境不完整: " + ", ".join(missing))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("doctor", "list", "info", "build", "run", "test", "asan", "tsan", "valgrind", "debug", "bench", "verify", "infrastructure", "acceptance", "capstone", "test-capstone", "audit"))
    parser.add_argument("--lab")
    parser.add_argument("--phase")
    parser.add_argument("--case", help="debug时选择实验元数据中的故障案例id")
    parser.add_argument("--preset", choices=("debug", "release", "asan", "tsan", "coverage"), default="debug")
    parser.add_argument("--complete", action="store_true", help="审计时强制50个实验齐全")
    args = parser.parse_args(argv)
    try:
        if args.command == "doctor":
            doctor()
            return 0
        if args.command == "audit":
            audit(complete=args.complete, phase=f"{int(args.phase):02d}" if args.phase else None)
            return 0
        labs = catalog()
        if args.command == "list":
            for lab_id, meta in labs.items():
                print(f"{lab_id}  Phase {meta['phase']}  {meta['title']}")
            print(f"已交付目录 {len(labs)}/50；学习进度见 make progress")
            return 0
        if args.command in ("capstone", "test-capstone"):
            build(args.preset, "taskd")
            if args.command == "test-capstone":
                run(["ctest", "--test-dir", f"build/{args.preset}", "-L", "capstone-acceptance", "--output-on-failure", "--no-tests=error"])
            return 0
        if args.command in ("infrastructure", "verify", "acceptance"):
            if args.command == "verify":
                if not args.phase or not args.phase.isdigit() or not 1 <= int(args.phase) <= 10:
                    raise ValueError("verify 需要 PHASE=01–10")
                phase = f"{int(args.phase):02d}"
                selected = [k for k, m in labs.items() if m["phase"] == phase]
                audit(phase=phase)
                build(args.preset)
                regex = "^(infra\\.(python|audit|threads|fault)|infra\\.(example|skeleton)(" + "|".join(selected) + "))$"
                run(["ctest", "--test-dir", f"build/{args.preset}", "-R", regex, "--output-on-failure", "--no-tests=error"])
            else:
                build(args.preset)
                label = "infrastructure" if args.command == "infrastructure" else "(acceptance|capstone-acceptance)"
                run(["ctest", "--test-dir", f"build/{args.preset}", "-L", f"^{label}$", "--output-on-failure", "--no-tests=error"])
            return 0
        if not args.lab:
            raise ValueError(f"{args.command} 需要 LAB=01–50")
        lab_id = identifier(args.lab)
        if lab_id not in labs:
            raise ValueError(f"Lab {lab_id} 尚未交付，见 ROADMAP.md")
        meta = labs[lab_id]
        if args.command == "info":
            print((meta["path"] / "README.md").read_text(encoding="utf-8"))
            print("前置实验:", ", ".join(meta["prerequisites"]) or "无")
            return 0
        preset = args.command if args.command in ("asan", "tsan") else args.preset
        if args.command in ("asan", "tsan", "valgrind", "debug", "bench") and args.command not in meta["capabilities"]:
            reason = meta.get(args.command + "_reason", f"适用工具: {meta['capabilities']}")
            raise ValueError(f"Lab {lab_id} 不支持自动 {args.command}：{reason}")
        if args.command == 'debug' and meta.get('debug_cases'):
            cases = meta['debug_cases']
            selected = next((case for case in cases if case['id'] == args.case), None) if args.case else cases[0]
            if selected is None:
                raise ValueError('有效故障案例: ' + ', '.join(case['id'] for case in cases))
            build(preset, selected['target'])
            # The diagnostic supervisor bounds time/RSS/output and reaps owned
            # descendants even when a debugger gives an inferior another PGID.
            run([sys.executable, ROOT/'debugging/reproduce.py', selected['id']])
            return 0
        if args.command == "bench":
            script = meta["path"] / "tests/bench.py"
            if not script.is_file():
                raise ValueError("该实验性能脚本尚未交付，不能执行空操作")
            build("release", "lab" + lab_id)
            run([sys.executable, script, "--binary", ROOT / "build/release/bin" / ("lab" + lab_id)])
            return 0
        build(preset, "lab" + lab_id)
        binary = ROOT / "build" / preset / "bin" / ("lab" + lab_id)
        if args.command == "run":
            run([binary])
        elif args.command == "debug":
            run(["gdb", "--args", binary])
        elif args.command == "valgrind":
            if preset in ("asan", "tsan"):
                raise ValueError("Valgrind 需要独立的 debug/release 构建")
            probe = meta.get('valgrind_probe')
            if not isinstance(probe, dict) or not isinstance(probe.get('args'), list) or not all(isinstance(x, str) for x in probe['args']) or not isinstance(probe.get('stdin', ''), str):
                raise ValueError('本实验缺少有限的内存检测输入；请按 DEBUGGING.md 用客户端驱动服务后正常退出')
            with tempfile.TemporaryDirectory(prefix='lsl-valgrind-') as directory:
                temporary = Path(directory)
                (temporary/'input').write_bytes(b'sample\x00data\n')
                values = dict(tmp=str(temporary), root=str(ROOT), binary=str(binary), tag=temporary.name)
                arguments = [part.format(**values) for part in probe['args']]
                data = probe.get('stdin', '').encode('utf-8')
                run(["valgrind", "--leak-check=full", "--trace-children=yes", "--errors-for-leak-kinds=definite", "--error-exitcode=1", binary, *arguments], cwd=temporary, input=data)
        elif args.command in ("test", "asan", "tsan"):
            environment = dict(os.environ, LSL_BINARY=str(binary))
            run([sys.executable, meta["path"] / "tests/acceptance.py"], env=environment)
        return 0
    except (OSError, ValueError, KeyError, json.JSONDecodeError, subprocess.SubprocessError) as error:
        print(f"错误: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

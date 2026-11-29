# Linux Systems Lab

A practice repository for learning Linux systems programming in C17. The primary teaching language is Simplified Chinese. See the [Chinese README](README.md), [implementation roadmap](ROADMAP.md), and [original requirements](docs/requirements.md) for the current delivery status.

The curriculum contains 10 phases and 50 independent labs: toolchain, file I/O, processes, IPC and signals, threads, memory, networking, event loops, debugging, and the Taskd capstone. Counts and verification results reflect the delivered course materials; learner completion is tracked separately.

## Start on Linux

Use Ubuntu 22.04 or 24.04 on x86-64, a Linux VM, or WSL2. Native Windows and MinGW are not supported execution environments. Install Git, GCC, CMake 3.22+, Make, and Python 3.10+. Clang is supported as an alternative compiler. GDB, Valgrind, strace, and perf support additional exercises.

```bash
make doctor
make list
make info LAB=01
make build LAB=01
cmake --build --preset debug --target example01
./build/debug/bin/example01
make infrastructure
```

`make run LAB=01` runs the student assignment, reports its exit status, and fails for an unfinished skeleton that returns 77. The separate `example01` target above is a complete small demonstration. Follow the lab's `TASK.md`, then run `make test LAB=01` to evaluate the student program.

For assignments that take configuration or file arguments, run `./build/debug/bin/labXX ...` with the exact arguments in `TASK.md`. `make run LAB=XX` invokes the program without extra arguments.

## Two kinds of tests

Repository infrastructure tests validate build rules, runnable examples, metadata, tools, and compilable learner skeletons. These should pass in a supported environment.

Learner acceptance tests validate the actual assignment. A new skeleton explicitly reports that it is unimplemented and exits with status 77. Its acceptance tests fail until the learner implements the task. No test may turn this into an artificial pass. `make acceptance` is the strict full-course acceptance entry point.

Use separate CMake presets `debug`, `release`, `asan`, and `tsan`. Address/undefined-behavior sanitizers and ThreadSanitizer must not share a build tree. Unsupported runtime or hardware features require an explicit diagnostic, not fabricated success.

## Learning boundaries

The repository provides original explanations, runnable minimal examples, interfaces, incomplete core skeletons, tests, three levels of hints, debugging exercises, and report templates. Core lab logic, fault repair, the Taskd service, knowledge checks, and personal reports remain the learner's work. No completed learning record is supplied by default.

The [collaboration rules](AGENTS.md) describe review and assistance policy. The [contribution guide](CONTRIBUTING.md) describes safe testing and evidence requirements. Code and original documentation are distributed under the [MIT License](LICENSE).

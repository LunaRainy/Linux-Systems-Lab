PYTHON ?= python3
PRESET ?= debug
.PHONY: help doctor list progress info build run test asan tsan valgrind debug bench verify infrastructure acceptance capstone test-capstone audit
help:
	@echo 'Linux Systems Lab (Linux/WSL2, CMake >= 3.22)'
	@echo 'make doctor | list | progress | infrastructure | acceptance | audit'
	@echo 'make info|build|run|test|asan|tsan|valgrind|debug|bench LAB=07 [PRESET=debug]'
	@echo 'make verify PHASE=02 [PRESET=debug]   # infrastructure, not student completion'
	@echo 'make capstone | test-capstone       # TODO core must fail acceptance'
	@echo 'Business arguments: follow TASK.md and run ./build/<preset>/bin/labXX with arguments.'
doctor list infrastructure acceptance capstone test-capstone:
	$(PYTHON) tools/lab.py $@ --preset $(PRESET)
progress:
	$(PYTHON) tools/progress.py status
info build run test asan tsan valgrind bench:
	$(PYTHON) tools/lab.py $@ --lab '$(LAB)' --preset $(PRESET)
debug:
	$(PYTHON) tools/lab.py debug --lab '$(LAB)' --preset $(PRESET) $(if $(CASE),--case '$(CASE)',)
verify:
	$(PYTHON) tools/lab.py verify --phase '$(PHASE)' --preset $(PRESET)
audit:
	$(PYTHON) tools/lab.py audit --complete
	$(PYTHON) scripts/audit_delivery.py --check

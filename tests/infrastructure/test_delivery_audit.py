import contextlib
import importlib.util
import io
import json
from pathlib import Path
import tempfile
import unittest

spec=importlib.util.spec_from_file_location('delivery_audit',Path(__file__).resolve().parents[2]/'scripts/audit_delivery.py')
audit=importlib.util.module_from_spec(spec); spec.loader.exec_module(audit)


class DeliveryAuditTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name); self.lab=self.root/'labs/phase01-toolchain/lab-01-fixture'
        self.write('lab.json',json.dumps(dict(id='01',phase='01',example='examples/lab01.c')))
        self.write('tests/acceptance.py','\n'.join(f'def test_{n}(): pass' for n in range(6)))
        self.write('REVIEW.md','\n'.join(f'{n}. question' for n in range(1,4)))
        self.write('HINTS.md','Level 1\nLevel 2\nLevel 3')
        self.write('report.md','# Unfilled learner template')
        (self.root/'examples').mkdir(); (self.root/'examples/lab01.c').write_text('/* fixture */')
        (self.lab.parent/'REVIEW.md').write_text('\n'.join(f'{n}. phase question' for n in range(1,11)))
        (self.lab.parent/'DEBUGGING.md').write_text('# bounded task')
        (self.root/'capstone').mkdir()
        for name in ('README.md','CMakeLists.txt'): (self.root/'capstone'/name).write_text('fixture')
        (self.root/'debugging').mkdir(); (self.root/'debugging/case.c').write_text('/* fixture */')
        (self.root/'debugging/cases.json').write_text(json.dumps([dict(source='debugging/case.c')]*2))

    def write(self,name,text):
        path=self.lab/name; path.parent.mkdir(parents=True,exist_ok=True); path.write_text(text)

    def test_counts_real_artifacts_and_deduplicates_physical_faults(self):
        result=audit.collect(self.root)
        for key,value in dict(labs=1,phases=1,examples=1,acceptance_tests=6,lab_questions=3,phase_questions=10,hint_sets=1,reports=1,debug_cases=1,phase_debug_tasks=1,capstone=1).items(): self.assertEqual(result[key],value)
        self.assertEqual(result['issues'],[])

    def test_missing_or_empty_artifacts_cannot_count(self):
        for name in ('tests/acceptance.py','REVIEW.md','HINTS.md','report.md'): (self.lab/name).unlink()
        (self.root/'examples/lab01.c').unlink(); (self.lab.parent/'REVIEW.md').unlink(); (self.root/'debugging/case.c').unlink()
        result=audit.collect(self.root)
        self.assertEqual(result['acceptance_tests'],0); self.assertEqual(result['hint_sets'],0); self.assertEqual(result['reports'],0)
        self.assertIn('missing fault source',result['issues'])

    def test_each_threshold_enforced(self):
        complete=dict(audit.MINIMUM,issues=[])
        self.assertEqual(audit.deficiencies(complete),[])
        for key in audit.MINIMUM:
            deficient=dict(complete); deficient[key]-=1
            self.assertEqual(len(audit.deficiencies(deficient)),1)

    def test_empty_repo_reports_real_zero_values(self):
        with tempfile.TemporaryDirectory() as directory:
            result=audit.collect(Path(directory)); self.assertEqual(result['labs'],0); self.assertGreater(len(audit.deficiencies(result)),0)

    def test_cli_output_and_strict_failure(self):
        output=self.root/'audit.json'
        with contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(audit.main(['--root',str(self.root),'--output',str(output)]),0)
            self.assertEqual(audit.main(['--root',str(self.root),'--check']),1)
            self.write('lab.json','{bad json')
            self.assertEqual(audit.main(['--root',str(self.root)]),1)
        self.assertEqual(json.loads(output.read_text())['labs'],1)


if __name__=='__main__': unittest.main()

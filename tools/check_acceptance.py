"""Execute learner tests in CI; an untouched core is never called complete."""
import argparse
import json
import re
from pathlib import Path
import sys
import check_skeleton
from progress import run_acceptance


def check(lab, binary, timeout=120):
    metadata=json.loads((lab/'lab.json').read_text(encoding='utf-8'))
    source=lab/'src/main.c'
    text=source.read_text(encoding='utf-8')
    untouched=(f"TODO(LAB-{metadata['id']})" in text and
               any(marker in text for marker in ('NOT_IMPLEMENTED','UNIMPLEMENTED','LSL_STUDENT_STUB')))
    check_skeleton.check(binary,source,metadata['id'])
    result=run_acceptance(lab,binary,timeout)
    if result['timed_out'] or result['test_count'] < len(metadata['tests']):
        raise ValueError('acceptance harness timed out or omitted declared tests\n'+result['output'])
    if untouched:
        if result['passed'] or result['returncode']==0:
            raise ValueError('untouched core incorrectly passed its acceptance tests')
        # check_skeleton already verified the core's explicit 77 diagnostic.
        # Tests need not echo captured stderr in every assertion failure.
        if re.search(r'^ERROR:',result['output'],re.M) or not re.search(r'^FAIL:',result['output'],re.M):
            raise ValueError('unexpected harness error; not a valid TODO rejection\n'+result['output'])
        print(f"Lab {metadata['id']}: NOT_IMPLEMENTED; strict tests executed and rejected the core. Learner acceptance remains FAILED.")
    elif not result['passed']:
        raise ValueError('implemented learner core failed strict acceptance\n'+result['output'])
    else:
        print(f"Lab {metadata['id']}: strict acceptance passed ({result['test_count']} tests); knowledge review still required")


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--lab-dir',required=True,type=Path)
    parser.add_argument('--binary',required=True,type=Path)
    args=parser.parse_args(argv)
    try:
        check(args.lab_dir.resolve(),args.binary.resolve())
    except (OSError,ValueError,KeyError) as error:
        print(error,file=sys.stderr)
        return 1
    return 0


if __name__=='__main__':
    raise SystemExit(main())

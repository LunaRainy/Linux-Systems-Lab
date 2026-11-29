"""Count real course artifacts. Counts are evidence of quantity, not learner mastery."""
import argparse
import ast
import json
from pathlib import Path
import re
import sys

MINIMUM=dict(phases=10,labs=50,examples=50,acceptance_tests=300,lab_questions=150,
             phase_questions=100,hint_sets=50,reports=50,debug_cases=15,
             phase_debug_tasks=10,capstone=1)


def questions(path):
    return len(re.findall(r'^\s*\d+\.\s+\S',path.read_text(encoding='utf-8'),re.M)) if path.is_file() else 0


def collect(root):
    result={key:0 for key in MINIMUM}
    issues=[]; phases=set(); examples=set()
    for metadata in sorted(root.glob('labs/phase*/lab-*/lab.json')):
        lab=metadata.parent; meta=json.loads(metadata.read_text(encoding='utf-8'))
        result['labs']+=1; phases.add(meta['phase'])
        example=(root/meta['example']).resolve()
        if example.is_file(): examples.add(example)
        path=lab/'tests/acceptance.py'
        count=sum(isinstance(n,ast.FunctionDef) and n.name.startswith('test_') for n in ast.walk(ast.parse(path.read_text(encoding='utf-8')))) if path.is_file() else 0
        result['acceptance_tests']+=count
        if count<6: issues.append(f"Lab {meta['id']}: fewer than six tests")
        count=questions(lab/'REVIEW.md'); result['lab_questions']+=count
        if count<3: issues.append(f"Lab {meta['id']}: fewer than three knowledge questions")
        hints=(lab/'HINTS.md').read_text(encoding='utf-8') if (lab/'HINTS.md').is_file() else ''
        result['hint_sets']+=int(all(re.search(r'Level\s*'+str(level),hints) for level in (1,2,3)))
        result['reports']+=int((lab/'report.md').is_file() and bool((lab/'report.md').read_text(encoding='utf-8').strip()))
    result['phases']=len(phases); result['examples']=len(examples)
    for phase in sorted(root.glob('labs/phase*')):
        count=questions(phase/'REVIEW.md'); result['phase_questions']+=count
        if count<10: issues.append(f'{phase.name}: fewer than ten phase questions')
        result['phase_debug_tasks']+=int((phase/'DEBUGGING.md').is_file() and (phase/'DEBUGGING.md').stat().st_size>0)
    catalog=root/'debugging/cases.json'
    if catalog.is_file():
        entries=json.loads(catalog.read_text(encoding='utf-8'))
        physical={(root/case['source']).resolve() for case in entries}
        if any(not path.is_file() for path in physical): issues.append('missing fault source')
        result['debug_cases']=sum(path.is_file() for path in physical)
    result['capstone']=int((root/'capstone/CMakeLists.txt').is_file() and (root/'capstone/README.md').is_file())
    result['issues']=issues
    result['scope']='quantity audit only; semantic quality, runtime tests and learner completion are separate'
    return result


def deficiencies(result):
    return result['issues']+[f'{key}: {result[key]} < {minimum}' for key,minimum in MINIMUM.items() if result[key]<minimum]


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1])
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--output',type=Path)
    args=parser.parse_args(argv)
    try:
        result=collect(args.root.resolve())
        text=json.dumps(result,ensure_ascii=False,indent=2)+'\n'
        if args.output: args.output.write_text(text,encoding='utf-8',newline='\n')
        print(text,end='')
        if args.check and deficiencies(result): raise ValueError('\n'.join(deficiencies(result)))
        return 0
    except (OSError,ValueError,KeyError,SyntaxError,TypeError) as error:
        print('delivery audit failed: '+str(error),file=sys.stderr)
        return 1


if __name__=='__main__': raise SystemExit(main())

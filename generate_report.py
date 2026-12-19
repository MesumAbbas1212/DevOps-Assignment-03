import json
import os
import subprocess
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
XML_PATH = os.path.join(BASE_DIR, 'reports', 'junit.xml')
OUT_PATH = os.path.join(BASE_DIR, 'test-report.json')


def git_value(args, default):
    try:
        out = subprocess.check_output(['git'] + args, cwd=BASE_DIR, stderr=subprocess.DEVNULL)
        return out.decode().strip() or default
    except Exception:
        return default


def main():
    tests = []
    if os.path.exists(XML_PATH):
        tree = ET.parse(XML_PATH)
        root = tree.getroot()
        for tc in root.iter('testcase'):
            failure = tc.find('failure')
            error = tc.find('error')
            skipped = tc.find('skipped')
            if failure is not None or error is not None:
                node = failure if failure is not None else error
                message = node.get('message') or (node.text or '').strip()[:500]
                result = 'failed'
                failure_message = message[:500]
            elif skipped is not None:
                result = 'skipped'
                failure_message = None
            else:
                result = 'passed'
                failure_message = None
            tests.append({
                'name': tc.get('classname', '') + '::' + tc.get('name', ''),
                'result': result,
                'failure_message': failure_message,
            })

    total = len(tests)
    passed = sum(1 for t in tests if t['result'] == 'passed')
    failed = sum(1 for t in tests if t['result'] == 'failed')

    branch = os.environ.get('GIT_BRANCH') or git_value(['rev-parse', '--abbrev-ref', 'HEAD'], 'main')
    branch = branch.replace('origin/', '')
    commit = os.environ.get('GIT_COMMIT') or git_value(['rev-parse', 'HEAD'], 'unknown')

    report = {
        'repository_name': os.environ.get('GITHUB_REPOSITORY', 'MesumAbbas1212/DevOps-Assignment-03'),
        'branch': branch,
        'commit_sha': commit,
        'pipeline_run_identifier': f"{os.environ.get('JOB_NAME', 'local')} #{os.environ.get('BUILD_NUMBER', '0')}",
        'job_name': os.environ.get('JOB_NAME', 'local'),
        'build_number': os.environ.get('BUILD_NUMBER', '0'),
        'agent_name': os.environ.get('NODE_NAME', 'local'),
        'execution_timestamp': datetime.now(timezone.utc).isoformat(),
        'tests': tests,
        'total': total,
        'passed': passed,
        'failed': failed,
        'overall_test_status': 'passed' if failed == 0 and total > 0 else 'failed',
    }

    with open(OUT_PATH, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)

    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()

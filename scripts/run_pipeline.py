import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

from ai_engine.generator import generate_test, repair_test
from ai_engine.page_context import capture_context
from ai_engine.step_parser import parse_steps
from config.settings import settings
from scripts.git_push import push_tests


def test_function_name(test_file: Path) -> str:
    m = re.search(r'^def (test_\w+)', test_file.read_text(encoding='utf-8'), re.M)
    return m.group(1) if m else test_file.stem


def clear_old_artifacts(name: str) -> None:
    for d in Path('artifacts').glob(f'{name}*'):
        shutil.rmtree(d, ignore_errors=True)


def failure_snapshot(name: str, fallback_url: str) -> str:
    for f in Path('artifacts').glob(f'{name}*/page_snapshot.txt'):
        return f.read_text(encoding='utf-8')
    return capture_context(fallback_url)


def run_pytest(test_file: Path):
    proc = subprocess.run(
        [sys.executable, '-m', 'pytest', str(test_file)],
        capture_output=True, text=True, encoding='utf-8', errors='replace',
    )
    print(proc.stdout)
    if proc.stderr:
        print(proc.stderr, file=sys.stderr)
    return proc.returncode, proc.stdout + proc.stderr


def main() -> int:
    ap = argparse.ArgumentParser(description='Manual steps -> AI test -> run -> auto-fix -> push')
    ap.add_argument('steps_file')
    ap.add_argument('--no-push', action='store_true')
    ap.add_argument('--max-fixes', type=int, default=3, help='AI repair attempts after a failure')
    args = ap.parse_args()

    spec = parse_steps(Path(args.steps_file))
    print(f'Parsed: {spec.name} ({len(spec.steps)} steps)')
    test_file = generate_test(spec, capture_context(spec.url))
    print(f'Generated: {test_file}')
    name = test_function_name(test_file)

    code = 1
    for attempt in range(args.max_fixes + 1):
        clear_old_artifacts(name)
        code, output = run_pytest(test_file)
        if code == 0:
            print(f'PASSED after {attempt} fix attempt(s)')
            break
        if attempt == args.max_fixes:
            break
        print(f'--- Run {attempt + 1} failed. Asking AI to fix it ({attempt + 1}/{args.max_fixes}) ---')
        tail = '\n'.join(output.splitlines()[-120:])
        repair_test(spec, test_file, tail, failure_snapshot(name, spec.url))

    if code == 0:
        if settings.auto_push and not args.no_push:
            push_tests([str(test_file)])
    else:
        print(f'STILL FAILING after {args.max_fixes} fixes. Evidence: artifacts/, test-results/, logs/, reports/report.html')
        print('Check the screenshot and error.txt: the steps may be unclear, or the application may have a real bug.')
    return code


if __name__ == '__main__':
    sys.exit(main())
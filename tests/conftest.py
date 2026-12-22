from pathlib import Path

import pytest
from dotenv import load_dotenv

load_dotenv()
ARTIFACTS = Path('artifacts')


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    setattr(item, f'rep_{report.when}', report)


@pytest.fixture(scope='session')
def browser_context_args(browser_context_args):
    return {**browser_context_args, 'viewport': {'width': 1440, 'height': 900}}


@pytest.fixture(autouse=True)
def failure_evidence(page, request):
    page.set_default_timeout(10000)
    console = []
    page.on('console', lambda m: console.append(f'[{m.type}] {m.text}'))
    page.on('pageerror', lambda e: console.append(f'[pageerror] {e}'))
    yield
    report = getattr(request.node, 'rep_call', None)
    if report and report.failed:
        out = ARTIFACTS / request.node.name
        out.mkdir(parents=True, exist_ok=True)
        page.screenshot(path=str(out / 'failure_fullpage.png'), full_page=True)
        (out / 'console.log').write_text('\n'.join(console), encoding='utf-8')
        (out / 'error.txt').write_text(str(report.longrepr), encoding='utf-8')
        try:
            snap = page.locator('body').aria_snapshot()[:15000]
        except Exception as e:
            snap = f'(could not capture page snapshot: {e})'
        (out / 'page_snapshot.txt').write_text(snap, encoding='utf-8')

SYSTEM_PROMPT = '''You are a senior QA automation engineer.
Convert manual test steps into ONE pytest test using Playwright for Python (sync API).
Rules:
- Output ONLY Python code. No markdown fences, no explanations.
- Use the pytest-playwright `page` fixture and `from playwright.sync_api import expect`.
- Prefer get_by_role, get_by_label, get_by_placeholder, get_by_text; avoid XPath and brittle CSS.
- Use the page snapshot provided to choose exact accessible names.
- Never use time.sleep; rely on Playwright auto-waiting and expect().
- Read any credentials with os.environ['VAR_NAME'] as named in the steps.
- Log each step with logger.info('Step N: ...') using logging.getLogger(__name__).
- Turn every Expected line into an expect() assertion.
- Name the function test_<snake_case_test_name>.
- NEVER import `page`: it is a fixture. Import only `Page` and `expect` from playwright.sync_api, and write the signature as def test_x(page: Page).'''


def build_user_prompt(spec, page_snapshot: str) -> str:
    steps = '\n'.join(f'{i}. {s}' for i, s in enumerate(spec.steps, 1))
    expected = '\n'.join(f'- {e}' for e in spec.expected)
    return (
        f'Test name: {spec.name}\nStart URL: {spec.url}\n\n'
        f'Manual steps:\n{steps}\n\nExpected results:\n{expected}\n\n'
        f'Accessibility snapshot of the start page:\n{page_snapshot}'
    )

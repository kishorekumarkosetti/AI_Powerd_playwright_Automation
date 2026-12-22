import ast
import json
import re
import urllib.request
from pathlib import Path

from config.settings import settings
from .prompts import SYSTEM_PROMPT, build_user_prompt

OUT_DIR = Path('tests/generated')


def _ask_gemini(prompt: str) -> str:
    if not settings.gemini_api_key:
        raise RuntimeError('GEMINI_API_KEY is not set in .env')
    if not settings.ai_model:
        raise RuntimeError('Set AI_MODEL in .env to a free model ID shown in Google AI Studio')
    from google import genai
    from google.genai import types

    client = genai.Client(api_key=settings.gemini_api_key)
    resp = client.models.generate_content(
        model=settings.ai_model,
        contents=prompt,
        config=types.GenerateContentConfig(system_instruction=SYSTEM_PROMPT),
    )
    return resp.text or ''


def _ask_ollama(prompt: str) -> str:
    model = settings.ai_model or 'qwen2.5-coder:7b'
    body = json.dumps({
        'model': model,
        'stream': False,
        'messages': [
            {'role': 'system', 'content': SYSTEM_PROMPT},
            {'role': 'user', 'content': prompt},
        ],
    }).encode()
    req = urllib.request.Request(
        f'{settings.ollama_url}/api/chat', data=body,
        headers={'Content-Type': 'application/json'},
    )
    with urllib.request.urlopen(req, timeout=600) as r:
        return json.loads(r.read())['message']['content']


def _ask_anthropic(prompt: str) -> str:
    from anthropic import Anthropic

    client = Anthropic(api_key=settings.anthropic_api_key)
    resp = client.messages.create(
        model=settings.ai_model or 'claude-sonnet-5-5',
        max_tokens=4000,
        system=SYSTEM_PROMPT,
        messages=[{'role': 'user', 'content': prompt}],
    )
    return ''.join(b.text for b in resp.content if b.type == 'text')


PROVIDERS = {'gemini': _ask_gemini, 'ollama': _ask_ollama, 'anthropic': _ask_anthropic}


def _clean(text: str) -> str:
    m = re.search(r'```(?:python)?\s*(.*?)```', text, re.S)
    return (m.group(1) if m else text).strip()


def generate_test(spec, page_snapshot: str, max_attempts: int = 3) -> Path:
    ask = PROVIDERS.get(settings.ai_provider)
    if ask is None:
        raise RuntimeError(f'Unknown AI_PROVIDER: {settings.ai_provider}')
    print(f'Using AI provider: {settings.ai_provider} / model: {settings.ai_model or "(default)"}')

    prompt = build_user_prompt(spec, page_snapshot)
    for _ in range(max_attempts):
        code = _clean(ask(prompt))
        try:
            ast.parse(code)
            break
        except SyntaxError as err:
            prompt += f'\n\nYour previous code had SyntaxError: {err}\n{code}\nReturn the corrected full file only.'
    else:
        raise RuntimeError('AI could not produce valid Python code')

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    slug = re.sub(r'\W+', '_', spec.name.lower()).strip('_')
    out_file = OUT_DIR / f'test_{slug}.py'
    out_file.write_text(code + '\n', encoding='utf-8')
    return out_file

def _fix_imports(code: str) -> str:
    def repl(m):
        if '(' in m.group(1):
            return m.group(0)
        names = [n.strip() for n in m.group(1).split(',') if n.strip() and n.strip() != 'page']
        for need in ('Page', 'expect'):
            if need not in names:
                names.append(need)
        return 'from playwright.sync_api import ' + ', '.join(names)

    code = re.sub(r'^from playwright\.sync_api import (.+)$', repl, code, flags=re.M)
    return re.sub(r'\bpage:\s*page\b', 'page: Page', code)

def repair_test(spec, test_file: Path, error_text: str, page_snapshot: str, max_attempts: int = 2) -> Path:
    ask = PROVIDERS[settings.ai_provider]
    current = test_file.read_text(encoding='utf-8')
    prompt = (
        build_user_prompt(spec, page_snapshot)
        + '\n\nThe following test FAILED when run.\n\nCURRENT CODE:\n' + current
        + '\n\nERROR OUTPUT:\n' + error_text
        + '\n\nFix the test. Rules: change only the locators, waits, navigation or step logic that caused '
        'the failure. Do NOT remove, weaken or change any expect() assertion or the expected results. '
        'Use only elements that appear in the page snapshot above (it is the page state at the moment '
        'of failure). Return the complete corrected Python file only.'
    )
    for _ in range(max_attempts):
        code = _fix_imports(_clean(ask(prompt)))
        try:
            ast.parse(code)
            break
        except SyntaxError as err:
            prompt += f'\n\nYour fix had a SyntaxError: {err}. Return the corrected full file only.'
    else:
        raise RuntimeError('AI could not produce a valid repair')
    test_file.write_text(code + '\n', encoding='utf-8')
    return test_file
# AI-Powered Playwright Automation (Python)

Manual test steps (plain text) -> AI generates a Playwright pytest test -> test runs ->
**pass:** pushed to GitHub feature branch | **fail:** screenshots, video, trace, console + run logs saved.

## Quick start (VS Code)
```bash
git init && git remote add origin https://github.com/<you>/<repo>.git
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
playwright install --with-deps chromium
cp .env.example .env               # add ANTHROPIC_API_KEY (Windows: copy .env.example .env)
code .
```
Select the `.venv` interpreter (Ctrl+Shift+P -> *Python: Select Interpreter*).

## Use it
1. Write steps in `manual_steps/<name>.txt` (see `login_valid.txt`).
2. Open that file, then Ctrl+Shift+P -> *Tasks: Run Task* -> **AI: Generate, run & push**.
   Or in terminal: `python -m scripts.run_pipeline manual_steps/login_valid.txt` (add `--no-push` to skip git).
3. Generated tests land in `tests/generated/`. Run everything: `pytest` (add `--headed` to watch).

## Failure evidence
| What | Where |
|---|---|
| Screenshot | `test-results/<test>/` and `artifacts/<test>/failure_fullpage.png` |
| Video | `test-results/<test>/video.webm` |
| Trace | `test-results/<test>/trace.zip` -> `playwright show-trace <file>` |
| Console / JS errors, traceback | `artifacts/<test>/console.log`, `error.txt` |
| Run log | `logs/test_run.log` |
| HTML report | `reports/report.html` |

## Git push on pass
`scripts/git_push.py` commits the passing test to `GIT_BRANCH` (default `automation/generated-tests`)
and pushes. Open a PR to `main`; GitHub Actions (`.github/workflows/tests.yml`) re-runs the suite and
uploads evidence on failure. Add `APP_USERNAME` / `APP_PASSWORD` as repo secrets.

## Security
Never commit `.env`. Reference secrets by env-var name in steps. Review AI code before merging to `main`.

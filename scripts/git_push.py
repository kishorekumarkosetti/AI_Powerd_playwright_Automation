import subprocess
from datetime import datetime

from config.settings import settings


def _git(*args: str, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(['git', *args], check=check, text=True, capture_output=True)


def push_tests(paths: list[str]) -> None:
    branch = settings.git_branch
    exists = _git('branch', '--list', branch).stdout.strip()
    _git('switch', branch) if exists else _git('switch', '-c', branch)

    _git('add', *paths)
    if _git('diff', '--cached', '--quiet', check=False).returncode == 0:
        print('Nothing new to commit.')
        return

    stamp = datetime.now().strftime('%Y-%m-%d %H:%M')
    _git('commit', '-m', f'test: add AI-generated passing tests ({stamp})')
    _git('push', '-u', settings.git_remote, branch)
    print(f'Pushed to {settings.git_remote}/{branch}')

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
ENV_FILE = ROOT / '.env'
load_dotenv(ENV_FILE, override=True, encoding='utf-8-sig')


def _get(name: str, default: str = '') -> str:
    return os.getenv(name, default).strip()


@dataclass(frozen=True)
class Settings:
    ai_provider: str = _get('AI_PROVIDER', 'gemini').lower()
    ai_model: str = _get('AI_MODEL')
    anthropic_api_key: str = _get('ANTHROPIC_API_KEY')
    gemini_api_key: str = _get('GEMINI_API_KEY')
    ollama_url: str = _get('OLLAMA_URL', 'http://localhost:11434')
    git_remote: str = _get('GIT_REMOTE', 'origin')
    git_branch: str = _get('GIT_BRANCH', 'automation/generated-tests')
    auto_push: bool = _get('AUTO_PUSH', 'true').lower() == 'true'


settings = Settings()
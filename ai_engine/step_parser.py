import re
from dataclasses import dataclass
from pathlib import Path


@dataclass
class TestCaseSpec:
    __test__ = False  # stop pytest from collecting this class
    name: str
    url: str
    steps: list[str]
    expected: list[str]


def parse_steps(path: Path) -> TestCaseSpec:
    text = path.read_text(encoding='utf-8')
    name_m = re.search(r'^Test:\s*(.+)$', text, re.M)
    url_m = re.search(r'^URL:\s*(\S+)$', text, re.M)
    if not name_m or not url_m:
        raise ValueError(f'{path} must contain "Test:" and "URL:" lines')
    steps = re.findall(r'^\s*\d+\.\s*(.+)$', text, re.M)
    expected = re.findall(r'^\s*-\s*(.+)$', text, re.M)
    if not steps:
        raise ValueError(f'No numbered steps found in {path}')
    return TestCaseSpec(name_m.group(1).strip(), url_m.group(1).strip(), steps, expected)

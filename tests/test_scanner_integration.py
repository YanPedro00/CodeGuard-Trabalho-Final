import os

from engine.scanner import scan_files

FIXTURES_DIR = os.path.join(os.path.dirname(__file__), "fixtures")
ALL_RULE_IDS = {f"SEC-{i:03d}" for i in range(1, 12)}


def _load_dir(path: str) -> dict[str, str]:
    files = {}
    for root, _, filenames in os.walk(path):
        for name in filenames:
            full_path = os.path.join(root, name)
            rel_path = os.path.relpath(full_path, path)
            with open(full_path, encoding="utf-8") as f:
                files[rel_path] = f.read()
    return files


def test_vulnerable_app_triggers_every_rule():
    files = _load_dir(os.path.join(FIXTURES_DIR, "vulnerable_app"))
    result = scan_files(files)
    rule_ids = {finding.rule_id for finding in result.findings}
    assert rule_ids == ALL_RULE_IDS


def test_safe_app_has_no_findings():
    files = _load_dir(os.path.join(FIXTURES_DIR, "safe_app"))
    result = scan_files(files)
    assert result.findings == []

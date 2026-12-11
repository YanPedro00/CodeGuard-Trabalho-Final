"""Orquestra a aplicação das regras sobre um conjunto de arquivos."""
import os

from .models import Finding, ScanResult
from .rules import RULES


def _extension(file_path: str) -> str:
    return os.path.splitext(file_path)[1].lower()


def scan_source(file_path: str, content: str, rules: list | None = None) -> list[Finding]:
    """Escaneia o conteúdo de um único arquivo e retorna os achados."""
    rules = RULES if rules is None else rules
    ext = _extension(file_path)
    lines = content.splitlines()
    findings: list[Finding] = []

    for rule in rules:
        if ext not in rule.languages:
            continue

        if rule.matcher is not None:
            for line_number in rule.matcher(lines):
                findings.append(
                    Finding(
                        rule=rule,
                        file_path=file_path,
                        line_number=line_number,
                        line_content=lines[line_number - 1].strip(),
                    )
                )
        else:
            for line_number, line in enumerate(lines, start=1):
                if rule.pattern.search(line):
                    findings.append(
                        Finding(
                            rule=rule,
                            file_path=file_path,
                            line_number=line_number,
                            line_content=line.strip(),
                        )
                    )

    return findings


def scan_files(files: dict[str, str], rules: list | None = None) -> ScanResult:
    """Escaneia um conjunto {caminho: conteúdo} e agrega os achados."""
    result = ScanResult()
    for file_path, content in files.items():
        result.findings.extend(scan_source(file_path, content, rules))
        result.files_scanned += 1
    return result

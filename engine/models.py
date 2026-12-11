"""Modelos de dados do motor de regras do CodeGuard."""
from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass, field
from enum import Enum


class Severity(Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"

    @property
    def label(self) -> str:
        return {"high": "Alta", "medium": "Média", "low": "Baixa"}[self.value]


@dataclass(frozen=True)
class Rule:
    id: str
    title: str
    category: str
    severity: Severity
    languages: frozenset[str]
    description: str
    recommendation: str
    pattern: re.Pattern | None = None
    # Para regras que precisam olhar algumas linhas à frente/atrás (ex: rota sem
    # auth), em vez de um regex de linha única. Recebe as linhas do arquivo e
    # retorna os números de linha (1-indexados) onde o achado ocorre.
    matcher: Callable[[list[str]], list[int]] | None = None

    def __post_init__(self) -> None:
        if self.pattern is None and self.matcher is None:
            raise ValueError(f"Regra {self.id} precisa de 'pattern' ou 'matcher'")


@dataclass
class Finding:
    rule: Rule
    file_path: str
    line_number: int
    line_content: str

    @property
    def rule_id(self) -> str:
        return self.rule.id

    @property
    def title(self) -> str:
        return self.rule.title

    @property
    def category(self) -> str:
        return self.rule.category

    @property
    def severity(self) -> Severity:
        return self.rule.severity

    @property
    def description(self) -> str:
        return self.rule.description

    @property
    def recommendation(self) -> str:
        return self.rule.recommendation


@dataclass
class ScanResult:
    findings: list[Finding] = field(default_factory=list)
    files_scanned: int = 0

    @property
    def counts_by_severity(self) -> dict[str, int]:
        counts = {s.value: 0 for s in Severity}
        for finding in self.findings:
            counts[finding.severity.value] += 1
        return counts

    @property
    def counts_by_category(self) -> dict[str, int]:
        counts: dict[str, int] = {}
        for finding in self.findings:
            counts[finding.category] = counts.get(finding.category, 0) + 1
        return counts

    @property
    def findings_by_file(self) -> dict[str, list[Finding]]:
        grouped: dict[str, list[Finding]] = {}
        for finding in self.findings:
            grouped.setdefault(finding.file_path, []).append(finding)
        return grouped

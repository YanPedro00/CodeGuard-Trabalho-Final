"""Regras para segredos hardcoded e credenciais em texto puro."""
import re

from ..models import Rule, Severity

RULES = [
    Rule(
        id="SEC-001",
        title="Segredo/API key hardcoded",
        category="A02:2021 - Cryptographic Failures",
        severity=Severity.HIGH,
        languages=frozenset({".py", ".js", ".ts", ".jsx", ".tsx", ".env", ".json"}),
        pattern=re.compile(
            r'(?i)["\']?(?:api[_-]?key|secret[_-]?key|crypto[_-]?key|private[_-]?key'
            r'|encryption[_-]?key|access[_-]?token|auth[_-]?token|secret)'
            r'["\']?\]?\s*[:=]\s*["\'][A-Za-z0-9_\-/+=]{8,}["\']'
        ),
        description=(
            "Um valor sensível (chave de API, token ou segredo) está embutido "
            "diretamente no código-fonte. Qualquer pessoa com acesso ao "
            "repositório ou ao artefato compilado pode extrair essa credencial."
        ),
        recommendation=(
            "Mova o segredo para uma variável de ambiente ou um cofre de "
            "segredos (ex: Vault, AWS Secrets Manager, variáveis de CI/CD) e "
            "carregue-o em tempo de execução. Revogue e rotacione a credencial "
            "exposta."
        ),
    ),
    Rule(
        id="SEC-002",
        title="Senha em texto puro ou credencial em string de conexão",
        category="A02:2021 - Cryptographic Failures",
        severity=Severity.HIGH,
        languages=frozenset({".py", ".js", ".ts", ".jsx", ".tsx", ".env", ".json"}),
        pattern=re.compile(
            r'(?i)(?:["\']?(?:password|passwd|pwd)["\']?\]?\s*[:=]\s*["\'][^"\']{3,}["\'])'
            r'|(?:(?:mysql|postgres(?:ql)?|mongodb)(?:\+\w+)?://[^:/\s]+:[^@\s]+@)'
        ),
        description=(
            "Uma senha ou credencial de acesso a banco de dados está escrita "
            "diretamente no código-fonte, em vez de ser carregada de forma segura."
        ),
        recommendation=(
            "Use variáveis de ambiente ou um gerenciador de segredos para "
            "armazenar credenciais. Nunca versione senhas em texto puro."
        ),
    ),
]

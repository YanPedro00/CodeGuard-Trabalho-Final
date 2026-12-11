"""Regra heurística de rota sem proteção de autenticação/autorização.

Diferente das demais regras (regex de linha única), esta precisa olhar uma
janela de linhas ao redor do decorator de rota para checar se há algum
indício de autenticação/autorização por perto. É uma heurística best-effort,
não uma análise de fluxo de dados real — está documentada como tal em
docs/rules.md.
"""
import re

from ..models import Rule, Severity

ROUTE_DECORATOR = re.compile(
    r'(?i)@\w+(\.\w+)?\.route\(|\brouter\.(get|post|put|delete|patch)\('
    # a forma "app.get(/post(/..." é ambígua no Express: também é usada como
    # getter de configuração (ex: app.get('trust proxy fn')), que tem só 1
    # argumento. Exigir uma vírgula reduz falsos positivos nesse caso sem
    # perder rotas reais, que sempre têm path + pelo menos um handler.
    r'|\bapp\.(get|post|put|delete|patch)\([^)]*,'
)
AUTH_KEYWORDS = re.compile(
    r'(?i)login_required|jwt_required|permission_required|@requires_auth'
    r'|is_authenticated|authenticate|check_auth|@auth\.|verify_token'
)

LOOKBEHIND = 3
LOOKAHEAD = 8


def find_unprotected_routes(lines: list[str]) -> list[int]:
    hits = []
    for i, line in enumerate(lines):
        if ROUTE_DECORATOR.search(line):
            window_start = max(0, i - LOOKBEHIND)
            window_end = min(len(lines), i + LOOKAHEAD)
            window = "\n".join(lines[window_start:window_end])
            if not AUTH_KEYWORDS.search(window):
                hits.append(i + 1)
    return hits


RULES = [
    Rule(
        id="SEC-007",
        title="Rota sem proteção de autenticação/autorização",
        category="A01:2021 - Broken Access Control",
        severity=Severity.HIGH,
        languages=frozenset({".py", ".js", ".ts", ".jsx", ".tsx"}),
        matcher=find_unprotected_routes,
        description=(
            "Uma rota foi declarada sem nenhum indício de verificação de "
            "autenticação/autorização nas linhas próximas (ex: decorators "
            "como `@login_required` ou chamadas de verificação de token)."
        ),
        recommendation=(
            "Adicione um middleware/decorator de autenticação e autorização "
            "à rota, verificando identidade e permissões antes de executar a "
            "lógica de negócio."
        ),
    )
]

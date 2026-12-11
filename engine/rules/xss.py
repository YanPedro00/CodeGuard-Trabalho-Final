"""Regra de renderização vulnerável a XSS."""
import re

from ..models import Rule, Severity

RULES = [
    Rule(
        id="SEC-006",
        title="Renderização potencialmente vulnerável a XSS",
        category="A03:2021 - Injection",
        severity=Severity.HIGH,
        languages=frozenset({".py", ".js", ".ts", ".jsx", ".tsx", ".html"}),
        pattern=re.compile(
            r'(?i)(\.innerHTML\s*=(?!=)'
            r'|dangerouslySetInnerHTML'
            r'|\{\{.*\|\s*safe\s*\}\}'
            r'|render_template_string\(\s*(f["\']|["\'][^"\']*["\']\s*\+)'
            r'|document\.write\()'
        ),
        description=(
            "O código insere conteúdo diretamente no DOM/HTML sem escapar, ou "
            "desativa o escape automático do template engine. Se o conteúdo "
            "incluir entrada do usuário, isso permite Cross-Site Scripting (XSS)."
        ),
        recommendation=(
            "Prefira `textContent` ou os mecanismos de binding seguros do "
            "framework em vez de `innerHTML`/`dangerouslySetInnerHTML`. Em "
            "templates Jinja2, não use o filtro `|safe` sobre dados do "
            "usuário; deixe o escape automático ativo."
        ),
    ),
]

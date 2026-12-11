"""Regras de injeção: SQL injection, command injection e eval/exec inseguro."""
import re

from ..models import Rule, Severity

RULES = [
    Rule(
        id="SEC-003",
        title="Possível SQL Injection (consulta montada por concatenação)",
        category="A03:2021 - Injection",
        severity=Severity.HIGH,
        languages=frozenset({".py", ".js", ".ts", ".jsx", ".tsx"}),
        pattern=re.compile(
            r'(?i)\.(execute|executemany|query)\(\s*'
            r'(f["\']|["\'][^"\']*["\']\s*\+|`[^`]*\$\{)'
            r'|f["\'][^"\']*\b(?:select|insert|update|delete)\b'
        ),
        description=(
            "Uma consulta SQL está sendo construída por concatenação de "
            "strings, f-string ou template literal com dados que podem vir do "
            "usuário, permitindo injeção de SQL. Isso também é sinalizado "
            "quando a f-string com a consulta é montada numa variável e só "
            "passada para .execute()/.query() em outra linha."
        ),
        recommendation=(
            "Use consultas parametrizadas/prepared statements (ex: "
            "`cursor.execute(\"...WHERE id = %s\", (id,))`) em vez de montar a "
            "query manualmente."
        ),
    ),
    Rule(
        id="SEC-004",
        title="Possível Command Injection",
        category="A03:2021 - Injection",
        severity=Severity.HIGH,
        languages=frozenset({".py", ".js", ".ts", ".jsx", ".tsx"}),
        pattern=re.compile(
            r'(?i)(os\.system\(|os\.popen\('
            r'|subprocess\.(?:call|run|Popen)\([^)]*shell\s*=\s*True'
            r'|child_process\.exec(?:Sync)?\()'
        ),
        description=(
            "O código executa um comando de sistema operacional de forma que "
            "pode incorporar entrada externa, permitindo que um atacante "
            "injete comandos arbitrários."
        ),
        recommendation=(
            "Evite `shell=True`/`os.system`. Prefira chamar o executável com "
            "uma lista de argumentos fixa (ex: `subprocess.run([...], "
            "shell=False)`) e nunca interpole entrada do usuário no comando."
        ),
    ),
    Rule(
        id="SEC-005",
        title="Uso inseguro de eval/exec",
        category="A03:2021 - Injection",
        severity=Severity.MEDIUM,
        languages=frozenset({".py", ".js", ".ts", ".jsx", ".tsx"}),
        pattern=re.compile(r'(?i)\b(eval|exec)\('),
        description=(
            "`eval`/`exec` executa uma string como código. Se essa string "
            "incluir qualquer entrada externa, isso permite execução de "
            "código arbitrário."
        ),
        recommendation=(
            "Evite `eval`/`exec` sobre dados dinâmicos. Utilize estruturas de "
            "dados (ex: `json.loads`), mapas de despacho de funções ou "
            "bibliotecas de parsing seguras no lugar."
        ),
    ),
]

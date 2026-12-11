"""Regras de criptografia fraca e configuração insegura."""
import re

from ..models import Rule, Severity

RULES = [
    Rule(
        id="SEC-008",
        title="Hash fraco usado para senha",
        category="A02:2021 - Cryptographic Failures",
        severity=Severity.MEDIUM,
        languages=frozenset({".py", ".js", ".ts", ".jsx", ".tsx"}),
        pattern=re.compile(
            r'(?i)(hashlib\.(md5|sha1)\(|crypto\.createHash\(\s*["\'](md5|sha1)["\'])'
        ),
        description=(
            "MD5 e SHA-1 são algoritmos de hash rápidos e quebrados para uso "
            "em senhas — são vulneráveis a ataques de força bruta e colisão, "
            "e não possuem salt/custo configurável."
        ),
        recommendation=(
            "Use um algoritmo de hash de senha com custo configurável, como "
            "bcrypt, scrypt ou Argon2 (ex: `bcrypt.hashpw` em Python, "
            "`argon2` em Node.js)."
        ),
    ),
    Rule(
        id="SEC-009",
        title="Desserialização insegura",
        category="A08:2021 - Software and Data Integrity Failures",
        severity=Severity.HIGH,
        languages=frozenset({".py"}),
        pattern=re.compile(
            r'(?i)(pickle\.loads?\(|yaml\.load\((?!.*SafeLoader))'
        ),
        description=(
            "`pickle` e `yaml.load` sem `Loader=SafeLoader` podem executar "
            "código arbitrário ao desserializar dados controlados por um "
            "atacante."
        ),
        recommendation=(
            "Use `yaml.safe_load` em vez de `yaml.load`, e evite `pickle` "
            "para dados não confiáveis — prefira formatos seguros como JSON."
        ),
    ),
    Rule(
        id="SEC-010",
        title="CORS mal configurado (origem liberada para todos)",
        category="A05:2021 - Security Misconfiguration",
        severity=Severity.MEDIUM,
        languages=frozenset({".py", ".js", ".ts", ".jsx", ".tsx"}),
        pattern=re.compile(
            r'(?i)(access-control-allow-origin[^\n]{0,40}["\']\*["\']'
            r'|CORS\([^)]*origins\s*=\s*["\']\*["\']'
            r'|cors\(\{\s*origin\s*:\s*["\']\*["\'])'
        ),
        description=(
            "O cabeçalho CORS está liberando acesso para qualquer origem "
            "(`*`), o que pode permitir que sites maliciosos leiam respostas "
            "da API em nome de um usuário autenticado."
        ),
        recommendation=(
            "Restrinja `Access-Control-Allow-Origin` a uma lista explícita de "
            "domínios confiáveis em vez de usar `*`, especialmente em rotas "
            "que exigem autenticação."
        ),
    ),
    Rule(
        id="SEC-011",
        title="Debug mode habilitado",
        category="A05:2021 - Security Misconfiguration",
        severity=Severity.MEDIUM,
        languages=frozenset({".py", ".js", ".ts", ".jsx", ".tsx"}),
        pattern=re.compile(
            r'(?i)(app\.run\([^)]*debug\s*=\s*True|DEBUG\s*=\s*True)'
        ),
        description=(
            "O modo debug está habilitado. Em produção, isso pode expor "
            "stack traces detalhados, código-fonte e, em alguns frameworks, "
            "um console interativo que executa código arbitrário."
        ),
        recommendation=(
            "Desative o modo debug em produção e controle-o por variável de "
            "ambiente (ex: `debug=os.environ.get('FLASK_DEBUG') == '1'`)."
        ),
    ),
]

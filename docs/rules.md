# Catálogo de regras

Cada regra do CodeGuard vive em `engine/rules/` como um objeto `Rule` declarativo
(id, título, categoria OWASP, severidade, linguagens-alvo, regex ou heurística,
descrição e recomendação). A maioria aplica um regex linha a linha; duas regras
(`SEC-007`) usam uma heurística que olha algumas linhas ao redor.

| ID | Título | Categoria OWASP (2021) | Severidade | Arquivo |
|----|--------|-------------------------|------------|---------|
| SEC-001 | Segredo/API key hardcoded | A02 Cryptographic Failures | Alta | `secrets.py` |
| SEC-002 | Senha em texto puro / credencial em connection string | A02 Cryptographic Failures | Alta | `secrets.py` |
| SEC-003 | Possível SQL Injection | A03 Injection | Alta | `injection.py` |
| SEC-004 | Possível Command Injection | A03 Injection | Alta | `injection.py` |
| SEC-005 | Uso inseguro de `eval`/`exec` | A03 Injection | Média | `injection.py` |
| SEC-006 | Renderização vulnerável a XSS | A03 Injection | Alta | `xss.py` |
| SEC-007 | Rota sem autenticação/autorização | A01 Broken Access Control | Alta | `auth.py` |
| SEC-008 | Hash fraco para senha (MD5/SHA-1) | A02 Cryptographic Failures | Média | `crypto_config.py` |
| SEC-009 | Desserialização insegura (`pickle`/`yaml.load`) | A08 Software and Data Integrity Failures | Alta | `crypto_config.py` |
| SEC-010 | CORS liberado para qualquer origem (`*`) | A05 Security Misconfiguration | Média | `crypto_config.py` |
| SEC-011 | Debug mode habilitado | A05 Security Misconfiguration | Média | `crypto_config.py` |

## Exemplos vulnerável vs. corrigido

### SEC-001 — Segredo hardcoded
```python
# vulnerável
API_KEY = "sk_live_51Hh8f9JZQ0abcdEFGhijK"

# corrigido
API_KEY = os.environ.get("API_KEY")
```

### SEC-002 — Senha em texto puro
```python
# vulnerável
DB_URL = "postgresql://admin:hunter2@db.internal:5432/prod"

# corrigido
DB_URL = os.environ.get("DATABASE_URL")
```

### SEC-003 — SQL Injection
```python
# vulnerável
cursor.execute(f"SELECT * FROM users WHERE id = {user_id}")

# corrigido
cursor.execute("SELECT * FROM users WHERE id = %s", (user_id,))
```

### SEC-004 — Command Injection
```python
# vulnerável
os.system("cat " + filename)

# corrigido
subprocess.run(["cat", filename], shell=False)
```

### SEC-005 — eval/exec inseguro
```python
# vulnerável
result = eval(user_expression)

# corrigido
result = json.loads(user_expression)  # ou um parser dedicado
```

### SEC-006 — XSS
```javascript
// vulnerável
el.innerHTML = userComment;

// corrigido
el.textContent = userComment;
```

### SEC-007 — Rota sem proteção
```python
# vulnerável
@app.route('/admin/delete-user', methods=['POST'])
def delete_user():
    ...

# corrigido
@app.route('/admin/delete-user', methods=['POST'])
@login_required
def delete_user():
    ...
```

### SEC-008 — Hash fraco
```python
# vulnerável
password_hash = hashlib.md5(password.encode()).hexdigest()

# corrigido
password_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt())
```

### SEC-009 — Desserialização insegura
```python
# vulnerável
config = yaml.load(data)

# corrigido
config = yaml.load(data, Loader=yaml.SafeLoader)
```

### SEC-010 — CORS mal configurado
```python
# vulnerável
CORS(app, origins='*')

# corrigido
CORS(app, origins=["https://app.minhaempresa.com"])
```

### SEC-011 — Debug mode habilitado
```python
# vulnerável
app.run(debug=True)

# corrigido
app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
```

## Limitações conhecidas (heurísticas, não análise de fluxo de dados)

- As regras são baseadas em **regex/padrões textuais**, não em uma árvore sintática
  (AST) completa. Isso significa que uma variável renomeada ou um padrão incomum
  pode escapar da detecção (falso negativo), e um comentário ou string parecida
  com o padrão pode ser apontada indevidamente (falso positivo).
- **SEC-007** (rota sem proteção) é a heurística mais sensível a falsos positivos:
  ela olha algumas linhas ao redor do decorator de rota procurando por termos
  como `login_required`. Uma rota legitimamente pública (ex: `/login`,
  `/health-check`) sempre será sinalizada, pois a ferramenta não sabe
  distinguir "pública por design" de "esquecida sem proteção". Isso é esperado
  e deve ser triado manualmente pelo revisor.
- O conjunto de regras é pequeno e focado nos padrões citados no enunciado do
  projeto — não é um SAST completo nem cobre todas as variações de cada
  vulnerabilidade.
- **Chamadas quebradas em múltiplas linhas** (comuns com formatadores como
  Black/Prettier) podem escapar da detecção, já que o scanner aplica os
  regexes linha a linha: `subprocess.Popen(\n    cmd, shell=True\n)` não é
  reconhecido porque `shell=True` não está na mesma linha de `Popen(`.
- **Comentários e texto de documentação não são removidos** antes de aplicar
  as regras. Um comentário ou um bloco de documentação que cite
  `eval()`, `os.system()` ou `app.get('/rota', handler)` como exemplo pode
  ser apontado como se fosse código real.

Essas limitações (e várias outras, mais específicas de cada regra) foram
confirmadas rodando o CodeGuard contra código real de projetos conhecidos do
GitHub — ver [`../benchmark/BENCHMARK.md`](../benchmark/BENCHMARK.md) para a
metodologia completa e os números antes/depois das correções que esse
processo motivou.

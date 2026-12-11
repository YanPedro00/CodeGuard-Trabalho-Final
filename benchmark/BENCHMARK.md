# Benchmark do CodeGuard contra código real do GitHub

## Objetivo

Até aqui, o CodeGuard só tinha sido validado contra os próprios fixtures
sintéticos do projeto (`tests/fixtures/vulnerable_app` e `safe_app`), escritos
por nós mesmos — um teste parcial, já que tende a confirmar exatamente o que
as regras foram desenhadas para achar. Este benchmark mede a qualidade real da
ferramenta contra **código de terceiros, já existente no GitHub**, que nunca
foi visto durante o desenvolvimento das regras.

## Metodologia

1. Foram selecionados 4 corpora públicos e reconhecidos pela comunidade de
   segurança, cobrindo os dois lados do problema (código vulnerável conhecido
   e código limpo de produção):

   | Fonte | O que é | Papel no benchmark |
   |---|---|---|
   | [PyCQA/bandit](https://github.com/PyCQA/bandit) — `examples/` | Arquivos de teste do linter de segurança oficial do Python, cada um isolando um padrão específico | Vulnerabilidades sintéticas, mas com gabarito muito preciso (referência da indústria) |
   | [OWASP/NodeGoat](https://github.com/OWASP/NodeGoat) | App Node.js/Express propositalmente vulnerável (ensino do OWASP Top 10) | Código JS "real", com vulnerabilidades documentadas pelo próprio projeto |
   | [adeyosemanputra/pygoat](https://github.com/adeyosemanputra/pygoat) (OWASP PyGoat) | App Django/Flask propositalmente vulnerável (ensino do OWASP Top 10 em Python) | Código Python "real", incluindo a versão CORRIGIDA de cada laboratório (`secure-fix.html`) |
   | [psf/requests](https://github.com/psf/requests) e [expressjs/express](https://github.com/expressjs/express) | Bibliotecas de produção maduras e amplamente auditadas | Mede falso positivo em código real, não trivial, sem as vulnerabilidades procuradas |

   Os arquivos ficam em `benchmark/sources/`, cada diretório com um
   `SOURCE.md` com o link, a licença e a data do download. **Nenhum desses
   arquivos é executado** — o CodeGuard só lê o texto, exatamente como faria
   via upload na interface web.

2. Para cada um dos 55 arquivos baixados, o conteúdo foi lido manualmente e
   anotado em `benchmark/ground_truth.json` com:
   - `expected`: quais regras o CodeGuard **deveria** encontrar (mede recall);
   - `known_gaps`: vulnerabilidades reais presentes que o CodeGuard **não
     tem regra para detectar** — limite de escopo documentado, não bug;
   - `expected_false_positives`: regras que disparam por um motivo conhecido
     e não relacionado a bug (texto de documentação, algoritmo exigido por
     protocolo, etc);
   - `safe_line_ranges`: para arquivos que misturam trecho bom e ruim, linhas
     onde nenhum achado deveria cair (mede precisão linha a linha).

3. `benchmark/run_benchmark.py` roda o motor de regras do CodeGuard
   (`engine.scanner.scan_source`) contra cada arquivo e compara com o
   gabarito, classificando cada achado como esperado, falso negativo, falso
   positivo documentado, ou **achado não documentado** (candidato real a bug,
   que exige investigação).

## Resultado

| Métrica | Antes do benchmark | Depois das correções |
|---|---|---|
| Recall (ocorrências esperadas detectadas) | 35/40 (87,5%) | **40/40 (100%)** |
| Falsos negativos | 5 | **0** |
| Achados não documentados (possíveis bugs) | 2 | **0** |
| Violações de precisão em trecho declarado seguro | 0 | 0 |

(Os números "antes" foram obtidos rodando o benchmark com as regras na forma
anterior a este processo, contra o mesmo gabarito já corrigido — ver seção
"Erros no próprio gabarito" abaixo sobre por que o gabarito precisou de
correção.)

55 arquivos de 4 fontes diferentes, 40 ocorrências esperadas no total,
18 arquivos com pelo menos uma vulnerabilidade real fora do escopo atual do
CodeGuard (`known_gaps`), 6 arquivos com falso positivo conhecido e
documentado (`expected_false_positives`).

## O que o benchmark encontrou e corrigimos

Rodar contra código real (em vez dos nossos próprios fixtures) expôs 4 gaps
genuínos nas regras, todos corrigidos em `engine/rules/`:

1. **SEC-001 não reconhecia segredos em estilo dict/bracket.**
   `app.config["SECRET_KEY"] = "..."` (Flask) não batia com o regex, que
   exigia `CHAVE = "valor"` sem colchetes/aspas ao redor do nome. Achado no
   próprio `pygoat/labs/command_injection_lab.py`.
2. **SEC-001 exigia o nome da variável conter literalmente "secret_key" ou
   "api_key".** O NodeGoat usa `cookieSecret` e `cryptoKey` — nomes que
   contêm "secret"/"key" mas não no formato esperado. Ampliamos a lista de
   palavras-chave (`secret` isolado, `crypto_key`, `private_key`,
   `encryption_key`) e passamos a aceitar aspas/colchetes ao redor da chave.
3. **SEC-002 não reconhecia `"password": "valor"` (chave entre aspas, estilo
   dict/JSON).** Só reconhecia `password = "valor"` sem aspas na chave.
   Achado no `pygoat/labs/broken_auth_lab.py`, que guarda usuários como
   `{"password": "admin123", ...}` — exatamente o padrão "senha em texto
   puro" que o enunciado do projeto pede para detectar.
4. **SEC-003 não detectava SQL Injection quando a query é montada numa
   variável e só executada em outra linha.** `sql_query = f"SELECT ... "`
   seguido de `cursor.execute(sql_query)` em outra linha não disparava nada,
   porque o regex original só olhava a própria linha do `.execute(`. Esse é
   exatamente o padrão do `pygoat/labs/sql_injection_lab.py` — a
   vulnerabilidade mais central dentre as que o projeto pede para cobrir.
5. **SEC-007 confundia `app.get(nome)` (getter de configuração do Express)
   com `app.get(rota, handler)` (registro de rota).** Encontrado escaneando
   o próprio código-fonte do framework Express (`app.get('trust proxy
   fn')`). Corrigido exigindo uma vírgula (ou seja, pelo menos 2 argumentos)
   na forma ambígua `app.get(`/`app.post(`/etc — `router.get(` e
   `@app.route(` continuam sem essa exigência, pois não têm essa ambiguidade.

Os 4 regexes corrigidos (itens 1-4 em `secrets.py`/`injection.py`, item 5 em
`auth.py`) ganharam testes de regressão novos em `tests/test_rules_secrets.py`,
`tests/test_rules_injection.py` e `tests/test_rules_auth.py` — a suíte de
testes do projeto foi de 36 para 43 testes.

## Erros no próprio gabarito

Dois achados que pareciam "falso positivo do CodeGuard" numa primeira
passagem eram, na verdade, **erros na minha própria anotação manual do
gabarito**: em `bandit-examples/yaml_load.py`, eu tinha marcado como "seguras"
duas linhas (`yaml.load(ystr)` sem Loader, e
`yaml.load("{}", Loader=yaml.Loader)`) que são vulneráveis de verdade — o
CodeGuard estava certo, o gabarito é que estava errado. Fica registrado aqui
porque é um lembrete útil: um benchmark manual também pode ter erros, e vale a
pena desconfiar do gabarito antes de "corrigir" a ferramenta.

## Limitações que o benchmark confirmou (e decidimos não resolver agora)

Nem todo gap vale a pena corrigir — alguns exigiriam sair do escopo de
"regras simples" que o projeto pede. Documentados em `docs/rules.md` e no
gabarito (`known_gaps`), destacam-se:

- **Chamadas quebradas em múltiplas linhas.** Formatadores como Black
  quebram `subprocess.Popen(comando, shell=True, ...)` em várias linhas; o
  scanner, por ser linha a linha, não vê `shell=True` na mesma linha de
  `subprocess.Popen(`. Confirmado no `pygoat/labs/command_injection_lab.py`.
  Resolver isso direito exigiria juntar janelas de várias linhas antes de
  aplicar os regexes, o que aumenta bastante o risco de novos falsos
  positivos — decidimos não implementar agora.
- **Comentários e texto de documentação não são ignorados.** O CodeGuard
  aplica as regras no texto bruto, sem remover comentários. Isso gerou um
  falso positivo real no próprio código-fonte do Express (um bloco de
  comentário JSDoc que mostra `app.get(...)` como exemplo) e nos templates
  `secure-fix.html` do PyGoat (que citam `eval()`/`os.system()`/
  `pickle.loads()` como texto explicando o que NÃO fazer).
- **Vulnerabilidades específicas de ORM/framework não cobertas por regra
  nenhuma**: injeção via Django `.extra()`/`RawSQL()`, NoSQL injection do
  MongoDB (NodeGoat), SSRF, verificação de certificado TLS desabilitada
  (`verify=False` do `requests`), verificação de host key do SSH desabilitada
  (paramiko), `hashlib.new('md5')` (variação de `hashlib.md5(`), Django
  `mark_safe()`, `Environment(autoescape=False)` do Jinja2, e SSTI via
  geração dinâmica de arquivo de template. Nenhuma dessas é um "bug" — são,
  simplesmente, categorias de vulnerabilidade que as 11 regras atuais não
  foram desenhadas para cobrir. Ampliar a cobertura para esses casos é uma
  boa direção de trabalho futuro (ver `docs/architecture.md`).

## Comparação com ferramentas concorrentes de verdade

A primeira versão deste benchmark comparava o CodeGuard só contra um gabarito
escrito à mão — não contra nenhuma ferramenta concorrente rodando de
verdade. Isso é uma lacuna real: um benchmark fica mais honesto quando mede
contra alguém que já resolve parte do mesmo problema. Corrigido aqui rodando
dois linters de segurança estabelecidos contra o mesmo corpus:

- **[Bandit](https://github.com/PyCQA/bandit) 1.9.4** (o próprio linter cujos
  exemplos usamos como fonte) — cobre `bandit-examples/`, `pygoat/labs/` e
  `clean-baseline/requests/` (31 arquivos Python).
- **[ESLint](https://eslint.org/) 8 + [eslint-plugin-security](https://github.com/eslint-community/eslint-plugin-security) 4**
  (linter de segurança de referência para Node.js) — cobre `nodegoat/` e
  `clean-baseline/express/` (14 arquivos JavaScript).

Configuração em `benchmark/competitors/` (`.eslintrc.json` e o resultado
bruto de cada ferramenta em JSON). Comandos usados:

```bash
# Python
bandit -r benchmark/sources/bandit-examples benchmark/sources/pygoat/labs \
          benchmark/sources/clean-baseline/requests -f json

# JavaScript
cd benchmark/competitors/eslint-project
npx eslint --ext .js ../../sources/nodegoat ../../sources/clean-baseline/express
```

### Números brutos (volume, não precisão)

| | Arquivos | Achados brutos | Nº de categorias/checks distintos usados |
|---|---|---|---|
| **Bandit** (Python) | 31 | 308 | 29 checks |
| **CodeGuard** (mesmo subset Python) | 31 | 120 | 7 regras aplicáveis a `.py` |
| **eslint-plugin-security** (JS) | 14 | 33 | 5 regras |
| **CodeGuard** (mesmo subset JS) | 14 | 9 | 2 regras aplicáveis a `.js` |

Bandit acha quase 3× mais que o CodeGuard no mesmo código Python — esperado,
já que é uma ferramenta madura com ~190 checks desenvolvidos ao longo de
anos, não um protótipo de disciplina. Também vale notar que uma fração dos
308 achados do Bandit são avisos de baixa severidade sobre a própria
**importação** de um módulo arriscado (ex: `import pickle`, `import
subprocess` disparam um aviso "blacklist" nível baixo só por existir o
import), não necessariamente um uso vulnerável confirmado — não verificamos
manualmente a precisão de todos os 308 achados do Bandit, então essa
contagem mede cobertura/volume, não "308 vulnerabilidades reais".

### O que cada ferramenta cobre (mapeamento por categoria)

| Categoria | CodeGuard | Bandit | eslint-plugin-security |
|---|---|---|---|
| Segredo/senha hardcoded | SEC-001/SEC-002 | B105/B106/B107 (`hardcoded_password_*`) | — (nenhuma regra) |
| SQL Injection | SEC-003 | B608 (`hardcoded_sql_expressions`) | — |
| Command Injection | SEC-004 | B602/B603/B604/B605 (`subprocess_*`) | `detect-child-process` (não disparou nos nossos arquivos) |
| eval/exec inseguro | SEC-005 | B307/B102 | `detect-eval-with-expression` ✅ (3 achados, overlap real) |
| XSS | SEC-006 | B701 (`jinja2_autoescape_false`), mas **não** cobre `\|safe`/`mark_safe` | — |
| Rota sem autenticação | SEC-007 | **nenhum equivalente** | — |
| Hash fraco (MD5/SHA1) | SEC-008 | B324 (`hashlib`) | — |
| Desserialização insegura | SEC-009 | B301/B506 (`pickle`/`yaml_load`) | — |
| CORS liberado (`*`) | SEC-010 | **nenhum equivalente** | — |
| Debug mode | SEC-011 | B201 (`flask_debug_true`) | — |
| — | — | B501 TLS sem verificação, B507 SSH sem host-key, B610/B611 Django `.extra()`/`RawSQL`, B104 bind em `0.0.0.0`, B703 `mark_safe` | `detect-object-injection`, `detect-unsafe-regex` (ReDoS), `detect-non-literal-require`, `detect-possible-timing-attacks` |

### Achados concretos da comparação

1. **Bandit usa AST de verdade — e isso se mostra na prática.** Em
   `pygoat/labs/command_injection_lab.py`, o `subprocess.Popen(\n   command,
   shell=True, ...\n)` está quebrado em 3 linhas. O Bandit (B602) encontrou
   mesmo assim, porque analisa a árvore sintática da chamada, não o texto
   linha a linha. O CodeGuard **não** encontrou — essa é exatamente a
   limitação de "chamadas quebradas em múltiplas linhas" já documentada
   acima, agora confirmada lado a lado contra uma ferramenta que não tem esse
   problema.
2. **Bandit é mais preciso num caso onde o CodeGuard erra.** O Bandit **não**
   disparou nada em `clean-baseline/requests/auth.py`, porque entende o
   parâmetro `usedforsecurity=False` do `hashlib.md5()`/`hashlib.sha1()`
   (uso de MD5/SHA1 exigido pelo protocolo HTTP Digest Auth, não para
   senha). O CodeGuard dispara SEC-008 ali (falso positivo já documentado no
   gabarito) — o Bandit mostra que dá para resolver esse caso específico,
   ao custo de uma regra bem mais sofisticada que olha argumentos nomeados.
3. **O CodeGuard cobre uma categoria que o Bandit simplesmente não tenta
   (SEC-007, rota sem autenticação).** Bandit analisa Python de forma
   genérica e não entende semântica de framework web (não sabe o que é uma
   rota Flask/Express nem o que "protegida" significa) — não existe nenhum
   check equivalente em nenhuma das ~190 regras do Bandit. O mesmo vale para
   CORS liberado (SEC-010). Isso não torna o CodeGuard "melhor" que o
   Bandit (ele é, globalmente, uma ferramenta muito mais madura), mas mostra
   que a trilha escolhida (revisão orientada a padrões de aplicação web,
   não só a Python em geral) ocupa um espaço que um linter Python genérico
   não cobre.
4. **`eslint-plugin-security` mira um problema quase completamente
   diferente do CodeGuard.** De 33 achados, 27 são `detect-object-injection`
   (um alerta genérico e notoriamente ruidoso sobre `obj[chave]`, usado para
   prevenir prototype pollution) e o resto é ReDoS, `require()` dinâmico e
   timing attack — nenhuma dessas é uma categoria do enunciado do projeto
   (segredo hardcoded, SQLi, XSS, auth). O único overlap real é
   `detect-eval-with-expression`, que bateu exatamente com o SEC-005 do
   CodeGuard em `nodegoat/routes/contributions.js`. Ou seja: para as
   categorias que o projeto pede (estilo OWASP Top 10 de aplicação web), o
   linter de segurança mais usado do ecossistema Node.js **não é um
   concorrente direto** — ele resolve outro problema.

### Conclusão honesta

Em amplitude e profundidade, o CodeGuard **não compete** com o Bandit — e
não deveria, dado o escopo explícito do enunciado ("não se espera... uma
solução industrial de análise estática"). O valor do CodeGuard não está em
ter mais regras que um linter maduro, e sim em: (a) cobrir num só lugar,
de forma unificada, uma lista enxuta de padrões ligados especificamente ao
OWASP Top 10 de aplicações web (segredo, SQLi, XSS, auth, CORS) atravessando
Python **e** JavaScript/TypeScript ao mesmo tempo — nem Bandit (só Python)
nem eslint-plugin-security (focado em outras categorias) fazem isso; e (b)
apresentar cada achado com descrição do problema e recomendação de correção
direto numa interface web, pensado para revisão humana, não só para rodar em
pipeline de CI.

## Como reproduzir

```bash
cd codeguard
source .venv/bin/activate
python benchmark/run_benchmark.py
```

O script imprime um resumo e grava o detalhe por arquivo em
`benchmark/results.json`.

Para reproduzir a comparação com os concorrentes:

```bash
# Bandit (precisa estar no venv do projeto)
pip install bandit
bandit -r benchmark/sources/bandit-examples benchmark/sources/pygoat/labs \
          benchmark/sources/clean-baseline/requests -f json \
          -o benchmark/competitors/bandit_results.json

# ESLint + eslint-plugin-security
cd benchmark/competitors/eslint-project
npm install --no-save eslint@8 eslint-plugin-security@4
./node_modules/.bin/eslint --no-eslintrc -c .eslintrc.json --ext .js \
  ../../sources/nodegoat ../../sources/clean-baseline/express \
  -f json -o eslint_results.json
```

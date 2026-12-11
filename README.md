# CodeGuard

Ferramenta de apoio à revisão de código orientada à segurança. Recebe código
(colado, um arquivo, ou um pequeno projeto em `.zip`), aplica um conjunto de
regras simples e explicáveis de detecção de padrões inseguros, e apresenta os
achados com categoria de risco (OWASP Top 10), descrição do problema e
recomendação de correção.

Projeto Integrador — Desenvolvimento de Ferramentas de Segurança Aplicada
(trilha: ferramenta de apoio à revisão de código seguro).

## Problema que resolve

Nem toda equipe tem ferramentas maduras de análise estática ou um processo
consistente de revisão de código seguro. O CodeGuard funciona como uma
ferramenta leve de revisão inicial, útil para desenvolvedores, professores e
alunos, equipes AppSec pequenas e laboratórios acadêmicos.

## O que a ferramenta faz (e o que não faz)

Faz: lê código enviado por upload/colagem, aplica regras simples (regex e
pequenas heurísticas) para 11 padrões inseguros cobrindo múltiplas categorias
do OWASP Top 10, e exibe os achados com descrição e recomendação de correção.
Veja o catálogo completo em [`docs/rules.md`](docs/rules.md).

**Não** é um SAST completo, **não** faz parsing multi-linguagem via AST
robusta, e **não** se integra a pipelines DevSecOps — ver
[`docs/architecture.md`](docs/architecture.md) para a justificativa dessas
decisões de escopo.

## Como rodar

```bash
cd codeguard
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

flask --app app run
# abra http://127.0.0.1:5000
```

## Como rodar os testes

```bash
source .venv/bin/activate
python -m pytest -v
```

## Benchmark contra código real do GitHub

Além dos testes com fixtures próprios, o CodeGuard foi validado contra 55
arquivos reais de 4 projetos conhecidos do GitHub (Bandit, OWASP NodeGoat,
OWASP PyGoat e as bibliotecas `requests`/`express`), medindo recall, falso
positivo e falso negativo contra um gabarito manual. Esse processo encontrou
e corrigiu 4 gaps reais nas regras. Veja
[`benchmark/BENCHMARK.md`](benchmark/BENCHMARK.md) para a metodologia e os
resultados completos. Para reproduzir:

```bash
source .venv/bin/activate
python benchmark/run_benchmark.py
```

A suíte cobre: cada regra individualmente (achado esperado + checagem de falso
positivo), um scan de integração contra um mini projeto propositalmente
vulnerável (`tests/fixtures/vulnerable_app/`) e um equivalente seguro
(`tests/fixtures/safe_app/`), e as rotas Flask de ponta a ponta.

## Como adicionar uma nova regra

1. Escolha (ou crie) um módulo em `engine/rules/` para o tema da regra.
2. Adicione um `Rule(...)` com `id`, `title`, `category` (categoria OWASP),
   `severity`, `languages` (extensões de arquivo onde a regra se aplica),
   `pattern` (regex) ou `matcher` (função que recebe as linhas do arquivo e
   retorna os números de linha com achado), `description` e `recommendation`.
3. Inclua o módulo em `engine/rules/__init__.py` (se for um módulo novo).
4. Escreva um teste em `tests/test_rules_<tema>.py` com um exemplo que deve
   disparar o achado e um exemplo seguro equivalente que não deve.
5. Documente a regra em `docs/rules.md`.

## Estrutura do projeto

```
codeguard/
  app.py                 # aplicação Flask (upload + dashboard de resultados)
  engine/
    models.py            # Finding, Rule, Severity, ScanResult
    scanner.py           # aplica as regras sobre os arquivos
    extractors.py         # normaliza colagem/arquivo único/.zip em {caminho: conteúdo}
    rules/                # cada arquivo agrupa regras de um mesmo tema
  templates/, static/     # interface web (Jinja2 + CSS simples)
  tests/                  # testes unitários, de integração e end-to-end
  docs/                   # catálogo de regras, arquitetura e relação com as disciplinas
```

## Documentação

- [`docs/rules.md`](docs/rules.md) — catálogo de todas as regras, com exemplos
  vulnerável/corrigido e limitações conhecidas.
- [`docs/architecture.md`](docs/architecture.md) — fluxo de dados e
  justificativa das decisões de design.
- [`docs/relatorio_disciplinas.md`](docs/relatorio_disciplinas.md) — mapeamento
  explícito da ferramenta às disciplinas do módulo.

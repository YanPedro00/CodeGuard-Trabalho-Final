# Arquitetura

## Fluxo de dados

```
            ┌─────────────┐
 usuário →  │  Upload/UI  │  (colar código | arquivo único | .zip de projeto)
            └──────┬──────┘
                   │  POST /scan
                   ▼
          ┌──────────────────┐
          │  engine/extractors │  normaliza entrada em {caminho: conteúdo}
          └────────┬──────────┘
                   ▼
          ┌──────────────────┐
          │  engine/scanner   │  para cada arquivo, aplica as regras cujo
          │                   │  conjunto de linguagens contém a extensão
          └────────┬──────────┘
                   ▼
          ┌──────────────────┐
          │  engine/rules/*   │  cada Rule compara regex linha a linha
          │                   │  (ou roda um "matcher" com janela de linhas)
          └────────┬──────────┘
                   ▼
          ┌──────────────────┐
          │  Finding / ScanResult │  agrega achados por arquivo/severidade/categoria
          └────────┬──────────┘
                   ▼
          ┌──────────────────┐
          │  templates/results.html │  dashboard: resumo + achados expansíveis
          └──────────────────┘
```

## Por que esse desenho

- **Regras declarativas (`Rule`)**: cada regra é um dado (id, categoria, severidade,
  regex, descrição, recomendação), não uma lógica espalhada pelo código. Isso torna
  o motor fácil de explicar e de estender — adicionar uma regra nova é só adicionar
  uma entrada em `engine/rules/`.
- **Regex linha a linha em vez de AST completa**: o enunciado do projeto
  explicitamente não espera "um sistema robusto de parsing multi-linguagem". Regex
  sobre texto funciona igualmente bem em Python e JavaScript/TypeScript sem exigir
  um parser por linguagem, trocando precisão por simplicidade e transparência —
  trade-off aceitável para um protótipo de apoio à revisão, não um SAST de produção.
- **Duas regras usam `matcher` com janela de linhas** (`SEC-007`) em vez de regex
  pura, porque "a rota existe" e "a rota tem proteção" não cabem em uma única linha.
  Isso ainda não é uma análise de fluxo de dados real — é documentado como
  heurística em `docs/rules.md`.
- **Sem persistência (banco de dados) no MVP**: os requisitos mínimos pedem exibir
  achados, descrição e recomendação para um scan — não pedem histórico entre scans.
  O resultado é renderizado diretamente na resposta HTTP do `/scan`, evitando
  complexidade (schema, migrations) que não é necessária para o escopo da disciplina.
- **Flask + Jinja2 em vez de um frontend separado**: a equipe já trabalha em Python,
  e um backend que também renderiza o HTML evita duplicar lógica de exibição em um
  frontend JS separado, e elimina a necessidade de build tooling (bundlers, etc.)
  para um protótipo de demonstração.

## Limites explícitos de escopo

Conforme o enunciado da disciplina, o CodeGuard **não** tenta ser:
- um SAST completo (sem análise de fluxo de dados entre funções/arquivos);
- um parser multi-linguagem robusto (usa regex, não ASTs completas, exceto
  menção ao módulo `ast` nativo do Python como possível evolução futura);
- uma ferramenta integrada a pipelines DevSecOps (CI/CD);
- uma solução industrial de análise estática.

## Possíveis evoluções futuras

- Checagem mais profunda em Python usando o módulo `ast` nativo (ex: detectar
  concatenação de SQL de forma mais robusta, independente de formatação de código).
- Persistência de histórico de scans (SQLite) para comparar execuções ao longo do
  tempo.
- Suporte a supressão de achados via comentário (`# codeguard: ignore SEC-007`)
  para tratar falsos positivos documentados, como rotas de login legitimamente
  públicas.
- Mais linguagens-alvo (Java, PHP) reaproveitando a mesma estrutura de `Rule`.

# Ferramentas concorrentes usadas na comparação

- **Bandit 1.9.4** — https://github.com/PyCQA/bandit (Apache-2.0). Instalado
  via `pip install bandit` dentro do `.venv` do projeto. `bandit_results.json`
  é a saída bruta (`-f json`) rodando contra `benchmark/sources/bandit-examples`,
  `benchmark/sources/pygoat/labs` e `benchmark/sources/clean-baseline/requests`.
- **ESLint 8 + eslint-plugin-security 4** —
  https://eslint.org / https://github.com/eslint-community/eslint-plugin-security
  (MIT). Projeto isolado em `eslint-project/` (seu próprio `package.json`,
  instalado com `npm install --no-save`, nunca comitar `node_modules/`).
  `eslint-project/eslint_results.json` é a saída bruta (`-f json`) rodando
  contra `benchmark/sources/nodegoat` e `benchmark/sources/clean-baseline/express`.

Nenhuma dessas ferramentas foi usada para analisar nem alterar o código do
CodeGuard em si — apenas para escanear o mesmo corpus externo
(`benchmark/sources/`) e comparar os resultados, documentados em
`../BENCHMARK.md`.

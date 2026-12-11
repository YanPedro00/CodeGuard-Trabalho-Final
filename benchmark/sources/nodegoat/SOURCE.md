# Fonte: OWASP NodeGoat

- Repositório: https://github.com/OWASP/NodeGoat
- Diretórios: `app/routes/`, `app/data/`
- Licença: Apache-2.0
- Branch: `master`
- Baixado em: 2026-12-10

Aplicação Node.js/Express propositalmente vulnerável mantida pela OWASP para
ensinar o OWASP Top 10. Usada aqui como exemplo de código JavaScript
real (não um arquivo de teste isolado como os do Bandit) com vulnerabilidades
conhecidas e documentadas pelo próprio projeto (NoSQL Injection, controle de
acesso quebrado, segredos mal gerenciados, etc.), o que serve como um teste
mais realista do que os exemplos sintéticos.

Este código é usado aqui **apenas como entrada de teste estática** (nunca
executado) para medir a taxa de detecção do CodeGuard.

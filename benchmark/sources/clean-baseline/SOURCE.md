# Fonte: baseline de código limpo (requests, express)

- `requests/` — https://github.com/psf/requests (Apache-2.0, branch `main`)
- `express/` — https://github.com/expressjs/express (MIT, branch `master`)
- Baixado em: 2026-12-10

Bibliotecas de código aberto maduras, amplamente usadas em produção e
auditadas pela comunidade — não são ferramentas de segurança, mas são código
real, não trivial, sem vulnerabilidades conhecidas dos tipos que o CodeGuard
procura. Servem para medir a **taxa de falso positivo** do CodeGuard em
código real (em vez de medir apenas contra os fixtures sintéticos
`safe_app` do próprio projeto).

Este código é usado aqui **apenas como entrada de teste estática** (nunca
executado) para medir a taxa de falso positivo do CodeGuard.

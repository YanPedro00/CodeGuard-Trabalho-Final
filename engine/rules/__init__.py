"""Registro central de todas as regras do CodeGuard.

Para adicionar uma nova regra: crie um `Rule` em um módulo deste pacote
(ou em um módulo existente do mesmo tema) e inclua-o na lista `RULES`
abaixo.
"""
from . import auth, crypto_config, injection, secrets, xss

RULES = [
    *secrets.RULES,
    *injection.RULES,
    *xss.RULES,
    *auth.RULES,
    *crypto_config.RULES,
]

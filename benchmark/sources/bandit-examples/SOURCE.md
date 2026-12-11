# Fonte: Bandit (PyCQA)

- Repositório: https://github.com/PyCQA/bandit
- Diretório: `examples/`
- Licença: Apache-2.0
- Branch: `main`
- Baixado em: 2026-12-10

Arquivos de exemplo mantidos pelo próprio projeto Bandit (o linter de
segurança oficial para Python, referência da indústria) para testar suas
próprias regras. Cada arquivo isola um padrão específico (vulnerável ou, no
caso de `okay.py`, seguro), o que os torna uma boa fonte de "ground truth"
independente para avaliar o CodeGuard.

Este código é usado aqui **apenas como entrada de teste estática** (nunca
executado) para medir a taxa de detecção do CodeGuard.

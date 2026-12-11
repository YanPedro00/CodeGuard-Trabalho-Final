# Relação com as disciplinas do módulo

## Projeto e Desenvolvimento de Código Seguro

Esta é a disciplina mais fortemente mobilizada pelo CodeGuard:

- **Revisão de código segura**: é literalmente a função da ferramenta — automatizar
  uma primeira passada de revisão, sinalizando trechos que merecem atenção humana.
- **OWASP Top 10**: cada regra (`engine/rules/`) é explicitamente mapeada a uma
  categoria do OWASP Top 10 2021 (ver `docs/rules.md`), conectando um padrão de
  código concreto a uma categoria de risco reconhecida pela indústria.
- **Autenticação e autorização**: a regra SEC-007 detecta rotas sem indícios de
  controle de acesso; SEC-008 cobre hashing inadequado de senhas (base da
  autenticação).
- **Validação de entrada**: as regras de injeção (SEC-003 SQL Injection, SEC-004
  Command Injection, SEC-005 eval/exec) tratam, no fundo, da ausência de validação
  e sanitização de entrada antes de um "sink" perigoso (query, shell, interpretador).
- **Secure SDLC**: o CodeGuard se encaixa na fase de *implementação/revisão* do
  ciclo de desenvolvimento seguro, funcionando como um "portão" leve antes do
  merge/deploy de código.
- **Boas práticas de implementação**: cada achado vem com uma recomendação de
  correção concreta (ex: trocar `eval` por `json.loads`, trocar MD5 por bcrypt),
  reforçando o padrão correto, não só apontando o erro.

## Segurança de Aplicações Web e Móveis

- **XSS** (SEC-006): detecta `innerHTML`, `dangerouslySetInnerHTML` e uso do
  filtro `|safe` do Jinja2 sem escaping — vulnerabilidades clássicas de
  renderização insegura em aplicações web.
- **Falhas de validação / controle de acesso**: as regras de injeção e a regra de
  rota sem proteção (SEC-007) refletem diretamente padrões inseguros comuns em
  aplicações web (e, por extensão, em APIs consumidas por aplicações móveis).
- **Padrões inseguros em geral**: o conjunto de regras foi desenhado para
  reconhecer os mesmos antipadrões citados no enunciado da disciplina (segredos
  hardcoded, senha em texto puro, rota sem proteção, renderização vulnerável a
  XSS, autenticação/autorização mal implementada).

## Segurança de Redes

A relação aqui é mais complementar, como o próprio enunciado da trilha antecipa:

- **Observação de padrões relacionados à exposição da aplicação**: a regra SEC-010
  (CORS liberado para `*`) e SEC-011 (debug mode habilitado) tratam de
  configurações que ampliam a superfície de ataque de um serviço exposto em rede —
  CORS mal configurado pode permitir que origens não confiáveis interajam com a
  API, e debug mode pode expor informações sensíveis a quem acessa o serviço.
- **Consciência de superfície de ataque no código**: ao identificar rotas
  (endpoints) sem proteção (SEC-007), o CodeGuard ajuda a mapear, a partir do
  próprio código-fonte, quais pontos de entrada da aplicação estão potencialmente
  expostos sem controle de acesso — um primeiro passo de reconhecimento de
  superfície de ataque feito "de dentro para fora", complementando o
  reconhecimento "de fora para dentro" típico de Segurança de Redes.

## Síntese

O CodeGuard foi desenhado para que cada regra do motor seja rastreável a um
conteúdo específico do módulo: a tabela de regras em `docs/rules.md` é, na
prática, uma ponte explícita entre o conteúdo teórico das três disciplinas e um
artefato de software funcional e demonstrável.

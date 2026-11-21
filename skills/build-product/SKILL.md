---
name: build-product
description: Modo Build (stub da Fase 1) - transforma um PRD aprovado em plano de implementação. Só roda com research/<slug>/state.json em prd_approved true; invocação apenas explícita pelo usuário.
argument-hint: "[slug]"
disable-model-invocation: true
---

# Objetivo

Ponte entre o discovery aprovado e a implementação. **Fase 1: stub.** A implementação completa está na Fase 3 do roadmap.

Argumentos: $ARGUMENTS

# Entradas

- `research/<slug>/state.json` com `prd_approved: true`, `13-prd.md`, `14-backlog.md`, `15-architecture.md`.

# Passos

1. Confirme o portão (o hook `validate-before-build` já bloqueia antes, mas cheque de novo):
   `python3 "${CLAUDE_PLUGIN_ROOT}/hooks/scripts/research_validator.py" gate build research/<slug>/state.json`.
   Se falhar, mostre o motivo e pare.
2. Resuma em até 15 linhas: escopo do MVP, as 5 primeiras stories do backlog, decisões de arquitetura, premissas ainda abertas.
3. Recomende o fluxo de implementação disponível no ambiente, nesta ordem de preferência: o fluxo do próprio projeto (CLAUDE.md), `/opsx:propose` se houver `openspec/`, `superpowers:writing-plans`. Entregue os caminhos de PRD, backlog e arquitetura como entrada.

# Saída

Resumo no chat. Nenhum arquivo de código.

# Critérios de qualidade

- [ ] Portão checado.
- [ ] Premissas abertas listadas como risco.

# Proibições

- Rodar sem PRD aprovado.
- Gerar código, instalar dependências ou criar issues nesta fase.

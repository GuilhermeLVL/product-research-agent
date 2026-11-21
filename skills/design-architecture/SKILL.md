---
name: design-architecture
description: Propõe a arquitetura inicial a partir do PRD e do mapa de reaproveitamento - stack, componentes, modelo de dados, integrações, segurança, custos - com decisões registradas como ADRs (duas opções, trade-offs, escolha). Use quando o escopo está aprovado e é preciso decidir como construir.
---

# Objetivo

Decisões técnicas explícitas e reversíveis quando possível, prontas para o modo Build.

# Entradas

- `13-prd.md`, `12-requirements.md`, `11-reuse-map.md`, `state.json`.
- Se for evoluir um sistema existente: o CLAUDE.md e a estrutura do projeto (respeite a stack atual).

# Passos

1. Extraia os direcionadores: não funcionais, restrições (LGPD, menores, offline, orçamento), escala esperada, competências do time.
2. Delegue ao subagente `architect` a proposta, com 2 opções reais nas decisões grandes.
3. Dúvidas de API, biblioteca ou preço: documentação atual (Context7, se instalado, ou docs oficiais), com fonte e data.
4. Cada decisão grande vira um ADR: contexto, opções, escolha, consequências, como reverter.
5. Plano de testes por camada, ligado aos critérios de aceite.
6. Atualize `state.json`: `decisions` (ADRs); `stage: "done"`; `stages_done`.

# Saída

`15-architecture.md`, a partir de `${CLAUDE_PLUGIN_ROOT}/templates/architecture.md`.

# Critérios de qualidade

- [ ] Toda dependência proposta tem licença compatível (de `11-reuse-map.md`).
- [ ] Custos com fonte e data.
- [ ] ADR com duas opções reais nas decisões grandes.

# Proibições

- Escrever código do produto (isso é modo Build).
- Inventar limites ou preços de APIs.

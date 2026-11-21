---
name: map-assumptions
description: Extrai as premissas das 3 soluções finalistas (valor, usabilidade, viabilidade técnica, negócio/go-to-market, legal/ética), dá nota de importância e evidência, define condição de descarte e ranqueia por risco (assumption mapping). Etapa 6 do discovery. Use quando já houver 3 soluções finalistas e antes de pesquisar referências ou escrever PRD.
---

# Objetivo

Saber o que precisa ser verdade para cada solução funcionar e qual premissa testar primeiro.

# Entradas

- `05-solutions.md`, `04-target-opportunity.md`, `state.json`.

# Passos

0. **Método externo (obrigatório se instalado):** se `pm-product-discovery:identify-assumptions-new` ou `pm-product-discovery:identify-assumptions-existing`, e `pm-product-discovery:prioritize-assumptions` estiver na lista de skills disponíveis, invoque-a agora pela Skill tool, passando o contexto completo (outcome, oportunidade-alvo, dores, finalistas, caminhos em `research/<slug>/`; em modo não supervisionado, peça que não faça perguntas). Use a saída como rascunho dos passos abaixo, aplicando marcadores, fontes, template e `state.json` deste plugin, e registre em `decisions` qual método externo usou. Se não estiver instalada, pule este passo. Regras: `${CLAUDE_PLUGIN_ROOT}/docs/INTEGRATIONS.md`.
1. Para cada finalista, faça um story map curto (passos do usuário) e pergunte em cada passo: "o que precisa ser verdade aqui?" — para quem usa, quem paga, quem constrói e parceiros.
2. Classifique: `value` (querem? resolve a dor?), `usability` (conseguem usar?), `feasibility` (conseguimos construir: APIs, dados, desempenho, custo de IA?), `business` (paga a conta? canal de aquisição?), `legal` (privacidade, menores, LGPD, termos de terceiros, ética).
3. Notas 1–5 de **importância** (se falsa, a solução morre?) e de **evidência** (quanto já sabemos). Risco `high` = importância ≥4 e evidência ≤2.
4. Escreva a **condição de descarte** de cada premissa.
5. Premissas compartilhadas pelas 3 finalistas sobem na prioridade.
6. Atualize `state.json`: `assumptions` (id `A-###`, statement, type, risk, test = "" até a próxima etapa, status "open"); `stage: "design-experiments"`; `stages_done`.

# Saída

`06-assumptions.md`, a partir de `${CLAUDE_PLUGIN_ROOT}/templates/assumptions.md`.

# Critérios de qualidade

- [ ] Os 5 tipos considerados para cada finalista.
- [ ] Toda premissa com condição de descarte.
- [ ] Lista "testar primeiro" com 3–5 itens.

# Proibições

- Premissa marcada como `[fato]` sem fonte.
- Ignorar premissas legais quando há dados pessoais ou menores.

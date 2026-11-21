---
name: capture-requirements
description: Converte a solução escolhida e as evidências em requisitos funcionais e não funcionais, user stories e critérios de aceite em Gherkin, cada um com origem rastreável, e define o escopo do MVP com o usuário. Use quando já há solução escolhida, ou para transformar um pedido vago em requisitos testáveis.
---

# Objetivo

Requisitos testáveis e rastreáveis, e um escopo de MVP aprovado.

# Entradas

- `05-solutions.md`, `06-assumptions.md`, `07-experiments.md`, `11-reuse-map.md`, `state.json`.

# Passos

0. **Método externo (obrigatório se instalado):** se `pm-execution:job-stories`, `pm-execution:user-stories`, `pm-execution:test-scenarios` estiver na lista de skills disponíveis, invoque-a agora pela Skill tool, passando o contexto completo (outcome, oportunidade-alvo, dores, finalistas, caminhos em `research/<slug>/`; em modo não supervisionado, peça que não faça perguntas). Use a saída como rascunho dos passos abaixo, aplicando marcadores, fontes, template e `state.json` deste plugin, e registre em `decisions` qual método externo usou. Se não estiver instalada, pule este passo. Regras: `${CLAUDE_PLUGIN_ROOT}/docs/INTEGRATIONS.md`.
1. Confirme com o usuário qual finalista seguir (com base em premissas, experimentos e reaproveitamento). Se escolheu sem experimento, registre o risco em `decisions`. Marque `solutions[].chosen`.
2. Liste o que a solução precisa fazer a partir da oportunidade-alvo e do story map.
3. Cada requisito: ID `REQ-###`, tipo (functional/nonfunctional), declaração única e testável, prioridade MoSCoW, **origem** (D#, OPP-#, A-#, referência ou `[opinião do usuário]`) e critérios de aceite (Gherkin para comportamento).
4. Requisito sem origem: pergunte ou registre em `open_questions` — não invente.
5. Não funcionais com números: desempenho, privacidade (LGPD, menores), acessibilidade, custo por usuário, offline.
6. Proponha o **escopo do MVP** (must) e o fora de escopo; peça aprovação e marque `scope_approved: true` quando o usuário aprovar. Em modo não supervisionado, assuma o escopo proposto, marque `scope_approved: true` e registre em `decisions` com `"by": "assumed"`.
7. Atualize `state.json`: `requirements`, `scope_approved`, `decisions`, `open_questions`; `stage: "write-prd"`; `stages_done`.

# Saída

`12-requirements.md`: tabela de requisitos; critérios Gherkin por requisito; escopo do MVP; fora de escopo; perguntas abertas.

# Critérios de qualidade

- [ ] Todo requisito tem origem e critério de aceite verificável por terceiros.
- [ ] Nada de "rápido", "fácil", "intuitivo" sem número.
- [ ] Escopo do MVP aprovado (ou pendente, explícito).

# Proibições

- Inventar requisito para preencher lacuna.
- Marcar `scope_approved` sem aprovação do usuário em modo supervisionado.

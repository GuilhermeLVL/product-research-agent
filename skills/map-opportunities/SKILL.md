---
name: map-opportunities
description: Constrói a Opportunity Solution Tree (Teresa Torres) - outcome no topo, oportunidades (necessidades, dores, desejos na voz do cliente) em pai/filho, sem soluções. Etapa 3 do discovery. Use depois de definir outcome e levantar dores.
---

# Objetivo

Estruturar o espaço do problema para escolher onde atuar.

# Entradas

- `01-outcome.md`, `02-users.md`, `state.json`.

# Passos

0. **Método externo (obrigatório se instalado):** se `pm-product-discovery:opportunity-solution-tree` estiver na lista de skills disponíveis, invoque-a agora pela Skill tool, passando o contexto completo (outcome, oportunidade-alvo, dores, finalistas, caminhos em `research/<slug>/`; em modo não supervisionado, peça que não faça perguntas). Use a saída como rascunho dos passos abaixo, aplicando marcadores, fontes, template e `state.json` deste plugin, e registre em `decisions` qual método externo usou. Se não estiver instalada, pule este passo. Regras: `${CLAUDE_PLUGIN_ROOT}/docs/INTEGRATIONS.md`.
1. Converta as dores `D#` em oportunidades na voz do cliente. Oportunidade nunca é solução disfarçada ("falta botão de exportar" é solução; "não consigo levar meus dados ao contador" é oportunidade).
2. Agrupe por momento da jornada ou por job: 3–7 oportunidades de topo.
3. Quebre cada topo em filhas até um nível que um time resolveria num ciclo. Uma filha precisa ser um jeito de atacar a mãe.
4. Elimine duplicatas e soluções disfarçadas. Cada oportunidade aponta as dores que a sustentam.
5. Desenhe a árvore em Mermaid e em tabela.
6. Atualize `state.json`: `stage: "select-opportunity"`, `stages_done`.

# Saída

`03-ost.md`, a partir de `${CLAUDE_PLUGIN_ROOT}/templates/opportunity-solution-tree.md` (IDs `OPP-###`). A seção de soluções e testes fica vazia até as etapas 5–7.

# Critérios de qualidade

- [ ] Pelo menos 3 oportunidades de topo, cada uma ligada a dores com evidência.
- [ ] Nenhuma solução disfarçada de oportunidade.
- [ ] Hierarquia coerente (filha ataca a mãe).

# Proibições

- Gerar soluções nesta etapa.
- Oportunidade sem nenhuma dor de origem.

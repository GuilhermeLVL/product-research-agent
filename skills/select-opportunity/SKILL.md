---
name: select-opportunity
description: Escolhe UMA oportunidade-alvo da Opportunity Solution Tree comparando tamanho, impacto no outcome, mercado, encaixe estratégico e evidência, com justificativa e alternativas descartadas. Etapa 4 do discovery. Use quando houver várias oportunidades e for preciso focar.
---

# Objetivo

Focar o ciclo em uma oportunidade — é ela que orienta soluções e a busca de referências.

# Entradas

- `03-ost.md`, `02-users.md`, `01-outcome.md`, `state.json`.
- Método externo opcional: `pm-product-discovery:opportunity-solution-tree` (Opportunity Score como sinal extra). Se aparecer na lista de skills, invoque para obter o método e trate a saída como rascunho (regras em `${CLAUDE_PLUGIN_ROOT}/docs/INTEGRATIONS.md`); senão, siga os passos abaixo.

# Passos

1. Desça galho por galho: escolha entre as de topo, depois entre as filhas da escolhida, até uma oportunidade folha.
2. Pontue as candidatas de 1 a 5: **tamanho** (quantos e com que frequência), **impacto no outcome**, **mercado** (concorrentes resolvem mal? marque `[hipótese]` se ainda não pesquisou), **encaixe** (restrições e estratégia), **evidência** (quanto está documentado).
3. **Esforço não entra aqui** — ele pesa na escolha da solução.
4. Apresente a tabela, recomende uma (justificativa em 3 linhas) e mostre a segunda opção. O **usuário decide** (ou registre a suposição em modo não supervisionado).
5. Atualize `state.json`: `target_opportunity` {id, statement, evidence (lista de `[S#]`/URLs), approved}; `decisions`; `stage: "generate-solutions"`; `stages_done`.

# Saída

`04-target-opportunity.md`: tabela de pontuação, oportunidade escolhida, por quê, descartadas (com motivo), quem decidiu e quando.

# Critérios de qualidade

- [ ] Uma única oportunidade-alvo, folha da árvore.
- [ ] Justificativa ligada ao outcome e a evidências.
- [ ] Alternativas descartadas registradas.

# Proibições

- Escolher mais de uma oportunidade por ciclo.
- Escolher pelo critério de esforço.

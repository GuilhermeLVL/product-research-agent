---
name: design-experiments
description: Desenha o teste mais barato e rápido para cada premissa de maior risco - hipótese falsificável, método, métrica, critério de decisão definido antes, custo e quem executa. Etapa 7 do discovery. Use antes de qualquer construção cara.
---

# Objetivo

Reduzir risco com o menor custo possível antes de investir em construção.

# Entradas

- `06-assumptions.md` (lista "testar primeiro"), `state.json`.

# Passos

0. **Método externo (obrigatório se instalado):** se `pm-product-discovery:brainstorm-experiments-new` ou `pm-product-discovery:brainstorm-experiments-existing` estiver na lista de skills disponíveis, invoque-a agora pela Skill tool, passando o contexto completo (outcome, oportunidade-alvo, dores, finalistas, caminhos em `research/<slug>/`; em modo não supervisionado, peça que não faça perguntas). Use a saída como rascunho dos passos abaixo, aplicando marcadores, fontes, template e `state.json` deste plugin, e registre em `decisions` qual método externo usou. Se não estiver instalada, pule este passo. Regras: `${CLAUDE_PLUGIN_ROOT}/docs/INTEGRATIONS.md`.
1. Para cada premissa `high`: "Acreditamos que <premissa>. Saberemos que é verdade se <métrica> atingir <limiar> em <amostra/prazo>."
2. Escolha o método mais barato que gera evidência suficiente, nesta ordem: pesquisa de mesa → entrevistas de comportamento passado (5–8) → protótipo (clicável, mágico de Oz) → fake door / landing → concierge → spike técnico com tempo limitado.
3. Defina **antes** o critério de decisão (seguir / pivotar / voltar à OST).
4. Indique quem executa: o plugin (pesquisa de mesa nas etapas 8–10, spike de leitura de docs) ou o usuário (entrevistas, landing).
5. Testes com menores de idade, dados pessoais ou dinheiro: sinalize os cuidados legais.
6. Atualize `state.json`: `assumptions[].test` com o ID do experimento; `stage: "discover-references"`; `stages_done`.

# Saída

`07-experiments.md`, a partir de `${CLAUDE_PLUGIN_ROOT}/templates/experiment-plan.md`.

# Critérios de qualidade

- [ ] Toda premissa `high` tem experimento.
- [ ] Critério de decisão escrito antes do teste.
- [ ] Custo e responsável definidos.

# Proibições

- Propor construir o produto como "experimento" quando um teste mais barato responde.
- Pergunta hipotética ("você usaria?") como método de validação.

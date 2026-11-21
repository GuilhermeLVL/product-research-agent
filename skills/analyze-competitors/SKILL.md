---
name: analyze-competitors
description: Analisa produtos comerciais e apps concorrentes (landing, pricing, features, reviews de lojas, changelog, posicionamento) e gera matriz competitiva com lacunas e posicionamento possível. Use para entender como o mercado já resolve a oportunidade-alvo.
argument-hint: "[concorrentes específicos, opcional]"
---

# Objetivo

Saber como o mercado resolve a oportunidade-alvo, o que frustra os usuários e onde há espaço para diferenciação.

# Entradas

- Itens comerciais da shortlist em `08-references-longlist.md` e/ou nomes em $ARGUMENTS (máx. 5–7: diretos primeiro, depois indiretos e "não consumo").
- `02-users.md` (dores), `04-target-opportunity.md`.
- Método externo opcional: `pm-market-research:competitor-analysis`. Se aparecer na lista de skills, invoque para obter o método e trate a saída como rascunho (regras em `${CLAUDE_PLUGIN_ROOT}/docs/INTEGRATIONS.md`); senão, siga os passos abaixo.

# Passos

1. Delegue ao `market-researcher` (um por concorrente, em paralelo, se ≥3): proposta de valor literal, features **relevantes para a oportunidade-alvo**, preço e plano grátis com data, 3 elogios e 3 reclamações recorrentes (citação + link), última atualização.
2. Monte a matriz (✅ tem · ⚠️ parcial · ❌ não tem · ? não verificado).
3. Cruze reclamações com as dores de `02-users.md` para achar lacunas.
4. Escreva o posicionamento possível em uma frase.
5. Registre fontes em `sources.md`. Atualize `state.json`: ajuste `references` (score, risks) dos concorrentes; `stage: "analyze-open-source"`; `stages_done`.

# Saída

`09-competitors.md`, a partir de `${CLAUDE_PLUGIN_ROOT}/templates/competitor-matrix.md`.

# Critérios de qualidade

- [ ] Preços e números com fonte e data.
- [ ] Reclamações são citações literais com link.
- [ ] Lacunas ligadas a dores documentadas.

# Proibições

- Célula sem fonte apresentada como fato (use "?").
- Usar só fontes do próprio fornecedor para avaliar qualidade.

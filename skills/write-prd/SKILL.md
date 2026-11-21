---
name: write-prd
description: Consolida o discovery em um PRD enxuto - problema, usuários, objetivos e métricas, proposta de valor (JTBD), solução escolhida e alternativas, escopo, requisitos, reaproveitamento, riscos e perguntas abertas - rastreável às evidências. Use depois de capturar requisitos.
---

# Objetivo

Um documento de decisão que outra pessoa entende e aprova sem ler toda a pesquisa.

# Entradas

- Todos os artefatos 01–12, `state.json`.
- **Portão:** rode `python3 "${CLAUDE_PLUGIN_ROOT}/hooks/scripts/research_validator.py" gate prd research/<slug>/state.json`. Se falhar (sem oportunidade-alvo ou sem premissas), diga o que falta e ofereça rodar a etapa — não invente para preencher.

# Passos

0. **Método externo (obrigatório se instalado):** se `pm-execution:create-prd`, `pm-execution:pre-mortem` estiver na lista de skills disponíveis, invoque-a agora pela Skill tool, passando o contexto completo (outcome, oportunidade-alvo, dores, finalistas, caminhos em `research/<slug>/`; em modo não supervisionado, peça que não faça perguntas). Use a saída como rascunho dos passos abaixo, aplicando marcadores, fontes, template e `state.json` deste plugin, e registre em `decisions` qual método externo usou. Se não estiver instalada, pule este passo. Regras: `${CLAUDE_PLUGIN_ROOT}/docs/INTEGRATIONS.md`.
1. Preencha o template citando IDs (OPP-#, SOL-#, A-#, REQ-#, `[S#]`) em vez de repetir conteúdo.
2. Premissas não testadas aparecem em "Riscos e premissas abertas", nunca como fato.
3. Peça ao subagente `qa-analyst` a revisão do PRD e dos arquivos citados; corrija o que ele apontar.
4. Mostre ao usuário e peça aprovação. **Só com aprovação explícita** marque `prd_approved: true` (exige `scope_approved: true`).
5. Atualize `state.json`: `prd_approved`, `decisions`; `stage: "create-backlog"`; `stages_done`.
6. Exportar para Notion/Linear/Docs: só se o usuário pedir e confirmar (Fase 2).

# Saída

`13-prd.md`, a partir de `${CLAUDE_PLUGIN_ROOT}/templates/prd.md`.

# Critérios de qualidade

- [ ] Todas as seções preenchidas ou marcadas "não se aplica" com motivo.
- [ ] Alternativas descartadas com motivo.
- [ ] Revisado pelo `qa-analyst`, sem problema grave aberto.

# Proibições

- Gerar PRD sem oportunidade-alvo e premissas mapeadas.
- Marcar `prd_approved: true` por suposição ou em modo não supervisionado.

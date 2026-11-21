---
name: create-backlog
description: Transforma o escopo aprovado em backlog executável - épicos, user stories em fatias verticais com critérios Gherkin, tarefas, dependências e prioridade MoSCoW, começando pelo que valida as premissas mais arriscadas. Use quando o escopo do MVP já foi aprovado.
---

# Objetivo

Trabalho executável, pequeno e ordenado por valor e risco.

# Entradas

- `13-prd.md`, `12-requirements.md`, `11-reuse-map.md`, `state.json`.
- **Portão:** `python3 "${CLAUDE_PLUGIN_ROOT}/hooks/scripts/research_validator.py" gate backlog research/<slug>/state.json`. Sem `scope_approved: true`, volte a `capture-requirements`.

# Passos

0. **Método externo (obrigatório se instalado):** se `pm-execution:user-stories`, `pm-execution:prioritization-frameworks` estiver na lista de skills disponíveis, invoque-a agora pela Skill tool, passando o contexto completo (outcome, oportunidade-alvo, dores, finalistas, caminhos em `research/<slug>/`; em modo não supervisionado, peça que não faça perguntas). Use a saída como rascunho dos passos abaixo, aplicando marcadores, fontes, template e `state.json` deste plugin, e registre em `decisions` qual método externo usou. Se não estiver instalada, pule este passo. Regras: `${CLAUDE_PLUGIN_ROOT}/docs/INTEGRATIONS.md`.
1. Quebre o escopo em épicos `EP-##` (por job ou etapa da jornada).
2. Stories `ST-##` em fatias **verticais** (UI → lógica → dados, entregam algo usável): "Como <persona>, quero <ação>, para <resultado>", critérios Gherkin (reuse os de `12-requirements.md`), REQ de origem, MoSCoW, tamanho P/M (quebre as G), dependências, tarefas.
3. Ordene: walking skeleton e o que testa premissas abertas primeiro; depois must; depois should. Marque o corte do MVP.
4. Inclua tarefas de reaproveitamento (integrar lib X, confirmar licença Y) vindas de `11-reuse-map.md`.
5. Atualize `state.json`: `stage: "design-architecture"`; `stages_done`.
6. Exportar para GitHub Issues/Linear/Jira: só com pedido e confirmação explícita, mostrando antes o que será criado (Fase 2).

# Saída

`14-backlog.md`, a partir de `${CLAUDE_PLUGIN_ROOT}/templates/backlog.md`.

# Critérios de qualidade

- [ ] Toda story ligada a um REQ e com critério Gherkin.
- [ ] Nenhuma story G.
- [ ] Corte do MVP explícito.

# Proibições

- Gerar backlog sem escopo aprovado.
- Criar issues/tarefas em sistemas externos sem confirmação.

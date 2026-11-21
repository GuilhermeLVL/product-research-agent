---
name: define-outcome
description: Define o outcome mensurável (resultado de negócio ou de usuário), métrica, critério de sucesso, público, restrições e não-objetivos antes de qualquer solução. Etapa 1 do discovery. Use quando a ideia ainda é vaga ou quando alguém pula direto para "o que construir".
argument-hint: "[ideia]"
---

# Objetivo

Trocar uma *saída* ("ter um app") por um *resultado* mensurável que orienta todas as decisões seguintes.

# Entradas

- `research/<slug>/state.json` (campo `idea`) ou $ARGUMENTS.
- Regras: `${CLAUDE_PLUGIN_ROOT}/docs/RESEARCH-RULES.md`.

# Passos

1. Reformule a ideia em uma frase e confirme com o usuário.
2. Pergunte (máx. 3–5 por rodada, com opções):
   - Para quem? (segmento concreto)
   - Que mudança de comportamento ou resultado indica sucesso? Como medir? Em quanto tempo?
   - Restrições: legais (LGPD, menores), técnicas, plataforma, orçamento, prazo.
   - O que **não** é objetivo deste ciclo?
3. Escreva o outcome no formato `verbo + métrica + público + prazo`. Converta features em resultados.
4. Peça aprovação explícita (ou registre a suposição em modo não supervisionado).
5. Atualize `state.json`: `outcome.statement`, `outcome.metric`, `outcome.constraints`, `outcome.approved`; `decisions`; `stage: "discover-users"`; acrescente `define-outcome` a `stages_done`.

# Saída

`01-outcome.md`, a partir de `${CLAUDE_PLUGIN_ROOT}/templates/outcome.md`.

# Critérios de qualidade

- [ ] Outcome é resultado, não feature.
- [ ] Métrica mensurável, com critério de sucesso e prazo.
- [ ] Ao menos uma métrica de guarda.
- [ ] Restrições e não-objetivos explícitos.

# Proibições

- Propor soluções ou pesquisar concorrentes nesta etapa.
- Métrica de vaidade (downloads, cadastros) sem ligação com valor entregue.

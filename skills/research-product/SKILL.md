---
name: research-product
description: Orquestra o modo Discovery completo para uma ideia de produto ou feature - outcome, usuários, oportunidades (OST), oportunidade-alvo, soluções, premissas, experimentos, referências (concorrentes, open source, reaproveitáveis), requisitos, PRD, backlog e arquitetura - pausando nos pontos de decisão. Use quando o usuário trouxer uma ideia ("quero criar um app de…", "pesquise o que já existe para…") ou retomar uma pesquisa em research/.
argument-hint: "<ideia> [--sem-perguntas]"
---

# Objetivo

Decidir **o que** construir, com evidência. Princípio: não buscar referências antes de definir outcome e oportunidade-alvo; referências servem a uma oportunidade escolhida, não a uma ideia vaga.

Ideia recebida: $ARGUMENTS

Antes de começar, leia `${CLAUDE_PLUGIN_ROOT}/docs/RESEARCH-RULES.md` (regras de pasta, estado, marcadores e interação).

# Entradas

- Ideia do usuário (acima) ou uma pesquisa existente em `research/<slug>/state.json`.
- Se existir, retome de `stage`; não refaça etapas de `stages_done` sem o usuário pedir.

# Passos

1. **Iniciar ou retomar.** **Antes de criar qualquer arquivo**, liste `research/` (Glob `research/*/state.json`). Se já existe uma pesquisa para esta ideia (mesmo slug ou mesma `idea`), **leia o `state.json` e continue de `stage`**: não recrie a pasta nem reescreva artefatos de `stages_done` (o hook `protect-research` nega). Se não existe pesquisa: crie `research/<slug>/`, `sources.md` vazio e `state.json` exatamente com este esqueleto (o hook rejeita campos faltando):

```json
{
  "project": "<slug>", "idea": "<ideia>", "created_at": "AAAA-MM-DD",
  "mode": "supervised", "stage": "define-outcome", "stages_done": [],
  "outcome": { "statement": "", "metric": "", "constraints": [] },
  "target_opportunity": { "id": "", "statement": "", "evidence": [] },
  "solutions": [], "assumptions": [], "references": [], "requirements": [],
  "decisions": [], "open_questions": [],
  "scope_approved": false, "prd_approved": false
}
```

   Use `"mode": "unsupervised"` se veio `--sem-perguntas`.
2. **Detectar métodos externos.** Veja na lista de skills disponíveis se há skills de `pm-product-discovery:`, `pm-market-research:` ou `pm-execution:` (marketplace phuryn/pm-skills). Registre em `decisions` quais plugins estão disponíveis; as skills de etapa então **devem** usá-los no passo 0. Sem eles, siga normalmente.
3. **Pedir orientação ao coach** a cada etapa: delegue ao subagente `discovery-coach` com o caminho da pesquisa; ele devolve a próxima etapa, o que falta e as perguntas a fazer. **Você** faz as perguntas ao usuário (subagentes não falam com ele).
4. **Executar a etapa** invocando a skill correspondente (`product-research-agent:<skill>`), na ordem:

| # | Skill | Saída | Pausa para aprovação? |
|---|---|---|---|
| 1 | define-outcome | 01-outcome.md | sim — outcome |
| 2 | discover-users | 02-users.md | |
| 3 | map-opportunities | 03-ost.md | |
| 4 | select-opportunity | 04-target-opportunity.md | sim — oportunidade-alvo |
| 5 | generate-solutions | 05-solutions.md | sim — 3 finalistas |
| 6 | map-assumptions | 06-assumptions.md | |
| 7 | design-experiments | 07-experiments.md | |
| 8 | discover-references | 08-references-longlist.md | |
| 9 | analyze-competitors | 09-competitors.md | |
| 10 | analyze-open-source | 10-open-source/<repo>.md | |
| 11 | reuse-resources | 11-reuse-map.md | |
| 12 | capture-requirements | 12-requirements.md | sim — escopo do MVP |
| 13 | write-prd | 13-prd.md | sim — PRD |
| 14 | create-backlog | 14-backlog.md | |
| 15 | design-architecture | 15-architecture.md | |

   Ao delegar a qualquer subagente, passe sempre o caminho `research/<slug>/` e peça que as notas brutas fiquem em `research/<slug>/notes/` (nunca em outra pasta).
5. **Paralelizar** o que é independente: depois da etapa 8, as etapas 9 e 10 podem rodar juntas (subagentes `market-researcher` e `technical-researcher` em uma única mensagem).
6. **Revisar** com `qa-analyst` ao fim das etapas 11 e 13 e corrigir o que ele apontar.
7. **Fechar** com o subagente `synthesizer`: ele gera `00-report.md` (resumo executivo com links) e confere citações. Mostre ao usuário um resumo de até 10 linhas e o caminho do relatório.

# Saída

`research/<slug>/` com `state.json`, `sources.md`, `00-report.md` e os artefatos 01–15.

# Critérios de qualidade

- [ ] Ordem respeitada; nenhuma pesquisa de referências antes de existir `target_opportunity`.
- [ ] Pausas de aprovação feitas (ou suposições registradas em modo não supervisionado).
- [ ] `state.json` válido e `stage` coerente com os arquivos existentes.
- [ ] Toda linha `[fato]` com fonte válida.

# Proibições

- Pular para soluções, referências ou PRD sem outcome e oportunidade-alvo.
- Marcar `prd_approved: true` sem aprovação explícita do usuário.
- Implementar código: com PRD aprovado, indique `/product-research-agent:build-product` (Fase 3) ou o fluxo de build do ambiente (ex.: `superpowers:writing-plans`, `/opsx:propose`).

---
name: generate-solutions
description: Gera 5–10 soluções diversas só para a oportunidade-alvo (produto, processo, conteúdo, integração, automação/IA, não construir) e seleciona 3 finalistas diferentes entre si para comparar. Etapa 5 do discovery. Use logo depois de escolher a oportunidade-alvo, antes de mapear premissas.
---

# Objetivo

Evitar apego à primeira ideia: divergir para a oportunidade escolhida e comparar três abordagens realmente diferentes.

# Entradas

- `04-target-opportunity.md`, `01-outcome.md` (restrições), `state.json`.

# Passos

0. **Método externo (obrigatório se instalado):** se `pm-product-discovery:brainstorm-ideas-new` (produto novo) ou `pm-product-discovery:brainstorm-ideas-existing` (produto existente) estiver na lista de skills disponíveis, invoque-a agora pela Skill tool, passando o contexto completo (outcome, oportunidade-alvo, dores, finalistas, caminhos em `research/<slug>/`; em modo não supervisionado, peça que não faça perguntas). Use a saída como rascunho dos passos abaixo, aplicando marcadores, fontes, template e `state.json` deste plugin, e registre em `decisions` qual método externo usou. Se não estiver instalada, pule este passo. Regras: `${CLAUDE_PLUGIN_ROOT}/docs/INTEGRATIONS.md`.
1. Delegue ao subagente `solution-designer` a geração divergente: 5–10 ideias **só para a oportunidade-alvo**, de tipos variados (produto/feature, processo/serviço, conteúdo/educação, integração com algo existente, automação/IA, "não construir" — parceria ou ferramenta pronta).
2. Para cada ideia: 1 frase, como resolve, esforço P/M/G, o que precisa ser verdade.
3. Elimine as que violam restrições do outcome (diga qual).
4. Proponha 3 finalistas diferentes entre si; inclua "reaproveitar/integrar algo pronto" quando plausível. Peça confirmação ao usuário.
5. Atualize `state.json`: `solutions` (id `SOL-###`, statement, finalist, chosen=false); `decisions`; `stage: "map-assumptions"`; `stages_done`. Acrescente as finalistas na seção de soluções de `03-ost.md`.

# Saída

`05-solutions.md`: tabela de divergência (ideia, tipo, como resolve, esforço, precisa ser verdade), 3 finalistas com motivo, descartadas.

# Critérios de qualidade

- [ ] Todas as ideias atacam a oportunidade-alvo.
- [ ] Pelo menos 4 tipos de solução diferentes.
- [ ] Finalistas não são variações da mesma ideia.

# Proibições

- Escolher a solução final aqui — isso vem depois de testar premissas.
- Pesquisar referências antes desta etapa terminar.

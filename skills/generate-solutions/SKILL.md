---
name: generate-solutions
description: Gera 5–10 soluções diversas só para a oportunidade-alvo (produto, processo, conteúdo, integração, automação/IA, não construir) e seleciona 3 finalistas diferentes entre si para comparar. Etapa 5 do discovery. Use logo depois de escolher a oportunidade-alvo, antes de mapear premissas.
---

# Objetivo

Evitar apego à primeira ideia: divergir para a oportunidade escolhida e comparar três abordagens realmente diferentes.

# Entradas

- `04-target-opportunity.md`, `01-outcome.md` (restrições), `state.json`.
- Método externo opcional: `pm-product-discovery:brainstorm-ideas-new` (produto novo) ou `pm-product-discovery:brainstorm-ideas-existing` (produto existente). Se aparecer na lista de skills, invoque para obter o método e trate a saída como rascunho (regras em `${CLAUDE_PLUGIN_ROOT}/docs/INTEGRATIONS.md`); senão, siga os passos abaixo.

# Passos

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

---
name: discover-users
description: Mapeia personas, contextos, jobs-to-be-done, dores e workarounds com evidência externa (reviews de App Store/Google Play, Reddit, fóruns, HN, issues públicas) e entrevistas fornecidas pelo usuário. Etapa 2 do discovery. Use para entender quem sofre o problema antes de mapear oportunidades.
---

# Objetivo

Descobrir dores reais e frequentes, com citações e fontes — não opiniões sobre o futuro.

# Entradas

- `01-outcome.md`, `state.json`. Se o outcome não existe, rode `define-outcome` antes.
- Notas de entrevista que o usuário trouxer.

# Passos

0. **Método externo (obrigatório se instalado):** se `pm-product-discovery:interview-script`, `pm-product-discovery:summarize-interview`, `pm-market-research:user-personas`, `pm-market-research:sentiment-analysis` estiver na lista de skills disponíveis, invoque-a agora pela Skill tool, passando o contexto completo (outcome, oportunidade-alvo, dores, finalistas, caminhos em `research/<slug>/`; em modo não supervisionado, peça que não faça perguntas). Use a saída como rascunho dos passos abaixo, aplicando marcadores, fontes, template e `state.json` deste plugin, e registre em `decisions` qual método externo usou. Se não estiver instalada, pule este passo. Regras: `${CLAUDE_PLUGIN_ROOT}/docs/INTEGRATIONS.md`.
1. Liste 2–4 segmentos candidatos a partir do outcome.
2. Delegue ao subagente `user-researcher` (um por segmento, em paralelo, numa única mensagem) a coleta de evidência pública: reviews de 1–3 estrelas, threads, perguntas recorrentes, issues. Peça citações literais curtas com URL e data.
3. Registre cada fonte em `sources.md`.
4. Agrupe as dores por **job** (o que a pessoa tenta realizar). Para cada dor: frequência (nº de fontes independentes), intensidade (frustração, gasto, abandono, workaround) e quem sofre.
5. Proponha um roteiro de entrevista (princípios de *The Mom Test*): "conte a última vez que…", dores e workarounds, o que já gastou ou tentou. Nunca "você usaria/pagaria?".
6. Se houver notas de entrevista, sintetize-as (fonte = `[S#]` tipo entrevista) e recomende revisar a OST a cada 3–4 entrevistas.
7. Atualize `state.json`: `stage: "map-opportunities"`, `stages_done`, lacunas em `open_questions`.

# Saída

`02-users.md` com: segmentos (contexto, job, evidência); tabela de dores `D#` (citação, job, frequência, intensidade, fontes); workarounds; lacunas `[hipótese]`; roteiro de entrevista.

# Critérios de qualidade

- [ ] Cada dor tem ao menos uma fonte externa ou entrevista.
- [ ] Citações literais, não paráfrases.
- [ ] Dores agrupadas por job, não por feature.

# Proibições

- Dor sem fonte marcada como `[fato]`.
- Tratar `[opinião do usuário]` como evidência de mercado.

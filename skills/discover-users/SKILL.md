---
name: discover-users
description: Mapeia personas, contextos, jobs-to-be-done, dores e workarounds com evidência externa (reviews de App Store/Google Play, Reddit, fóruns, HN, issues públicas) e entrevistas fornecidas pelo usuário. Etapa 2 do discovery. Use para entender quem sofre o problema antes de mapear oportunidades.
---

# Objetivo

Descobrir dores reais e frequentes, com citações e fontes — não opiniões sobre o futuro.

# Entradas

- `01-outcome.md`, `state.json`. Se o outcome não existe, rode `define-outcome` antes.
- Notas de entrevista que o usuário trouxer.
- Método externo opcional: `pm-product-discovery:interview-script`, `pm-product-discovery:summarize-interview`, `pm-market-research:user-personas`, `pm-market-research:sentiment-analysis`. Se aparecer na lista de skills, invoque para obter o método e trate a saída como rascunho (regras em `${CLAUDE_PLUGIN_ROOT}/docs/INTEGRATIONS.md`); senão, siga os passos abaixo.

# Passos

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

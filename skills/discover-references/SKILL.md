---
name: discover-references
description: Busca multi-fonte orientada pela oportunidade-alvo e pelas soluções finalistas - produtos comerciais, SaaS, apps (App Store/Google Play), repositórios open source, bibliotecas, APIs, MCP servers, templates, conteúdo - e monta longlist (10–20) com score multi-critério e shortlist (3–5). Use para descobrir "o que já existe e funciona".
argument-hint: "[foco opcional, ex.: 'só open source']"
---

# Objetivo

Encontrar o que já resolve (parte de) a oportunidade-alvo, para reaproveitar, integrar ou aprender — não uma lista de links.

# Entradas

- `04-target-opportunity.md`, `05-solutions.md`, `state.json`. **Portão:** sem `target_opportunity.id`, pare e rode `select-opportunity` (ou, se o usuário insistir, registre o risco em `decisions`).

# Passos

1. Monte 5–10 consultas a partir da oportunidade (dor na voz do cliente) e das finalistas, em português e inglês, com sinônimos do domínio. Registre-as no artefato.
2. Em paralelo (uma mensagem): `market-researcher` (produtos, apps, comparativos, pricing) e `technical-researcher` (GitHub via `gh` ou GitHub MCP, awesome-lists, registries, APIs, MCP servers).
3. Deduplique e classifique por `type` do schema (open_source, saas, app, library, api, mcp_server, template, content).
4. Pontue 0–100: aderência à oportunidade-alvo 30 · qualidade técnica 20 · manutenção 15 · segurança 15 · licença 10 · adoção 10. Mostre a nota por critério; critério sem dado = "?" (não zero).
5. Recomende por item: `use_as_base`, `integrate`, `inspire` ou `discard`.
6. Ordene a longlist (10–20) e marque a shortlist (3–5) para aprofundar nas etapas 9 e 10.
7. Registre fontes em `sources.md`. Atualize `state.json`: `references` (todos os campos obrigatórios, `accessed` = hoje); `stage: "analyze-competitors"`; `stages_done`.

# Saída

`08-references-longlist.md`: consultas e data; tabela da longlist (nome, tipo, link, notas por critério, total, recomendação); shortlist; lacunas `[inferência]`.

# Critérios de qualidade

- [ ] Toda referência tem URL e data de acesso.
- [ ] Score explicado por critério; popularidade não domina.
- [ ] Inclui ao menos um concorrente indireto ou "não consumo".

# Proibições

- Buscar sem oportunidade-alvo definida (salvo exceção registrada).
- Dar nota de licença sem ler o LICENSE.
- Clonar ou executar código de terceiros.

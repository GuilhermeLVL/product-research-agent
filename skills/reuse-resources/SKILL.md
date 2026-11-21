---
name: reuse-resources
description: Cruza as soluções finalistas com tudo que foi encontrado (código, bibliotecas, APIs, MCP servers, templates, padrões de UX, modelos de dados, aprendizados de issues e reviews, projetos do próprio usuário) e produz o mapa de reaproveitamento com economia de esforço e risco. Use para não reconstruir o que já existe.
---

# Objetivo

Mostrar, por capacidade necessária, o que reaproveitar, como, quanto economiza e com que risco — e como isso muda a escolha entre as finalistas.

# Entradas

- `05-solutions.md`, `08-references-longlist.md`, `09-competitors.md`, `10-open-source/*.md`, `state.json`.

# Passos

1. Para cada finalista, liste as capacidades necessárias (ex.: importar CSV, sincronizar entre duas pessoas).
2. Para cada capacidade, procure recurso em quatro tipos: **código** (libs, componentes, módulos), **integração** (APIs, MCP servers, auth, pagamento, IA), **conhecimento** (padrões de UX, onboarding, modelo de dados, decisões de arquitetura), **aprendizado** (issues e reviews que mostram o que deu errado).
3. Procure também no ambiente do usuário (outros repositórios, skills e plugins instalados) — **pergunte antes** de varrer pastas fora do projeto.
4. Lacuna sem recurso: busca focada com `technical-researcher`, ou registre "construir do zero" com motivo.
5. Para cada recurso: resolve exatamente? mantido? licença permite? usar/forkar/integrar/inspirar? economia P/M/G? risco de dependência (lock-in, custo, descontinuação)?
6. Conclua qual finalista fica mais barata/rápida graças ao reaproveitamento.
7. Atualize `state.json`: `references[].reuse`; `stage: "capture-requirements"`; `stages_done`. O orquestrador chama `qa-analyst` em seguida.

# Saída

`11-reuse-map.md`: tabela (capacidade, recurso, tipo, como usar, licença, economia, risco, fonte); "construir do zero"; impacto em cada finalista.

# Critérios de qualidade

- [ ] Toda capacidade das finalistas coberta (recurso ou "do zero" com motivo).
- [ ] Licença e risco de dependência por recurso.
- [ ] Conclusão comparando as finalistas.

# Proibições

- Recomendar recurso com licença incompatível.
- Varrer diretórios fora do projeto sem permissão.

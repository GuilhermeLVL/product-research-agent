# product-research-agent

Plugin do Claude Code que conduz **product discovery profissional + pesquisa de referências + especificação**, com evidência rastreável e guardrails determinísticos.

```
Outcome → Usuários/dores → Oportunidades (OST) → Oportunidade-alvo → Soluções → Premissas → Experimentos
→ Referências (GitHub, web, apps) → Reaproveitamento → Requisitos → PRD → Backlog → Arquitetura → (Build)
```

Princípio: **não buscar referências antes de definir outcome e oportunidade-alvo.** Referências servem a uma oportunidade escolhida, não a uma ideia vaga.

## Requisitos

- Claude Code com suporte a plugins (`claude plugin validate` disponível)
- `python3` ≥ 3.10 (hooks; só biblioteca padrão)
- `gh` autenticado (`gh auth status`) — usado pelo pesquisador técnico
- Para os MCPs: `uvx` (fetch, Python ≥ 3.11.5) e Node ≥ 24 com `npx` (memory, filesystem)

## Instalar

Teste rápido, sem instalar:

```bash
claude --plugin-dir /caminho/para/product-research-agent
```

Instalação via marketplace local:

```
/plugin marketplace add /caminho/para/product-research-agent
/plugin install product-research-agent@product-research-agent-marketplace
```

Na instalação, o plugin pede `github_token` (opcional, guardado como segredo). Pode usar a saída de `gh auth token` ou um fine-grained PAT só de leitura. Sem token, o GitHub MCP não conecta e o pesquisador usa o `gh`.

**Recomendado:** habilite o plugin só nos projetos onde vai pesquisar. Ele adiciona 17 skills, 8 agentes e 4 servidores MCP ao contexto de cada sessão.

## Biblioteca de métodos (opcional, recomendado)

O plugin pode usar as skills de [phuryn/pm-skills](https://github.com/phuryn/pm-skills) (MIT) como fonte de método — roteiro de entrevista, OST, premissas, experimentos, concorrentes, PRD, stories. Elas dão o método; este plugin mantém ordem, portões, evidência e estado. Sem elas, tudo funciona igual.

```
/plugin marketplace add phuryn/pm-skills
/plugin install pm-product-discovery@pm-skills
/plugin install pm-market-research@pm-skills
/plugin install pm-execution@pm-skills
```

Mapeamento, regras de uso e revisão de segurança: [docs/INTEGRATIONS.md](docs/INTEGRATIONS.md).

## Usar

```
/product-research-agent:research-product "app de finanças para casais"
```

- O orquestrador cria `research/<slug>/` com `state.json` e segue as etapas na ordem, pausando para sua aprovação em: outcome, oportunidade-alvo, 3 soluções finalistas, escopo do MVP e PRD.
- Rode de novo para **retomar** da etapa pendente.
- Sem perguntas (execução não supervisionada): `/product-research-agent:research-product "<ideia>" --sem-perguntas`. As suposições ficam no topo de cada artefato e em `decisions`. O PRD nunca é aprovado por suposição.
- Etapa avulsa: `/product-research-agent:analyze-open-source firefly-iii/firefly-iii actualbudget/actual`.
- Modo Build (stub da Fase 1): `/product-research-agent:build-product <slug>`. Só roda com `prd_approved: true` e aponta o fluxo de implementação.

### O que é gerado

```
research/<slug>/
├── state.json                 # estado e portões (schemas/research-record.schema.json)
├── sources.md                 # [S#] Título — URL — AAAA-MM-DD — tipo
├── 00-report.md               # resumo executivo (synthesizer)
├── 01-outcome.md … 09-competitors.md
├── 10-open-source/<owner>-<repo>.md
├── 11-reuse-map.md … 15-architecture.md
└── notes/                     # notas brutas dos subagentes
```

## Componentes

| Tipo | Itens |
|---|---|
| Skills (17) | `research-product` (orquestrador), `define-outcome`, `discover-users`, `map-opportunities`, `select-opportunity`, `generate-solutions`, `map-assumptions`, `design-experiments`, `discover-references`, `analyze-competitors`, `analyze-open-source`, `reuse-resources`, `capture-requirements`, `write-prd`, `create-backlog`, `design-architecture`, `build-product` (stub, só invocação explícita) |
| Subagentes (8) | `discovery-coach` (portões e perguntas), `user-researcher`, `market-researcher`, `technical-researcher`, `solution-designer`, `architect` (opus), `qa-analyst` (revisor adversarial, só leitura), `synthesizer` |
| Hooks (4) | `require-evidence` (`[fato]` sem URL+data e `state.json` fora do schema voltam para correção) · `block-external-writes` (nega segredos e `rm -rf`; pede confirmação para escrita externa e instalação) · `validate-before-build` (`build-product` só com PRD aprovado) · `protect-research` (não recria pesquisa existente) |
| MCPs (4) | GitHub (remoto, somente leitura), Fetch, Memory, Filesystem (restrito ao projeto). Busca web usa o `WebSearch` nativo |
| Apoio | `templates/` (9), `schemas/research-record.schema.json`, `docs/RESEARCH-RULES.md`, `docs/INTEGRATIONS.md`, `docs/DECISIONS.md`, `docs/SECURITY.md` |

### Evidência

| Marcador | Exige |
|---|---|
| `[fato]` | URL + data de acesso na linha, ou `[S#]` registrado em `sources.md` com URL e data |
| `[inferência]` | dizer de quais fontes vem |
| `[opinião do usuário]` | nada — e não vale como validação de mercado |
| `[hipótese]` | vira premissa em `06-assumptions.md` |

## Permissões recomendadas

Os hooks cobrem o essencial durante uma pesquisa. Para reforçar, veja o bloco de `permissions` em [docs/SECURITY.md](docs/SECURITY.md).

## Desenvolvimento

```bash
python3 -m unittest discover -s tests -v   # hooks, validador, frontmatter, templates, manifestos, plugin validate
claude plugin validate .
```

## Privacidade

O plugin não coleta telemetria. Ele conecta ao GitHub MCP remoto (api.githubcopilot.com; ver a [política de privacidade do GitHub](https://docs.github.com/site-policy/privacy-policies/github-general-privacy-statement)) e acessa as páginas que a pesquisa abrir. Os artefatos ficam no seu projeto.

## Roadmap

- **Fase 1 (atual):** 17 skills, 8 subagentes, 3 hooks, templates, schema, 4 MCPs, testes.
- **Fase 2:** Context7, exportação (Notion/Linear/Jira/GitHub Issues, sempre com confirmação), Postgres para histórico, score automatizado de repositórios via API do GitHub.
- **Fase 3:** `build-product` completo, evals (`claude plugin eval`), marketplace próprio, catálogo de skills/MCPs de terceiros com revisão de segurança.

## Créditos

Método: Teresa Torres (Opportunity Solution Tree), David Bland (assumption mapping), Rob Fitzpatrick (*The Mom Test*), JTBD. Projetos da comunidade consultados em [NOTICE](NOTICE).

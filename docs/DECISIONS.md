# Decisões e divergências do blueprint

Documentação oficial do Claude Code conferida em 2026-11-20 (code.claude.com/docs: plugins, plugins/manifest-reference, skills, sub-agents, hooks, mcp). Regra do blueprint: **a documentação vence o blueprint**.

## Divergências por causa da documentação

| # | Blueprint | Implementado | Motivo (doc) |
|---|---|---|---|
| D1 | `discovery-coach` conduz a entrevista com AskUserQuestion | O coach lê o estado e **devolve** próxima etapa, portão e perguntas; quem pergunta é a conversa principal (skill `research-product`) | `AskUserQuestion` é removida de todos os subagentes (sub-agents) |
| D2 | Token do GitHub MCP via `${VAR}` de ambiente | `userConfig.github_token` com `sensitive: true`, usado como `${user_config.github_token}` | Em `headers` de servidor remoto, variável ausente vira vazia e a conexão falha; `userConfig` sensível guarda o valor no armazenamento seguro (manifest-reference, mcp) |
| D3 | `disable-model-invocation` "se suportado" | Usado em `build-product` | Suportado; impede o modelo de invocar a skill, inclusive pela Skill tool (skills) |
| D4 | Agentes com permissões/MCP próprios | Agentes só com `tools`, `model`, `maxTurns` | Em agentes de plugin, `hooks`, `mcpServers` e `permissionMode` são ignorados (sub-agents) |
| D5 | Hook `require-evidence` em PostToolUse/Stop "falhando" | PostToolUse com exit 2 | PostToolUse não desfaz a gravação; exit 2 devolve o stderr ao modelo, que corrige na hora. Stop não foi usado para evitar laço (limite de continuações) — a verificação já ocorre a cada gravação |
| D6 | `validate-before-build` | UserPromptSubmit (`decision: block`) + PreToolUse no `Skill` (`deny`) | Slash command digitado não passa pela Skill tool; os dois eventos cobrem os dois caminhos (hooks) |

## Decisões de implementação

| # | Decisão | Motivo |
|---|---|---|
| I1 | Scripts dos hooks em **Python 3 (stdlib)**, não `.sh` | Parsing de JSON confiável sem depender de `jq`; testáveis com `unittest`. Nomes mantidos (`block-external-writes.py` etc.) |
| I2 | Validador próprio (`hooks/scripts/research_validator.py`) implementa o subconjunto de JSON Schema usado | Sem dependência externa (`jsonschema`); o schema continua padrão e serve a outras ferramentas |
| I3 | Hooks de guarda só agem com **pesquisa ativa** (`research/*/state.json` em `$CLAUDE_PROJECT_DIR`, no cwd ou acima) | Plugin habilitado vale para todos os projetos; negar `.env` ou pedir confirmação de `git push` em qualquer projeto atrapalharia o trabalho normal |
| I4 | `block-external-writes` **pede confirmação** (`ask`) para escrita externa e instalação; **nega** (`deny`) segredos e `rm -rf` | Blueprint permite "bloquear/pedir confirmação"; escrita externa pode ser desejada, segredo nunca |
| I5 | Marcadores `[fato]`, `[inferência]`, `[opinião do usuário]` + `[hipótese]` | `[hipótese]` liga o texto a `06-assumptions.md` |
| I6 | Fato aceita URL + data **na linha** ou `[S#]` com URL + data em `sources.md` | Mesma garantia ("URL e data por afirmação") sem poluir tabelas |
| I7 | Schema ganhou `scope_approved`, `solutions`, `mode`, `stages_done`, `idea`; `references.type` ganhou `app`, `mcp_server`, `content`; `decisions` virou objeto (data, decisão, by, motivo) | Portão de backlog ("escopo aprovado"), modo não supervisionado e rastreio de suposições exigem esses campos |
| I8 | Pesquisadores gravam notas brutas em `research/<slug>/notes/` e devolvem resumo + caminho | Seção 6 do blueprint ("resumo + caminho do artefato") |
| I9 | Relatório final em `00-report.md` (synthesizer) | Blueprint não nomeia o arquivo |
| I11 | phuryn/pm-skills integrado como **biblioteca de métodos opcional**, invocada pelas nossas skills; sem cópia de texto e sem `dependencies` no manifesto | Reaproveita método mantido pela comunidade sem perder portões, evidência e estado; o campo `dependencies` existe no manifesto, mas seu comportamento (instalação automática? marketplace?) não está documentado, e o plugin precisa funcionar sem eles |
| I12 | Hook `protect-research` (PreToolUse Write) nega `state.json` que apague etapas concluídas ou troque `created_at`; mudança em `sources.md` revalida todos os artefatos | Teste e2e: a retomada recriou e sobrescreveu a pesquisa porque a instrução "retome se existir" dependia do modelo olhar a pasta |
| I10 | `marketplace.json` na raiz do próprio repositório | Permite `/plugin marketplace add <pasta>` local; publicação continua fora da Fase 1 |

## MCPs da Fase 1

| Servidor | Configuração | Observação |
|---|---|---|
| GitHub | remoto `https://api.githubcopilot.com/mcp/readonly` | Somente leitura pela URL; `gh` CLI continua como alternativa sem token extra |
| Fetch | `uvx mcp-server-fetch` (PyPI 2026.11.18) | Devolve o conteúdo principal em markdown, sem resumo (o `WebFetch` nativo resume) — útil para citações literais. Requer Python ≥ 3.11.5 |
| Memory | `npx -y @modelcontextprotocol/server-memory`, `MEMORY_FILE_PATH=${CLAUDE_PROJECT_DIR}/research/.memory.jsonl` | Complementa `state.json`; requer Node ≥ 24 |
| Filesystem | `npx -y @modelcontextprotocol/server-filesystem ${CLAUDE_PROJECT_DIR}` | Restrito ao projeto. Redundante com Read/Write nativos; mantido por pedido do blueprint. Skills gravam com Write nativo; segredos via MCP são negados pelo hook |
| Web search | **nenhum MCP** | `WebSearch`/`WebFetch` nativos primeiro, como o blueprint indica |

## Perguntas abertas

- `${CLAUDE_PLUGIN_ROOT}` dentro do corpo de **agentes** não está documentado (em skills, está). O `discovery-coach` tem regra de fallback caso não expanda.
- Comportamento de `permissionDecision: "ask"` em modo `bypassPermissions` não está documentado; testar na sessão interativa.
- Custo de contexto: 17 descrições de skill + 8 de agentes + ferramentas de 4 MCPs em toda sessão em que o plugin estiver habilitado. Recomendação: habilitar por projeto.

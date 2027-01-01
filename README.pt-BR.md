# Product Research Agent

**Um plugin do Claude Code que leva uma ideia de produto até requisitos aprovados. Afirmação sem fonte volta para correção.**

[English](README.md) · Português · [Español](README.es.md)

![Uma nota de pesquisa com duas afirmações sem fonte válida e as respostas reais dos hooks que as recusaram](docs/readme/guards.pt-BR.webp)

*Saída real das travas do plugin numa nota de exemplo.*

**[Ver no portfólio](https://full-stack-ai-portfolio.vercel.app/projects?p=pesquisa)** · [Regras de pesquisa](docs/RESEARCH-RULES.md) · [Decisões de projeto](docs/DECISIONS.md)

Feito com skills, subagentes, hooks e MCP do Claude Code. As travas são Python puro, sem dependências.

## O problema

Construir ficou rápido. Descobrir que ninguém pediu o produto ainda leva meses.

Um agente consegue fazer a pesquisa, com dois riscos. Ele pode inventar um número e escrevê-lo com segurança. Também pode pular direto para as funções, porque essa é a parte fácil. Este plugin é para fundadores, gerentes de produto e desenvolvedores que querem a pesquisa feita em ordem, com fontes que dá para abrir.

## Como funciona

1. **Você dá uma frase**, como "app de finanças para casais".
2. **Ele começa pelo resultado esperado e pelas pessoas**, antes de olhar concorrente ou repositório.
3. **Subagentes especialistas pesquisam em paralelo** e gravam as notas em arquivos do seu projeto.
4. **Ele para em cinco decisões** e espera você: resultado, oportunidade-alvo, três soluções finalistas, escopo do MVP e PRD.
5. **Ele termina com PRD, backlog e uma arquitetura inicial**, mais a lista de todas as fontes com link e data.

Se você sair no meio, rode o comando de novo. Ele continua da etapa em que parou.

## Arquitetura

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/readme/architecture.pt-BR-dark.svg">
  <img alt="Quinze etapas, do resultado à arquitetura. As etapas 1, 4, 5, 12 e 13 esperam uma pessoa. Abaixo, oito subagentes e quatro travas em código." src="docs/readme/architecture.pt-BR.svg">
</picture>

A skill `research-product` é a orquestradora. Ela lê o `state.json`, chama a skill da etapa atual e distribui o trabalho entre os subagentes. Os hooks rodam fora do modelo, a cada gravação e a cada comando.

## Decisões de projeto

| Decisão | Por quê | O que custa |
| :-- | :-- | :-- |
| Um script confere a evidência | O prompt pede fonte. O hook que recusa a gravação garante que ela está lá. | Ele confere que há link e data. Saber se a página sustenta a frase é trabalho do crítico. |
| O problema vem antes das referências | Olhar concorrentes primeiro leva a copiar uma solução de que ninguém precisava. | Demora mais para aparecer algo com cara de produto. |
| O estado fica em arquivo | O `state.json` segue um JSON Schema. Dá para parar, retomar e ler tudo no Git. | O modelo precisa manter o arquivo válido. Um hook o recusa quando não está. |
| O crítico não pode editar | O `qa-analyst` só tem ferramentas de leitura. Ele aponta, outro corrige. | Uma rodada a mais antes de seguir. |
| O PRD nunca é aprovado por suposição | Sem ninguém acompanhando, o plugin pode supor algumas respostas. Esta sempre precisa de você. | Uma execução sozinha ainda termina com uma pergunta para você. |

## Padrões usados no código

| Padrão | Onde |
| :-- | :-- |
| Orquestrador com trabalhadores especialistas | [`skills/research-product/SKILL.md`](skills/research-product/SKILL.md), [`agents/`](agents) |
| Travas como hooks, fora do modelo | [`hooks/hooks.json`](hooks/hooks.json), [`hooks/scripts/`](hooks/scripts) |
| Portões entre etapas | [`hooks/scripts/research_validator.py`](hooks/scripts/research_validator.py) (`checar_portao`) |
| Estado validado por esquema | [`schemas/research-record.schema.json`](schemas/research-record.schema.json) |
| Falha fechada: erro inesperado bloqueia o build | [`hooks/scripts/validate-before-build.py`](hooks/scripts/validate-before-build.py) |
| Menor privilégio, com ferramentas declaradas por agente | [`agents/`](agents) |

## Onde a IA entra e onde é regra

**A IA** faz a pesquisa: oito subagentes para orientação, usuários, mercado, busca técnica, soluções, arquitetura, crítica e síntese.

**O código** segura quatro linhas que o modelo não cruza:

- Fato sem link e data de acesso volta para correção.
- Ler segredo e excluir em massa são negados, e gravar em serviço externo pede confirmação.
- Uma etapa concluída não pode ser apagada por um recomeço.
- O comando de build fica bloqueado até o PRD ser aprovado.

## Como foi testado

- **51 testes automáticos** cobrem as travas e a estrutura do plugin. Passaram em 1º de janeiro de 2027.
- `claude plugin validate .` passa.
- A qualidade da pesquisa em si ainda não foi medida. Uma avaliação está nos próximos passos.

## Instalar e usar

Você precisa do Claude Code, Python 3.10 ou mais novo e do [`gh`](https://cli.github.com) autenticado. Os servidores MCP também usam `uvx` e Node 24 com `npx`.

```bash
git clone https://github.com/GuilhermeLVL/product-research-agent.git
claude --plugin-dir ./product-research-agent
```

Dentro do Claude Code:

```text
/product-research-agent:research-product "app de finanças para casais"
```

Para instalar de vez:

```text
/plugin marketplace add GuilhermeLVL/product-research-agent
/plugin install product-research-agent@product-research-agent-marketplace
```

O token do GitHub que ele pede é opcional e só precisa de leitura. Sem ele, o pesquisador técnico usa o `gh`. Sugiro habilitar o plugin só nos projetos em que você vai pesquisar, porque as skills, os agentes e os servidores ocupam contexto.

Rodar os testes:

```bash
python3 -m unittest discover -s tests -v
```

### O que você recebe

```text
research/<slug>/
├── state.json          etapa, aprovações e decisões
├── sources.md          todas as fontes, com link e data
├── 00-report.md        resumo executivo
├── 01-outcome.md … 15-architecture.md
├── 10-open-source/     um arquivo por repositório analisado
└── notes/              notas brutas dos subagentes
```

## Limites conhecidos

- `build-product` é um esboço. Ele confere a aprovação, resume o plano e indica um fluxo de construção. Não escreve código.
- O filtro de segredos nos comandos de terminal é uma segunda camada e pode ser contornado. A barreira de verdade são as regras de permissão em [docs/SECURITY.md](docs/SECURITY.md).
- Prompts, modelos de documento e mensagens estão em português.
- As travas de comando só agem em projeto com pesquisa ativa, para não atrapalhar o resto do seu trabalho.
- Os servidores MCP locais baixam os pacotes no primeiro uso, sem versão fixa.

## Estrutura do projeto

```text
skills/      17 skills: uma por etapa, a orquestradora e o esboço de build
agents/      8 subagentes
hooks/       4 travas e o validador que elas compartilham
schemas/     JSON Schema do estado da pesquisa
templates/   PRD, backlog, árvore de oportunidades e outros
docs/        regras, decisões, integrações e segurança
tests/       testes dos hooks e da estrutura
```

## Créditos e licença

O método se apoia em Teresa Torres (Opportunity Solution Tree), David Bland (mapa de premissas), Rob Fitzpatrick (*The Mom Test*) e Jobs to be Done. Os projetos da comunidade estão em [NOTICE](NOTICE). Se você instalar [phuryn/pm-skills](https://github.com/phuryn/pm-skills), o plugin o usa como biblioteca de métodos: veja [docs/INTEGRATIONS.md](docs/INTEGRATIONS.md).

[MIT](LICENSE). Feito por [Guilherme Pinheiro de Oliveira](https://full-stack-ai-portfolio.vercel.app/).

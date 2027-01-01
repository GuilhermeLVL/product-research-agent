# Product Research Agent

**A Claude Code plugin that takes a product idea to approved requirements. A claim without a source goes back for correction.**

English · [Português](README.pt-BR.md) · [Español](README.es.md)

![A research note with two claims that lack a valid source, and the real answers of the hooks that refused them](docs/readme/guards.webp)

*Real output of the plugin's guards on a sample note. The plugin works in Brazilian Portuguese: `[fato]` marks a fact and `[inferência]` an inference.*

**[See it in the portfolio](https://full-stack-ai-portfolio.vercel.app/projects?p=pesquisa)** · [Research rules](docs/RESEARCH-RULES.md) · [Design decisions](docs/DECISIONS.md)

Built with Claude Code skills, subagents, hooks and MCP. The guards are plain Python with no dependencies.

## The problem

Building got fast. Finding out that nobody asked for the product still takes months.

An agent can do the research, with two risks. It may invent a number and write it with confidence. It may also jump straight to features, because that is the easy part. This plugin is for founders, product managers and developers who want the research done in order, with sources they can open.

## How it works

1. **You give it one sentence**, such as "finance app for couples".
2. **It starts with the outcome and the people**, before looking at any competitor or repository.
3. **Specialist subagents research in parallel** and save their notes as files in your project.
4. **It stops at five decisions** and waits for you: outcome, target opportunity, three finalist solutions, MVP scope and PRD.
5. **It ends with a PRD, a backlog and an initial architecture**, plus a list of every source with link and date.

If you leave halfway, run the command again. It continues from the stage where it stopped.

## Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/readme/architecture-dark.svg">
  <img alt="Fifteen stages from outcome to architecture. Stages 1, 4, 5, 12 and 13 wait for a person. Below, eight subagents and four guards in code." src="docs/readme/architecture.svg">
</picture>

The `research-product` skill is the orchestrator. It reads `state.json`, calls the skill of the current stage and hands work to the subagents. The hooks run outside the model, on every write and every command.

## Design decisions

| Decision | Why | What it costs |
| :-- | :-- | :-- |
| Evidence is checked by a script | A prompt asks for sources. A hook that rejects the write makes sure they are there. | It checks that a link and a date exist. Whether the page supports the claim is the critic's job. |
| The problem comes before the references | Looking at competitors first leads to copying a solution nobody needed. | It takes longer to reach something that looks like a product. |
| State lives in files | `state.json` follows a JSON Schema, so a run can stop and resume, and you can read everything in Git. | The model has to keep the file valid. A hook refuses it when it is not. |
| The critic cannot edit | `qa-analyst` has only read tools. It points at problems and someone else fixes them. | One extra round before moving on. |
| The PRD is never approved by assumption | In unattended mode the plugin may assume some answers. This one always needs you. | An unattended run still ends with one question for you. |

## Patterns in the code

| Pattern | Where |
| :-- | :-- |
| Orchestrator with specialist workers | [`skills/research-product/SKILL.md`](skills/research-product/SKILL.md), [`agents/`](agents) |
| Guardrails as hooks, outside the model | [`hooks/hooks.json`](hooks/hooks.json), [`hooks/scripts/`](hooks/scripts) |
| Stage gates | [`hooks/scripts/research_validator.py`](hooks/scripts/research_validator.py) (`checar_portao`) |
| State validated by schema | [`schemas/research-record.schema.json`](schemas/research-record.schema.json) |
| Fail closed: an unexpected error blocks the build | [`hooks/scripts/validate-before-build.py`](hooks/scripts/validate-before-build.py) |
| Least privilege, with tools declared per agent | [`agents/`](agents) |

## Where AI is used, and where it is not

**AI** does the research: eight subagents for guidance, users, market, technical search, solutions, architecture, criticism and synthesis.

**Code** holds four lines the model cannot cross:

- A fact without a link and an access date goes back for correction.
- Reading secrets and mass deletion are denied, and writing to outside services asks you first.
- A finished stage cannot be erased by starting over.
- The build command is blocked until the PRD is approved.

## How it was tested

- **51 automated tests** cover the guards and the plugin structure. They passed on 1 January 2027.
- `claude plugin validate .` passes.
- The quality of the research itself has not been measured yet. An evaluation is on the roadmap.

## Install and use

You need Claude Code, Python 3.10 or newer and an authenticated [`gh`](https://cli.github.com). The MCP servers also use `uvx` and Node 24 with `npx`.

```bash
git clone https://github.com/GuilhermeLVL/product-research-agent.git
claude --plugin-dir ./product-research-agent
```

Inside Claude Code:

```text
/product-research-agent:research-product "finance app for couples"
```

To install it for good:

```text
/plugin marketplace add GuilhermeLVL/product-research-agent
/plugin install product-research-agent@product-research-agent-marketplace
```

The GitHub token it asks for is optional and only needs read access. Without it, the technical researcher uses `gh`. I suggest enabling the plugin only in the projects where you do research, because its skills, agents and servers take up context.

Run the tests:

```bash
python3 -m unittest discover -s tests -v
```

### What you get

```text
research/<slug>/
├── state.json          stage, approvals and decisions
├── sources.md          every source, with link and date
├── 00-report.md        executive summary
├── 01-outcome.md … 15-architecture.md
├── 10-open-source/     one file per repository analyzed
└── notes/              raw notes from the subagents
```

## Known limits

- `build-product` is a stub. It checks the approval, summarizes the plan and points to a build workflow. It writes no code.
- The secret filter on shell commands is a second layer and can be bypassed. The permission rules in [docs/SECURITY.md](docs/SECURITY.md) are the real boundary.
- Prompts, templates and messages are in Brazilian Portuguese.
- The guards on commands only act in a project that has an active research, so they stay out of your other work.
- The local MCP servers download their packages on first use, without a pinned version.

## Project structure

```text
skills/      17 skills, one per stage plus the orchestrator and the build stub
agents/      8 subagents
hooks/       4 guards and the validator they share
schemas/     JSON Schema of the research state
templates/   PRD, backlog, opportunity tree and others
docs/        rules, decisions, integrations and security
tests/       tests for the hooks and the structure
```

## Credits and license

The method draws on Teresa Torres (Opportunity Solution Tree), David Bland (assumption mapping), Rob Fitzpatrick (*The Mom Test*) and Jobs to be Done. Community projects are listed in [NOTICE](NOTICE). If you install [phuryn/pm-skills](https://github.com/phuryn/pm-skills), the plugin uses it as a library of methods: see [docs/INTEGRATIONS.md](docs/INTEGRATIONS.md).

[MIT](LICENSE). Built by [Guilherme Pinheiro de Oliveira](https://full-stack-ai-portfolio.vercel.app/).

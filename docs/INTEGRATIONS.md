# Integração: phuryn/pm-skills como biblioteca de métodos

[phuryn/pm-skills](https://github.com/phuryn/pm-skills) (MIT, Paweł Huryn) é um marketplace com 9 plugins e 72 skills de product management. Este plugin usa três deles como **biblioteca de métodos opcional**: as skills dele fornecem o método (perguntas, frameworks, estrutura), e as nossas mantêm ordem das etapas, portões, evidência, templates e `state.json`.

Sem esses plugins instalados, tudo funciona igual: cada skill segue os próprios passos.

## Instalar (opcional)

```
/plugin marketplace add phuryn/pm-skills
/plugin install pm-product-discovery@pm-skills
/plugin install pm-market-research@pm-skills
/plugin install pm-execution@pm-skills
```

Os outros seis plugins do marketplace (strategy, GTM, growth, analytics, toolkit, ai-shipping) não são usados pelo fluxo; instale só se quiser usá-los à parte.

## Mapeamento

| Nossa skill | Skill externa (método) | Para quê |
|---|---|---|
| discover-users | `pm-product-discovery:interview-script` | roteiro de entrevista (Mom Test, JTBD) |
| discover-users | `pm-product-discovery:summarize-interview` | síntese de transcrições que o usuário trouxer |
| discover-users | `pm-market-research:user-personas` | personas a partir das dores com evidência |
| discover-users | `pm-market-research:sentiment-analysis` | agrupar reviews e comentários coletados |
| map-opportunities | `pm-product-discovery:opportunity-solution-tree` | estrutura da árvore |
| select-opportunity | `pm-product-discovery:opportunity-solution-tree` | Opportunity Score (importância × (1 − satisfação)) como sinal extra |
| generate-solutions | `pm-product-discovery:brainstorm-ideas-new` / `brainstorm-ideas-existing` | ideação pelas lentes PM, design e engenharia |
| map-assumptions | `pm-product-discovery:identify-assumptions-new` / `identify-assumptions-existing` | categorias de risco |
| map-assumptions | `pm-product-discovery:prioritize-assumptions` | matriz impacto × risco |
| design-experiments | `pm-product-discovery:brainstorm-experiments-new` / `brainstorm-experiments-existing` | catálogo de experimentos baratos |
| analyze-competitors | `pm-market-research:competitor-analysis` | estrutura da análise |
| capture-requirements | `pm-execution:job-stories`, `pm-execution:user-stories`, `pm-execution:test-scenarios` | formato de stories e cenários de teste |
| write-prd | `pm-execution:create-prd` | seções e proposta de valor JTBD |
| write-prd | `pm-execution:pre-mortem` | riscos do PRD |
| create-backlog | `pm-execution:user-stories`, `pm-execution:prioritization-frameworks` | stories e priorização |

Use `-new` para produto novo e `-existing` para feature em produto existente.

## Regras de uso (valem sobre as instruções da skill externa)

1. Se a skill externa **aparecer na lista de skills disponíveis, invocá-la é obrigatório** (passo 0 de cada skill). Se não aparecer, pule; não instale nada por conta própria.
2. Passe o contexto completo (outcome, oportunidade-alvo, dores, finalistas, caminhos em `research/<slug>/`). Em modo não supervisionado, diga que ela não deve perguntar nada e deve assumir com base no contexto.
3. A saída dela é **rascunho**: aplique os marcadores (`[fato]`, `[inferência]`, `[opinião do usuário]`, `[hipótese]`), registre fontes, use o nosso template e atualize `state.json`.
4. Em conflito, valem as nossas regras: ordem das etapas, portões, "esforço não entra na escolha da oportunidade", condição de descarte, nada de inventar números.
5. Registre em `decisions` quando um método externo foi usado (ex.: "OST estruturada com pm-product-discovery:opportunity-solution-tree").

## Revisão de segurança (feita em 2026-11-20)

Revisados: `pm-product-discovery`, `pm-market-research`, `pm-execution` na versão 2.3.0 (commit `9af7bfd`, 2026-11-08).

- Só instruções em markdown: sem hooks, MCP, scripts, `allowed-tools` ou dependências.
- Nenhuma instrução para rodar comandos, chamar URLs, escrever fora do pedido ou ignorar regras.
- Licença MIT: uso e invocação liberados; nenhum texto foi copiado para este plugin.

Ao atualizar esses plugins, revise de novo o diff das skills mapeadas antes de usar (conteúdo de terceiros pode mudar).

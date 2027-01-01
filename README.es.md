# Product Research Agent

**Un plugin de Claude Code que lleva una idea de producto hasta requisitos aprobados. Una afirmación sin fuente vuelve para corregirse.**

[English](README.md) · [Português](README.pt-BR.md) · Español

![Una nota de investigación con dos afirmaciones sin fuente válida y las respuestas reales de los hooks que las rechazaron](docs/readme/guards.es.webp)

*Salida real de los controles del plugin sobre una nota de ejemplo. El plugin trabaja en portugués de Brasil: `[fato]` marca un hecho e `[inferência]` una inferencia.*

**[Ver en el portafolio](https://full-stack-ai-portfolio.vercel.app/projects?p=pesquisa)** · [Reglas de investigación](docs/RESEARCH-RULES.md) · [Decisiones de diseño](docs/DECISIONS.md)

Hecho con skills, subagentes, hooks y MCP de Claude Code. Los controles son Python puro, sin dependencias.

## El problema

Construir se volvió rápido. Descubrir que nadie pidió el producto sigue llevando meses.

Un agente puede hacer la investigación, con dos riesgos. Puede inventar un número y escribirlo con seguridad. También puede saltar directo a las funciones, porque esa es la parte fácil. Este plugin es para fundadores, responsables de producto y desarrolladores que quieren la investigación en orden, con fuentes que se pueden abrir.

## Cómo funciona

1. **Le das una frase**, como "app de finanzas para parejas".
2. **Empieza por el resultado esperado y las personas**, antes de mirar competidores o repositorios.
3. **Subagentes especialistas investigan en paralelo** y guardan sus notas como archivos de tu proyecto.
4. **Se detiene en cinco decisiones** y te espera: resultado, oportunidad objetivo, tres soluciones finalistas, alcance del MVP y PRD.
5. **Termina con un PRD, un backlog y una arquitectura inicial**, más la lista de todas las fuentes con enlace y fecha.

Si sales a la mitad, ejecuta el comando otra vez. Sigue desde la etapa en la que se detuvo.

## Arquitectura

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/readme/architecture.es-dark.svg">
  <img alt="Quince etapas, del resultado a la arquitectura. Las etapas 1, 4, 5, 12 y 13 esperan a una persona. Debajo, ocho subagentes y cuatro controles en código." src="docs/readme/architecture.es.svg">
</picture>

La skill `research-product` es la orquestadora. Lee `state.json`, llama a la skill de la etapa actual y reparte el trabajo entre los subagentes. Los hooks corren fuera del modelo, en cada escritura y en cada comando.

## Decisiones de diseño

| Decisión | Por qué | Qué cuesta |
| :-- | :-- | :-- |
| Un script comprueba la evidencia | El prompt pide fuentes. El hook que rechaza la escritura garantiza que estén. | Comprueba que hay enlace y fecha. Saber si la página sostiene la frase es trabajo del crítico. |
| El problema va antes que las referencias | Mirar primero a los competidores lleva a copiar una solución que nadie necesitaba. | Tarda más en aparecer algo con forma de producto. |
| El estado vive en archivos | `state.json` sigue un JSON Schema. Se puede parar, retomar y leer todo en Git. | El modelo tiene que mantener el archivo válido. Un hook lo rechaza cuando no lo está. |
| El crítico no puede editar | `qa-analyst` solo tiene herramientas de lectura. Señala, y otro corrige. | Una ronda más antes de seguir. |
| El PRD nunca se aprueba por suposición | Sin nadie delante, el plugin puede suponer algunas respuestas. Esta siempre te necesita. | Una ejecución desatendida aún termina con una pregunta para ti. |

## Patrones en el código

| Patrón | Dónde |
| :-- | :-- |
| Orquestador con trabajadores especialistas | [`skills/research-product/SKILL.md`](skills/research-product/SKILL.md), [`agents/`](agents) |
| Controles como hooks, fuera del modelo | [`hooks/hooks.json`](hooks/hooks.json), [`hooks/scripts/`](hooks/scripts) |
| Puertas entre etapas | [`hooks/scripts/research_validator.py`](hooks/scripts/research_validator.py) (`checar_portao`) |
| Estado validado por esquema | [`schemas/research-record.schema.json`](schemas/research-record.schema.json) |
| Fallo cerrado: un error inesperado bloquea el build | [`hooks/scripts/validate-before-build.py`](hooks/scripts/validate-before-build.py) |
| Mínimo privilegio, con herramientas declaradas por agente | [`agents/`](agents) |

## Dónde hay IA y dónde hay reglas

**La IA** hace la investigación: ocho subagentes para guía, usuarios, mercado, búsqueda técnica, soluciones, arquitectura, crítica y síntesis.

**El código** mantiene cuatro líneas que el modelo no cruza:

- Un hecho sin enlace ni fecha de acceso vuelve para corregirse.
- Leer secretos y borrar en masa se deniega, y escribir en servicios externos te pide confirmación.
- Una etapa terminada no se puede borrar empezando de nuevo.
- El comando de build queda bloqueado hasta que se aprueba el PRD.

## Cómo se probó

- **51 pruebas automáticas** cubren los controles y la estructura del plugin. Pasaron el 1 de enero de 2027.
- `claude plugin validate .` pasa.
- La calidad de la investigación en sí aún no se ha medido. Hay una evaluación en los próximos pasos.

## Instalar y usar

Necesitas Claude Code, Python 3.10 o más reciente y [`gh`](https://cli.github.com) autenticado. Los servidores MCP también usan `uvx` y Node 24 con `npx`.

```bash
git clone https://github.com/GuilhermeLVL/product-research-agent.git
claude --plugin-dir ./product-research-agent
```

Dentro de Claude Code:

```text
/product-research-agent:research-product "app de finanzas para parejas"
```

Para instalarlo de forma permanente:

```text
/plugin marketplace add GuilhermeLVL/product-research-agent
/plugin install product-research-agent@product-research-agent-marketplace
```

El token de GitHub que pide es opcional y solo necesita lectura. Sin él, el investigador técnico usa `gh`. Sugiero activar el plugin solo en los proyectos donde vas a investigar, porque sus skills, agentes y servidores ocupan contexto.

Ejecutar las pruebas:

```bash
python3 -m unittest discover -s tests -v
```

### Qué recibes

```text
research/<slug>/
├── state.json          etapa, aprobaciones y decisiones
├── sources.md          todas las fuentes, con enlace y fecha
├── 00-report.md        resumen ejecutivo
├── 01-outcome.md … 15-architecture.md
├── 10-open-source/     un archivo por repositorio analizado
└── notes/              notas en bruto de los subagentes
```

## Límites conocidos

- `build-product` es un esbozo. Comprueba la aprobación, resume el plan e indica un flujo de construcción. No escribe código.
- El filtro de secretos en los comandos de terminal es una segunda capa y se puede eludir. La barrera real son las reglas de permisos de [docs/SECURITY.md](docs/SECURITY.md).
- Los prompts, las plantillas y los mensajes están en portugués de Brasil.
- Los controles de comandos solo actúan en un proyecto con una investigación activa, para no estorbar en el resto de tu trabajo.
- Los servidores MCP locales descargan sus paquetes en el primer uso, sin versión fija.

## Estructura del proyecto

```text
skills/      17 skills: una por etapa, la orquestadora y el esbozo de build
agents/      8 subagentes
hooks/       4 controles y el validador que comparten
schemas/     JSON Schema del estado de la investigación
templates/   PRD, backlog, árbol de oportunidades y otros
docs/        reglas, decisiones, integraciones y seguridad
tests/       pruebas de los hooks y de la estructura
```

## Créditos y licencia

El método se apoya en Teresa Torres (Opportunity Solution Tree), David Bland (mapa de supuestos), Rob Fitzpatrick (*The Mom Test*) y Jobs to be Done. Los proyectos de la comunidad están en [NOTICE](NOTICE). Si instalas [phuryn/pm-skills](https://github.com/phuryn/pm-skills), el plugin lo usa como biblioteca de métodos: mira [docs/INTEGRATIONS.md](docs/INTEGRATIONS.md).

[MIT](LICENSE). Hecho por [Guilherme Pinheiro de Oliveira](https://full-stack-ai-portfolio.vercel.app/).

#!/usr/bin/env python3
"""PostToolUse (Write|Edit|MultiEdit|filesystem MCP) em research/<slug>/**.

- .md de pesquisa: todo trecho [fato] precisa de URL + data de acesso
  (AAAA-MM-DD) ou de [S#] registrado em research/<slug>/sources.md com URL
  e data. Tabelas são checadas célula a célula.
- research/<slug>/state.json: precisa obedecer ao schema.

Só vale para arquivos em <raiz do projeto>/research/<slug>/, onde a raiz é
$CLAUDE_PROJECT_DIR ou o cwd do evento. Falha = exit 2 + stderr: o Claude Code
devolve a mensagem ao modelo, que corrige na hora.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import research_validator as rv  # noqa: E402  # pyright: ignore[reportMissingImports]


def localizar(evento: dict) -> tuple[Path, Path, tuple[str, ...]] | None:
    """Devolve (arquivo, pasta da pesquisa, partes relativas a ela) ou None."""
    entrada = evento.get("tool_input")
    if not isinstance(entrada, dict):
        return None
    bruto = entrada.get("file_path") or entrada.get("path")
    if not isinstance(bruto, str) or not bruto:
        return None
    cwd = Path(str(evento.get("cwd") or "."))
    arquivo = Path(bruto) if Path(bruto).is_absolute() else cwd / bruto
    arquivo = arquivo.resolve()
    raizes = [Path(os.environ["CLAUDE_PROJECT_DIR"])] if os.environ.get("CLAUDE_PROJECT_DIR") else []
    raizes.append(cwd)
    for raiz in raizes:
        try:
            rel = arquivo.relative_to(raiz.resolve()).parts
        except ValueError:
            continue
        if len(rel) >= 3 and rel[0] == "research":
            return arquivo, raiz.resolve() / "research" / rel[1], rel[2:]
    return None


def main() -> int:
    try:
        evento = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        return 0
    if not isinstance(evento, dict):
        return 0
    achado = localizar(evento)
    if achado is None:
        return 0
    arquivo, pesquisa, dentro = achado
    if not arquivo.is_file():
        return 0

    if dentro == ("state.json",):
        try:
            estado = json.loads(arquivo.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            print(f"require-evidence: {arquivo} não é JSON válido: {e}", file=sys.stderr)
            return 2
        erros = rv.validar_estado(estado) if isinstance(estado, dict) else ["$: esperado objeto"]
        if erros:
            print(f"require-evidence: {arquivo} fora do schema:\n  " + "\n  ".join(erros[:20]), file=sys.stderr)
            return 2
        return 0

    if dentro == ("sources.md",):
        # Fontes mudaram: revalida todos os artefatos (referências [S#] podem ter quebrado).
        erros = rv.problemas_da_pesquisa(pesquisa)
        if erros:
            print("require-evidence: depois desta mudança em sources.md, há referências quebradas:\n  "
                  + "\n  ".join(erros[:20]) + "\nRestaure as entradas [S#] ou corrija os artefatos.", file=sys.stderr)
            return 2
        return 0
    if arquivo.suffix != ".md":
        return 0
    fontes = rv.fontes_registradas(pesquisa / "sources.md")
    problemas = rv.problemas_de_evidencia(arquivo.read_text(encoding="utf-8", errors="replace"), fontes)
    if not problemas:
        return 0
    lista = "\n".join(f"  linha {n}: {m}: {t[:140]}" for n, m, t in problemas[:15])
    print(
        f"require-evidence: {len(problemas)} afirmação(ões) [fato] sem fonte válida em {arquivo}:\n{lista}\n"
        "Corrija: URL + data de acesso (AAAA-MM-DD) no trecho, ou [S#] registrado em sources.md "
        "com URL e data. Se não há fonte, troque para [inferência] ou [hipótese].",
        file=sys.stderr,
    )
    return 2


if __name__ == "__main__":
    sys.exit(main())

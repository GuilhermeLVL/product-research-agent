#!/usr/bin/env python3
"""PreToolUse (Write) em research/<slug>/state.json: não recriar pesquisa existente.

Nega a gravação se o novo state.json apagaria etapas concluídas ou trocaria
created_at — sinal de pesquisa nova por cima de uma existente. Para recomeçar
de verdade, a pessoa move ou renomeia a pasta antes.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import research_validator as rv  # noqa: E402  # pyright: ignore[reportMissingImports]


def main() -> int:
    try:
        evento = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        return 0
    if not isinstance(evento, dict) or evento.get("tool_name") != "Write":
        return 0
    entrada = evento.get("tool_input")
    if not isinstance(entrada, dict) or not isinstance(entrada.get("file_path"), str):
        return 0
    alvo = Path(entrada["file_path"])
    if not alvo.is_absolute():
        alvo = Path(str(evento.get("cwd") or ".")) / alvo
    if alvo.name != "state.json" or alvo.parent.parent.name != "research" or not alvo.is_file():
        return 0
    try:
        antigo = json.loads(alvo.read_text(encoding="utf-8"))
        novo = json.loads(str(entrada.get("content", "")))
    except json.JSONDecodeError:
        return 0  # JSON inválido é tratado pelo require-evidence
    erros = rv.regressao_de_estado(antigo, novo)
    if not erros:
        return 0
    etapa = antigo.get("stage", "?") if isinstance(antigo, dict) else "?"
    motivo = (f"protect-research: já existe uma pesquisa em {alvo.parent} (etapa atual: {etapa}); "
              + "; ".join(erros)
              + ". Retome a partir de state.json (leia-o e continue de 'stage') em vez de recriar. "
                "Para recomeçar do zero, peça ao usuário para mover a pasta antes.")
    json.dump({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                      "permissionDecisionReason": motivo}}, sys.stdout)
    return 0


if __name__ == "__main__":
    sys.exit(main())

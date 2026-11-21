#!/usr/bin/env python3
"""Portão do modo Build: build-product só roda com PRD aprovado.

Atende dois eventos:
- UserPromptSubmit: o usuário digitou /product-research-agent:build-product …
- PreToolUse (Skill): o modelo tentou invocar a skill build-product.

Qual pesquisa: o slug citado nos argumentos; senão, a única pasta em
research/. Bloqueia se o portão "build" falhar **ou se qualquer erro
acontecer** (fail-closed).
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import research_validator as rv  # noqa: E402  # pyright: ignore[reportMissingImports]

GATILHO = re.compile(r"(^|[\s/:])build-product\b")


def texto_do_evento(evento: dict) -> str | None:
    nome = evento.get("hook_event_name")
    if nome == "UserPromptSubmit":
        prompt = str(evento.get("prompt", ""))
        return prompt if re.match(r"\s*/(product-research-agent:)?build-product\b", prompt) else None
    if nome == "PreToolUse" and evento.get("tool_name") == "Skill":
        entrada = evento.get("tool_input")
        entrada = entrada if isinstance(entrada, dict) else {}
        skill = str(entrada.get("skill", ""))
        if GATILHO.search(skill):
            return f"{skill} {entrada.get('args', '')}"
    return None


def raiz_do_projeto(cwd: Path) -> Path:
    candidatos = [Path(os.environ["CLAUDE_PROJECT_DIR"])] if os.environ.get("CLAUDE_PROJECT_DIR") else []
    candidatos += [cwd, *cwd.resolve().parents]
    for c in candidatos:
        if (c / "research").is_dir():
            return c
    return cwd


def escolher_estado(cwd: Path, texto: str) -> tuple[Path | None, str]:
    estados = sorted(raiz_do_projeto(cwd).glob("research/*/state.json"))
    if not estados:
        return None, "nenhuma pesquisa em research/<slug>/state.json; rode /product-research-agent:research-product antes"
    citados = [e for e in estados if re.search(rf"(?<![\w-]){re.escape(e.parent.name)}(?![\w-])", texto)]
    if len(citados) == 1:
        return citados[0], ""
    if len(estados) == 1:
        return estados[0], ""
    nomes = ", ".join(e.parent.name for e in estados)
    return None, f"há várias pesquisas ({nomes}); informe o slug: /product-research-agent:build-product <slug>"


def bloquear(evento: dict, motivo: str) -> int:
    mensagem = f"validate-before-build: {motivo}"
    if evento.get("hook_event_name") == "UserPromptSubmit":
        json.dump({"decision": "block", "reason": mensagem}, sys.stdout)
    else:
        json.dump({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                          "permissionDecisionReason": mensagem}}, sys.stdout)
    return 0


def avaliar(evento: dict, texto: str) -> int:
    estado_path, erro = escolher_estado(Path(str(evento.get("cwd") or ".")), texto)
    if estado_path is None:
        return bloquear(evento, erro)
    try:
        estado = json.loads(estado_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        return bloquear(evento, f"{estado_path} ilegível: {e}")
    falhas = rv.checar_portao("build", estado)
    if falhas:
        return bloquear(evento, f"{estado_path.parent.name}: " + "; ".join(falhas[:8]))
    return 0


def main() -> int:
    try:
        evento = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        return 0
    if not isinstance(evento, dict):
        return 0
    texto = texto_do_evento(evento)
    if texto is None:
        return 0
    try:
        return avaliar(evento, texto)
    except Exception as e:  # fail-closed: erro inesperado nunca libera o build
        return bloquear(evento, f"erro ao checar o portão ({type(e).__name__}: {e})")


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Validador do plugin (só biblioteca padrão).

- valida research/<slug>/state.json contra schemas/research-record.schema.json
  (subconjunto de JSON Schema: type, required, properties, items, enum,
  pattern, minimum, maximum);
- confere marcadores de evidência nos .md de research/;
- confere portões (gates) entre etapas.

Uso:
  research_validator.py state <state.json>
  research_validator.py evidence <arquivo.md>
  research_validator.py gate <prd|backlog|build> <state.json>
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

RAIZ_PLUGIN = Path(__file__).resolve().parents[2]
SCHEMA = RAIZ_PLUGIN / "schemas" / "research-record.schema.json"

TIPOS = {
    "object": dict,
    "array": list,
    "string": str,
    "boolean": bool,
    "integer": int,
    "number": (int, float),
}


# ---------- schema ----------

def _tipo_ok(valor, tipo: str) -> bool:
    if tipo in ("integer", "number") and isinstance(valor, bool):
        return False
    return isinstance(valor, TIPOS[tipo])


def validar_schema(valor, schema: dict, caminho: str = "$") -> list[str]:
    erros: list[str] = []
    tipo = schema.get("type")
    if tipo and not _tipo_ok(valor, tipo):
        return [f"{caminho}: esperado {tipo}, veio {type(valor).__name__}"]
    if "enum" in schema and valor not in schema["enum"]:
        erros.append(f"{caminho}: '{valor}' fora de {schema['enum']}")
    if isinstance(valor, str) and "pattern" in schema and not re.search(schema["pattern"], valor):
        erros.append(f"{caminho}: '{valor}' não casa com {schema['pattern']}")
    if isinstance(valor, (int, float)) and not isinstance(valor, bool):
        if "minimum" in schema and valor < schema["minimum"]:
            erros.append(f"{caminho}: {valor} < {schema['minimum']}")
        if "maximum" in schema and valor > schema["maximum"]:
            erros.append(f"{caminho}: {valor} > {schema['maximum']}")
    if isinstance(valor, dict):
        for chave in schema.get("required", []):
            if chave not in valor:
                erros.append(f"{caminho}: falta '{chave}'")
        for chave, sub in schema.get("properties", {}).items():
            if chave in valor:
                erros.extend(validar_schema(valor[chave], sub, f"{caminho}.{chave}"))
    if isinstance(valor, list) and "items" in schema:
        for i, item in enumerate(valor):
            erros.extend(validar_schema(item, schema["items"], f"{caminho}[{i}]"))
    return erros


def carregar_schema() -> dict:
    return json.loads(SCHEMA.read_text(encoding="utf-8"))


def validar_estado(estado: dict) -> list[str]:
    erros = validar_schema(estado, carregar_schema())
    # Regras que o schema não expressa.
    if estado.get("prd_approved") and not estado.get("scope_approved"):
        erros.append("$.prd_approved: PRD aprovado exige scope_approved=true")
    return erros


# ---------- evidência ----------

FATO = re.compile(r"\[fato\]", re.I)
URL = re.compile(r"https?://\S+")
DATA = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")
REF_FONTE = re.compile(r"\[S(\d+)\]")
CERCA = re.compile(r"^\s*(```|~~~)")


def fontes_registradas(sources_md: Path) -> dict[str, str]:
    """Mapa S# -> linha, só para entradas com URL e data de acesso."""
    validas: dict[str, str] = {}
    if not sources_md.is_file():
        return validas
    for linha in sources_md.read_text(encoding="utf-8", errors="replace").splitlines():
        m = re.match(r"\s*[-*]?\s*\[S(\d+)\]", linha)
        if m and URL.search(linha) and DATA.search(linha):
            validas[m.group(1)] = linha
    return validas


def _trechos(linha: str) -> list[str]:
    """Linha de tabela é checada célula a célula; o resto, inteira."""
    if linha.lstrip().startswith("|"):
        return [c for c in linha.strip().strip("|").split("|")]
    return [linha]


def _motivo(trecho: str, fontes: dict[str, str]) -> str | None:
    sem_urls = URL.sub(" ", trecho)  # data dentro da URL não é data de acesso
    if URL.search(trecho) and DATA.search(sem_urls):
        return None
    refs = REF_FONTE.findall(trecho)
    if refs:
        faltando = [r for r in refs if r not in fontes]
        if not faltando:
            return None
        return f"[S{', S'.join(faltando)}] sem URL e data em sources.md"
    if URL.search(trecho):
        return "URL sem data de acesso (AAAA-MM-DD)"
    return "sem fonte"


def problemas_de_evidencia(texto: str, fontes: dict[str, str]) -> list[tuple[int, str, str]]:
    """Trechos [fato] sem (URL + data de acesso) e sem [S#] válido em sources.md."""
    problemas = []
    dentro = False
    for n, linha in enumerate(texto.splitlines(), start=1):
        if CERCA.match(linha):
            dentro = not dentro
            continue
        if dentro or not FATO.search(linha):
            continue
        for trecho in _trechos(linha):
            if FATO.search(trecho):
                motivo = _motivo(trecho, fontes)
                if motivo:
                    problemas.append((n, motivo, trecho.strip()))
    return problemas


# ---------- portões ----------

def checar_portao(portao: str, estado: object) -> list[str]:
    """Portões estritos: estado fora do schema ou aprovação diferente de true bloqueia."""
    if not isinstance(estado, dict):
        return ["state.json não é um objeto JSON"]
    erros = [f"state.json fora do schema: {e}" for e in validar_estado(estado)]
    if erros:
        return erros
    alvo = estado["target_opportunity"]
    if portao in ("prd", "backlog", "build"):
        if not estado["outcome"].get("statement"):
            erros.append("falta outcome (define-outcome)")
        if not alvo.get("id") or not alvo.get("statement"):
            erros.append("falta oportunidade-alvo (select-opportunity)")
        if not estado["assumptions"]:
            erros.append("faltam premissas mapeadas (map-assumptions)")
        if not estado["requirements"]:
            erros.append("faltam requisitos (capture-requirements)")
    if portao in ("backlog", "build") and estado["scope_approved"] is not True:
        erros.append("escopo do MVP não aprovado (scope_approved != true)")
    if portao == "build" and estado["prd_approved"] is not True:
        erros.append("PRD não aprovado (prd_approved != true)")
    return erros


# ---------- CLI ----------

def main(argv: list[str]) -> int:
    if len(argv) < 3:
        print(__doc__, file=sys.stderr)
        return 64
    comando = argv[1]
    if comando == "state":
        caminho = Path(argv[2])
        try:
            estado = json.loads(caminho.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as e:
            print(f"{caminho}: JSON inválido: {e}", file=sys.stderr)
            return 1
        erros = validar_estado(estado)
    elif comando == "evidence":
        caminho = Path(argv[2])
        fontes = fontes_registradas(caminho.parent / "sources.md")
        erros = [f"linha {n}: {m}: {t[:140]}" for n, m, t in
                 problemas_de_evidencia(caminho.read_text(encoding="utf-8"), fontes)]
    elif comando == "gate" and len(argv) == 4:
        try:
            estado = json.loads(Path(argv[3]).read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as e:
            print(f"{argv[3]}: ilegível: {e}", file=sys.stderr)
            return 1
        erros = checar_portao(argv[2], estado)
    else:
        print(__doc__, file=sys.stderr)
        return 64
    for e in erros:
        print(e, file=sys.stderr)
    return 1 if erros else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

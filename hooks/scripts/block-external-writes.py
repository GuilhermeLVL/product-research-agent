#!/usr/bin/env python3
"""PreToolUse (Bash|Read|Grep|Glob|mcp__.*) com pesquisa ativa no projeto.

Pesquisa ativa = existe research/<slug>/state.json na raiz do projeto
($CLAUDE_PROJECT_DIR) ou no cwd do evento ou em algum diretório acima dele.
Fora disso o hook não interfere (o plugin fica habilitado em todos os projetos).

- deny: ler segredos (.env, chaves, credenciais) e apagar em massa (rm -rf,
        find -delete, git clean -f).
- ask:  escrita externa (gh mutante, git push, curl/wget enviando dados,
        MCP de escrita) e instalação de dependências.

Filtro por regex no Bash é uma segunda camada e é contornável; a primeira
camada são as regras de permissão (docs/SECURITY.md).
"""
from __future__ import annotations

import fnmatch
import json
import os
import re
import sys
from pathlib import Path

# ---------- segredos ----------

EXEMPLO = re.compile(r"\.env\.(example|sample|template|dist)\b")
SEGREDO = re.compile(
    r"(^|[/\s=])("
    r"\.env([.\w*?\[\]-]*)"           # .env, .env.local, .env*, .env.production
    r"|\.envrc|\.netrc|\.npmrc|\.pypirc|\.git-credentials"
    r"|[\w.*-]*\.(pem|key|p12|pfx)"
    r"|id_(rsa|ed25519|ecdsa|dsa)[\w.]*"
    r"|\.aws/credentials|\.ssh/[\w.*-]+"
    r"|(credentials|secrets?|service[-_]account)[\w.*-]*\.(json|ya?ml|env|txt)"
    r"|keys\.env|\.secrets[\w.*-]*"
    r")($|[\s;|&>)])",
    re.I,
)
# .e*v, .en?, .e[n]v… (globs que podem casar com .env)
GLOB_ENV = re.compile(r"(^|[/\s=])\.e[\w]*[*?\[][\w*?\[\]]*($|[\s;|&>)])")


def normalizar(texto: str) -> str:
    """Remove aspas e barras de escape: cat '.en'v -> cat .env."""
    return re.sub(r"[\\'\"]", "", texto)


def le_segredo(texto: str) -> bool:
    limpo = EXEMPLO.sub("", normalizar(texto))
    return bool(SEGREDO.search(limpo) or GLOB_ENV.search(limpo))


# Nomes representativos de segredos (fixos e por extensão/prefixo), usados para
# testar se um glob pode alcançar um segredo.
NOMES_SECRETOS = [
    ".env", ".env.local", ".env.development", ".env.production", ".env.test", ".envrc", ".netrc", ".npmrc",
    ".pypirc", ".git-credentials", ".secrets", ".secrets.json", "id_rsa", "id_ed25519", "id_ecdsa", "id_dsa",
    "credentials", "credentials.json", "credentials.yml", "secrets.json", "secrets.yaml", "secret.json",
    "service-account.json", "service_account.json", "keys.env", "server.key", "server.pem", "privkey.pem",
    "x.key", "x.pem", "chave.key", "chave.pem", "cert.p12", "cert.pfx", "x.p12", "x.pfx",
    ".ssh/id_rsa", ".aws/credentials",
]
CURINGA_PURO = re.compile(r"^[*/]+$")  # "*", "**", "**/*": ficam a cargo das regras de permissão


def valores(v: object) -> list[str]:
    """Achata listas/tuplas: cada caminho é checado sozinho."""
    if isinstance(v, (list, tuple)):
        return [s for item in v for s in valores(item)]
    return [str(v)] if v not in (None, "") else []


def caminho_secreto(caminho: str) -> bool:
    return le_segredo(caminho) or le_segredo(Path(caminho).name)


def expandir_chaves(padrao: str, limite: int = 256) -> list[str] | None:
    """Expande {a,b} (inclusive aninhado). None = não dá para avaliar com segurança."""
    resultado, pendentes = [], [padrao]
    while pendentes:
        atual = pendentes.pop()
        inicio = atual.find("{")
        if inicio == -1:
            if "}" in atual:
                return None
            resultado.append(atual)
            if len(resultado) > limite:
                return None
            continue
        nivel, fim, cortes = 0, -1, []
        for i in range(inicio, len(atual)):
            c = atual[i]
            if c == "{":
                nivel += 1
            elif c == "}":
                nivel -= 1
                if nivel == 0:
                    fim = i
                    break
            elif c == "," and nivel == 1:
                cortes.append(i)
        if fim == -1:
            return None
        bordas = [inicio, *cortes, fim]
        opcoes = [atual[bordas[k] + 1:bordas[k + 1]] for k in range(len(bordas) - 1)]
        pendentes.extend(atual[:inicio] + o + atual[fim + 1:] for o in opcoes)
        if len(pendentes) + len(resultado) > limite:
            return None
    return resultado


def pecas_de_topo(texto: str) -> list[str]:
    """Quebra em espaços e em vírgulas fora de chaves: cada pedaço é um glob."""
    pecas, atual, nivel = [], "", 0
    for c in texto:
        if c == "{":
            nivel += 1
        elif c == "}":
            nivel = max(0, nivel - 1)
        if nivel == 0 and (c == "," or c.isspace()):
            pecas.append(atual)
            atual = ""
            continue
        atual += c
    pecas.append(atual)
    return [x for x in pecas if x.strip()]


def glob_secreto(padrao: str) -> bool:
    """Um glob é secreto se alguma expansão casa com um nome secreto representativo
    (por nome, por extensão ou pelas duas últimas partes do caminho). Fail-closed:
    glob que não dá para avaliar é tratado como secreto."""
    texto = normalizar(padrao).lower().replace("[^", "[!")
    # Fail-closed: classe de caracteres dentro de chaves, ou com vírgula/espaço, é ambígua entre parsers.
    if re.search(r"\{[^}]*[\[\]]", texto) or re.search(r"\[[^\]]*[,\s]", texto):
        return True
    expansoes: list[str] = []
    # O glob inteiro é sempre avaliado; os pedaços só podem acrescentar bloqueios.
    for peca in [texto, *pecas_de_topo(texto)]:
        expandidas = expandir_chaves(peca)
        if expandidas is None:
            return True
        expansoes.extend(expandidas)
    for parte in expansoes:
        parte = parte.strip()
        if not parte or CURINGA_PURO.match(parte) or EXEMPLO.search(parte):
            continue
        base = parte.rsplit("/", 1)[-1]
        cauda = "/".join(parte.split("/")[-2:])
        for nome in NOMES_SECRETOS:
            if fnmatch.fnmatchcase(nome.rsplit("/", 1)[-1], base) or ("/" in nome and fnmatch.fnmatchcase(nome, cauda)):
                return True
    return False


# ---------- Bash ----------

def _rm_recursivo_forcado(cmd: str) -> bool:
    for segmento in re.split(r"[;&|]+|\$\(|`", cmd):
        if not re.search(r"(^|\s)(sudo\s+)?rm\s", segmento + " "):
            continue
        flags = re.findall(r"\s(-{1,2}[\w-]+)", segmento)
        curtas = "".join(f[1:] for f in flags if not f.startswith("--"))
        recursivo = re.search(r"[rR]", curtas) or "--recursive" in flags
        forcado = "f" in curtas or "--force" in flags
        if recursivo and forcado:
            return True
    return False


APAGAR_EM_MASSA = [
    re.compile(r"\bfind\b.*\s-delete\b"),
    re.compile(r"\bgit(\s+-\S+(\s+[^-\s]\S*)?)*\s+clean\b.*\s-\w*f"),
]

GLOBAIS_GIT = r"(\s+(-C|-c)\s+\S+|\s+--?[\w-]+(=\S+)?)*"
GLOBAIS_GH = r"(\s+(-R|--repo)(\s+|=)\S+)*"
VERBOS_GH = (
    r"create|edit|close|reopen|comment|merge|delete|fork|review|run|rerun|cancel|set|transfer|archive|unarchive"
    r"|upload|ready|lock|unlock|pin|unpin|sync|enable|disable|rename|develop|add|remove"
)
BASH_ASK = [
    (re.compile(rf"\bgh{GLOBAIS_GH}\s+(issue|pr|repo|release|gist|label|project|secret|variable|workflow|run|cache|ruleset)"
                rf"{GLOBAIS_GH}\s+({VERBOS_GH})\b"), "gh escreve no GitHub"),
    (re.compile(r"\bgh\s+api\b.*(\s(-X|--method)(\s*|=)\s*(POST|PUT|PATCH|DELETE)\b)", re.I), "gh api com método de escrita"),
    (re.compile(r"\bgh\s+api\b.*\s(-[fF]\S*|--field\S*|--raw-field\S*|--input\S*)"), "gh api com corpo (vira POST)"),
    (re.compile(rf"\bgit{GLOBAIS_GIT}\s+push\b"), "git push"),
    (re.compile(r"\bcurl\b.*(\s(-X|--request)(\s*|=)\s*(POST|PUT|PATCH|DELETE)\b"
                r"|\s(-d\S*|--data\S*|--json\S*|-F\S*|--form\S*|-T\S*|--upload-file\S*))", re.I), "curl enviando dados"),
    (re.compile(r"\bwget\b.*\s--(post-data|post-file|method|body-data|body-file)\b"), "wget enviando dados"),
    (re.compile(r"\b(npm|pnpm|yarn|bun)\s+(install|add|i|ci)\b|\bpip3?\s+install\b|\buv\s+(add|pip\s+install|tool\s+install)\b"
                r"|\b(brew|cargo|gem|go)\s+install\b|\bnpx\s+(-y|--yes)\b"), "instalação de dependência"),
]

# ---------- MCP ----------

MCP_ESCRITA = re.compile(
    r"(create|update|delete|remove|send|post|publish|write|edit|share|comment|merge|upload|trash|move|rename|push|fork|^add|^set)",
    re.I,
)
MCP_SO_LEITURA = re.compile(r"^(read|search|get|list|fetch|query|resolve|find|lookup|view|describe)([A-Z_-]|$)", re.I)
MCP_LIVRE = re.compile(r"^mcp__plugin_product-research-agent_memory__")  # memória local do próprio plugin


# ---------- decisão ----------

def raiz_com_pesquisa(cwd: str) -> Path | None:
    candidatos = []
    if os.environ.get("CLAUDE_PROJECT_DIR"):
        candidatos.append(Path(os.environ["CLAUDE_PROJECT_DIR"]))
    atual = Path(cwd or ".").resolve()
    candidatos.extend([atual, *atual.parents])
    for c in candidatos:
        if any(c.glob("research/*/state.json")):
            return c
    return None


def decidir(ferramenta: str, entrada: dict) -> tuple[str, str] | None:
    if ferramenta in ("Read", "Grep", "Glob"):
        caminhos = valores(entrada.get("file_path")) + valores(entrada.get("path"))
        globs = valores(entrada.get("glob")) + (valores(entrada.get("pattern")) if ferramenta == "Glob" else [])
        if any(caminho_secreto(c) for c in caminhos) or any(glob_secreto(g) or caminho_secreto(g) for g in globs):
            return "deny", "leitura de segredo (.env, chave ou credencial) bloqueada durante a pesquisa"
        return None
    if ferramenta == "Bash":
        cmd = str(entrada.get("command", ""))
        if _rm_recursivo_forcado(cmd) or any(p.search(cmd) for p in APAGAR_EM_MASSA):
            return "deny", "apagar em massa (rm -rf, find -delete, git clean -f) bloqueado durante a pesquisa"
        if le_segredo(cmd):
            return "deny", "comando que toca segredo (.env, chave ou credencial) bloqueado durante a pesquisa"
        for padrao, motivo in BASH_ASK:
            if padrao.search(cmd):
                return "ask", motivo
        return None
    if ferramenta.startswith("mcp__"):
        acao = ferramenta.split("__")[-1]
        caminhos = [c for k, v in entrada.items()
                    if k in ("path", "paths", "file_path", "source", "destination", "uri") for c in valores(v)]
        if any(caminho_secreto(c) for c in caminhos):
            return "deny", "acesso a segredo (.env, chave ou credencial) via MCP bloqueado durante a pesquisa"
        if MCP_LIVRE.match(ferramenta) or MCP_SO_LEITURA.match(acao):
            return None
        if MCP_ESCRITA.search(acao):
            return "ask", f"ferramenta MCP que escreve ({acao})"
    return None


def main() -> int:
    try:
        evento = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        return 0
    if not isinstance(evento, dict):
        return 0
    entrada = evento.get("tool_input")
    if not isinstance(entrada, dict):
        entrada = {}
    if raiz_com_pesquisa(str(evento.get("cwd") or ".")) is None:
        return 0
    resultado = decidir(str(evento.get("tool_name", "")), entrada)
    if not resultado:
        return 0
    decisao, motivo = resultado
    json.dump(
        {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": decisao,
                                "permissionDecisionReason": f"product-research-agent: {motivo}."}},
        sys.stdout,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())

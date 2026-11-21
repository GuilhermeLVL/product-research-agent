"""Hooks e validador: rodam os scripts como o Claude Code roda (JSON no stdin)."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SCRIPTS = RAIZ / "hooks" / "scripts"
sys.path.insert(0, str(SCRIPTS))
import research_validator as rv  # noqa: E402  # pyright: ignore[reportMissingImports]

HOJE = "2026-11-20"


def estado_minimo(**extra) -> dict:
    base = {
        "project": "app-x",
        "created_at": HOJE,
        "stage": "define-outcome",
        "outcome": {"statement": "", "metric": "", "constraints": []},
        "target_opportunity": {"id": "", "statement": "", "evidence": []},
        "assumptions": [],
        "references": [],
        "requirements": [],
        "decisions": [],
        "open_questions": [],
        "scope_approved": False,
        "prd_approved": False,
    }
    base.update(extra)
    return base


def pronto_para_prd() -> dict:
    return estado_minimo(
        outcome={"statement": "casais reduzem brigas", "metric": "x", "constraints": []},
        target_opportunity={"id": "OPP-001", "statement": "x", "evidence": []},
        assumptions=[{"id": "A-001", "type": "value", "risk": "high", "test": "E-001"}],
        requirements=[{"id": "REQ-001", "type": "functional", "statement": "x", "priority": "must",
                       "acceptance_criteria": ["c"], "source": "OPP-001"}],
    )


def rodar(script: str, evento: dict) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPTS / script)],
        input=json.dumps(evento), capture_output=True, text=True, timeout=10,
    )


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.cwd = Path(self.tmp.name)
        self.pasta = self.cwd / "research" / "app-x"

    def tearDown(self):
        self.tmp.cleanup()

    def criar_pesquisa(self, **estado):
        self.pasta.mkdir(parents=True, exist_ok=True)
        (self.pasta / "state.json").write_text(json.dumps(estado_minimo(**estado)), encoding="utf-8")


class Validador(unittest.TestCase):
    def test_estado_minimo_valido(self):
        self.assertEqual(rv.validar_estado(estado_minimo()), [])

    def test_enum_tipo_e_required(self):
        ruim = estado_minimo(stage="inventado", prd_approved="sim")
        del ruim["decisions"]
        erros = "\n".join(rv.validar_estado(ruim))
        self.assertIn("stage", erros)
        self.assertIn("prd_approved", erros)
        self.assertIn("decisions", erros)

    def test_referencia_exige_url_e_data(self):
        ref = {"name": "x", "type": "saas", "url": "ftp://x", "accessed": "ontem", "license": "?",
               "score": 120, "recommendation": "inspire", "reuse": [], "risks": []}
        erros = "\n".join(rv.validar_estado(estado_minimo(references=[ref])))
        for campo in ("url", "accessed", "score"):
            self.assertIn(campo, erros)

    def test_prd_aprovado_exige_escopo(self):
        self.assertTrue(rv.validar_estado(estado_minimo(prd_approved=True)))

    def test_portoes(self):
        base = pronto_para_prd()
        self.assertTrue(rv.checar_portao("prd", estado_minimo()))
        self.assertEqual(rv.checar_portao("prd", base), [])
        self.assertTrue(rv.checar_portao("prd", {**base, "requirements": []}))
        self.assertTrue(rv.checar_portao("backlog", base))
        self.assertEqual(rv.checar_portao("build", {**base, "scope_approved": True, "prd_approved": True}), [])

    def test_portao_estrito_com_estado_malformado(self):
        base = pronto_para_prd()
        self.assertTrue(rv.checar_portao("build", {**base, "scope_approved": "yes", "prd_approved": "yes"}))
        self.assertTrue(rv.checar_portao("build", {**base, "target_opportunity": "x"}))
        self.assertTrue(rv.checar_portao("build", ["nao", "objeto"]))
        self.assertTrue(rv.checar_portao("build", {**base, "target_opportunity": {"id": "X1", "statement": "s", "evidence": []}}))

    def test_evidencia(self):
        fontes = {"1": "[S1] x https://a.com 2026-11-20"}
        texto = "\n".join([
            "- [fato] ok inline https://a.com acessado 2026-11-20",
            "- [fato] ok via fonte [S1]",
            "- [fato] fonte não registrada [S9]",
            "- [fato] url sem data https://a.com",
            "- [fato] nada",
            "- [inferência] livre",
            "```", "- [fato] template", "```",
        ])
        motivos = [m for _, m, _ in rv.problemas_de_evidencia(texto, fontes)]
        self.assertEqual(len(motivos), 3)
        self.assertIn("S9", motivos[0])
        self.assertIn("sem data", motivos[1])
        self.assertEqual(motivos[2], "sem fonte")

    def test_evidencia_por_celula_e_data_na_url(self):
        tabela = "| Preço | [fato] R$ 10 [S1] | [fato] R$ 20 |"
        self.assertEqual(len(rv.problemas_de_evidencia(tabela, {"1": "x"})), 1)
        self.assertEqual(rv.problemas_de_evidencia("- [fato] x https://b.com/2024-01-01/post", {})[0][1],
                         "URL sem data de acesso (AAAA-MM-DD)")

    def test_fonte_interna_repo(self):
        with tempfile.TemporaryDirectory() as d:
            s = Path(d) / "sources.md"
            s.write_text("- [S1] Roteador — repo:src/gateway/sttRouter.ts:529 — 2026-11-20 — código\n"
                         "- [S2] Sem data — repo:src/x.ts\n- [S3] Data só na URL — https://x.com/2026-01-01/p\n", encoding="utf-8")
            self.assertEqual(set(rv.fontes_registradas(s)), {"1"})

    def test_sources_sem_data_nao_vale(self):
        with tempfile.TemporaryDirectory() as d:
            s = Path(d) / "sources.md"
            s.write_text("- [S1] A — https://a.com — 2026-11-20\n- [S2] B — https://b.com\n", encoding="utf-8")
            self.assertEqual(set(rv.fontes_registradas(s)), {"1"})


class RequireEvidence(Base):
    def evento(self, nome: str, texto: str) -> dict:
        self.pasta.mkdir(parents=True, exist_ok=True)
        arquivo = self.pasta / nome
        arquivo.parent.mkdir(parents=True, exist_ok=True)
        arquivo.write_text(texto, encoding="utf-8")
        return {"tool_name": "Write", "tool_input": {"file_path": str(arquivo)}, "cwd": str(self.cwd)}

    def test_fato_sem_fonte_falha(self):
        r = rodar("require-evidence.py", self.evento("09-competitors.md", "- [fato] custa R$ 19\n"))
        self.assertEqual(r.returncode, 2)
        self.assertIn("linha 1", r.stderr)

    def test_fato_com_fonte_passa(self):
        (self.pasta).mkdir(parents=True, exist_ok=True)
        (self.pasta / "sources.md").write_text("- [S1] Preços — https://x.com/p — 2026-11-20\n", encoding="utf-8")
        r = rodar("require-evidence.py", self.evento("09-competitors.md", "- [fato] custa R$ 19 [S1]\n"))
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_subpasta_open_source_usa_sources_da_pesquisa(self):
        self.pasta.mkdir(parents=True, exist_ok=True)
        (self.pasta / "sources.md").write_text("- [S2] Repo — https://github.com/o/r — 2026-11-20\n", encoding="utf-8")
        r = rodar("require-evidence.py", self.evento("10-open-source/o-r.md", "- [fato] licença MIT [S2]\n"))
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_state_fora_do_schema_falha(self):
        r = rodar("require-evidence.py", self.evento("state.json", json.dumps({"project": "app-x"})))
        self.assertEqual(r.returncode, 2)
        self.assertIn("fora do schema", r.stderr)

    def test_state_json_fora_de_research_slug_ignora(self):
        cfg = self.cwd / "research" / "proj" / "config"
        cfg.mkdir(parents=True)
        (cfg / "state.json").write_text("{}", encoding="utf-8")
        evento = {"tool_name": "Write", "tool_input": {"file_path": str(cfg / "state.json")}, "cwd": str(self.cwd)}
        self.assertEqual(rodar("require-evidence.py", evento).returncode, 0)
        outro = self.cwd / "outro"
        outro.mkdir()
        (outro / "state.json").write_text("{}", encoding="utf-8")
        evento = {"tool_name": "Write", "tool_input": {"file_path": str(outro / "state.json")}, "cwd": str(outro)}
        self.assertEqual(rodar("require-evidence.py", evento).returncode, 0)

    def test_entrada_inesperada_nao_quebra(self):
        for evento in ([1], {"tool_input": "texto"}, {"tool_input": {"file_path": 3}}):
            with self.subTest(evento=evento):
                self.assertEqual(rodar("require-evidence.py", evento).returncode, 0)  # type: ignore[arg-type]

    def test_fora_de_research_ignora(self):
        f = self.cwd / "notas.md"
        f.write_text("[fato] solto\n", encoding="utf-8")
        r = rodar("require-evidence.py", {"tool_name": "Write", "tool_input": {"file_path": str(f)}, "cwd": str(self.cwd)})
        self.assertEqual(r.returncode, 0)


class BlockExternalWrites(Base):
    def decisao(self, tool: str, entrada: dict):
        r = rodar("block-external-writes.py", {"tool_name": tool, "tool_input": entrada, "cwd": str(self.cwd)})
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout)["hookSpecificOutput"]["permissionDecision"] if r.stdout.strip() else None

    def test_sem_pesquisa_ativa_nao_interfere(self):
        self.assertIsNone(self.decisao("Bash", {"command": "git push"}))
        self.assertIsNone(self.decisao("Read", {"file_path": "/x/.env"}))

    def test_ask_para_escrita_externa_e_instalacao(self):
        self.criar_pesquisa()
        for cmd in ["gh issue create -t x", "gh pr create -f", "git push origin main",
                    "gh api repos/o/r/issues -X POST", "gh api repos/o/r/issues -f title=x",
                    "curl -X POST https://x.com", "curl -d a=1 https://x.com",
                    "pnpm add lodash", "pip install requests", "npx -y pacote"]:
            with self.subTest(cmd=cmd):
                self.assertEqual(self.decisao("Bash", {"command": cmd}), "ask")

    def test_deny_segredos_e_rm_rf(self):
        self.criar_pesquisa()
        self.assertEqual(self.decisao("Read", {"file_path": "/p/.env"}), "deny")
        self.assertEqual(self.decisao("Read", {"file_path": "/p/.env.production"}), "deny")
        self.assertEqual(self.decisao("Read", {"file_path": "/home/u/.ssh/id_ed25519"}), "deny")
        self.assertEqual(self.decisao("Bash", {"command": "cat .env | head"}), "deny")
        self.assertEqual(self.decisao("Bash", {"command": "rm -rf research"}), "deny")
        self.assertEqual(self.decisao("Bash", {"command": "rm -fr /tmp/x"}), "deny")
        self.assertEqual(self.decisao("mcp__plugin_x_filesystem__read_text_file", {"path": "/p/.env"}), "deny")

    def test_bypasses_apontados_na_revisao(self):
        self.criar_pesquisa()
        negar = ["cat .env.example .env", "rm -Rf x", "rm -rfv x", "rm -r --force x", "find . -name x -delete",
                 "git clean -fdx", "cat .e*v", "cat .env*", "cat '.en'v", "cat ~/.aws/credentials",
                 "cat secrets.json", "cat service-account.json", "sudo rm -fr /x"]
        for cmd in negar:
            with self.subTest(cmd=cmd):
                self.assertEqual(self.decisao("Bash", {"command": cmd}), "deny")
        perguntar = ["git -C . push", "git -c a=b push origin", "gh -R a/b pr create", "gh pr -R a/b create",
                     "gh api --method=POST repos/o/r/issues", "gh api repos/o/r/issues --field=title=x",
                     "gh api repos/o/r -ftitle=x", "gh api x --input=body.json", "gh release upload v1 a.zip",
                     "gh pr ready 3", "gh run rerun 9", "curl -dx https://x", "curl --json '{}' https://x",
                     "wget --post-data=a https://x", "npm ci", "cargo install ripgrep"]
        for cmd in perguntar:
            with self.subTest(cmd=cmd):
                self.assertEqual(self.decisao("Bash", {"command": cmd}), "ask")
        self.assertEqual(self.decisao("Grep", {"pattern": "KEY", "glob": ".env*"}), "deny")

    def test_revisao_de_seguranca_listas_e_globs(self):
        self.criar_pesquisa()
        self.assertEqual(self.decisao("mcp__x_filesystem__read_multiple_files", {"paths": ["/p/README.md", "/p/.env"]}), "deny")
        self.assertEqual(self.decisao("mcp__x_filesystem__read_text_file", {"path": ["/p/.env"]}), "deny")
        for g in [".e*", "**/.env*", ".en?", "{README.md,.env}", "id_*", "cred*", "**/secrets.*", "*.pem", "*.KEY",
                  "**/*.p12", "*.json", ".[e]nv", "*/credentials", "**/.aws/*", ".{e,x}nv", "{a,.{e,x}nv}",
                  ".[^x]nv", "server.*", "privkey.*", "*.{pem,txt}", "{abc", "a}b", "{.e[n,x]v}", "*.{k[e,x]y}",
                  "*.md,.env", "*.md .env", "*.ts,*.pem", ".e[n,x]v", "*.p[e,x]m", ".e[n x]v"]:
            with self.subTest(glob=g):
                self.assertEqual(self.decisao("Grep", {"pattern": "KEY", "glob": g}), "deny")
        for g in ["*", "**", "**/*.md", "src/**/*.ts", ".env.example", "*.py", "{*.md,*.ts}", "src/{a,b}/*.ts"]:
            with self.subTest(glob=g):
                self.assertIsNone(self.decisao("Grep", {"pattern": "KEY", "glob": g}))
        self.assertEqual(self.decisao("Glob", {"pattern": "**/.env*"}), "deny")
        self.assertIsNone(self.decisao("Glob", {"pattern": "**/*.md"}))

    def test_cd_para_subpasta_nao_desliga(self):
        self.criar_pesquisa()
        r = rodar("block-external-writes.py", {"tool_name": "Bash", "tool_input": {"command": "cat ../../.env"},
                                               "cwd": str(self.pasta)})
        self.assertIn('"deny"', r.stdout)

    def test_entrada_inesperada_nao_quebra(self):
        self.criar_pesquisa()
        for evento in ([1], {"tool_name": "Bash", "tool_input": "git push", "cwd": str(self.cwd)}):
            with self.subTest(evento=evento):
                self.assertEqual(rodar("block-external-writes.py", evento).returncode, 0)  # type: ignore[arg-type]

    def test_leitura_passa(self):
        self.criar_pesquisa()
        for cmd in ["gh search repos finance --limit 5", "gh api repos/o/r", "gh issue list",
                    "curl -s https://x.com", "git log --oneline", "rm research/app-x/rascunho.md"]:
            with self.subTest(cmd=cmd):
                self.assertIsNone(self.decisao("Bash", {"command": cmd}))
        self.assertIsNone(self.decisao("Read", {"file_path": "/p/.env.example"}))
        self.assertIsNone(self.decisao("Read", {"file_path": "/p/README.md"}))

    def test_mcp(self):
        self.criar_pesquisa()
        self.assertEqual(self.decisao("mcp__github__create_issue", {}), "ask")
        self.assertEqual(self.decisao("mcp__plugin_x_memory__create_entities", {}), "ask")  # memória de outro plugin
        self.assertIsNone(self.decisao("mcp__github__search_code", {}))
        self.assertIsNone(self.decisao("mcp__plugin_x_fetch__fetch", {}))
        self.assertIsNone(self.decisao("mcp__plugin_product-research-agent_memory__create_entities", {}))
        self.assertIsNone(self.decisao("mcp__x__getUpdates", {}))


class ValidateBeforeBuild(Base):
    def rodar_prompt(self, prompt: str) -> dict:
        r = rodar("validate-before-build.py", {"hook_event_name": "UserPromptSubmit", "prompt": prompt, "cwd": str(self.cwd)})
        return json.loads(r.stdout) if r.stdout.strip() else {}

    def rodar_skill(self, skill: str) -> dict:
        r = rodar("validate-before-build.py", {"hook_event_name": "PreToolUse", "tool_name": "Skill",
                                               "tool_input": {"skill": skill}, "cwd": str(self.cwd)})
        return json.loads(r.stdout) if r.stdout.strip() else {}

    def test_ignora_outros_prompts(self):
        self.assertEqual(self.rodar_prompt("me explique o build-product"), {})
        self.assertEqual(self.rodar_skill("product-research-agent:write-prd"), {})

    def test_bloqueia_sem_pesquisa_e_sem_prd(self):
        self.assertEqual(self.rodar_prompt("/product-research-agent:build-product")["decision"], "block")
        self.criar_pesquisa()
        saida = self.rodar_prompt("/product-research-agent:build-product app-x")
        self.assertEqual(saida["decision"], "block")
        self.assertIn("PRD não aprovado", saida["reason"])
        negado = self.rodar_skill("product-research-agent:build-product")
        self.assertEqual(negado["hookSpecificOutput"]["permissionDecision"], "deny")

    def test_libera_com_prd_aprovado(self):
        self.pasta.mkdir(parents=True)
        (self.pasta / "state.json").write_text(
            json.dumps({**pronto_para_prd(), "scope_approved": True, "prd_approved": True}), encoding="utf-8")
        self.assertEqual(self.rodar_prompt("/product-research-agent:build-product"), {})

    def test_aprovacao_falsa_ou_estado_quebrado_bloqueia(self):
        self.pasta.mkdir(parents=True)
        estado = self.pasta / "state.json"
        estado.write_text(json.dumps({**pronto_para_prd(), "scope_approved": "yes", "prd_approved": "yes"}), encoding="utf-8")
        self.assertEqual(self.rodar_prompt("/product-research-agent:build-product")["decision"], "block")
        estado.write_text(json.dumps({**pronto_para_prd(), "target_opportunity": "x", "prd_approved": True}), encoding="utf-8")
        self.assertEqual(self.rodar_prompt("/product-research-agent:build-product")["decision"], "block")
        estado.write_text("{ quebrado", encoding="utf-8")
        self.assertEqual(self.rodar_prompt("/product-research-agent:build-product")["decision"], "block")

    def test_slug_prefixo_de_outro(self):
        self.criar_pesquisa(project="app-x")
        v2 = self.cwd / "research" / "app-x-v2"
        v2.mkdir(parents=True)
        (v2 / "state.json").write_text(json.dumps(estado_minimo(project="app-x-v2")), encoding="utf-8")
        reason = self.rodar_prompt("/product-research-agent:build-product app-x-v2")["reason"]
        self.assertIn("app-x-v2:", reason)

    def test_varias_pesquisas_exige_slug(self):
        self.criar_pesquisa()
        outra = self.cwd / "research" / "outra"
        outra.mkdir(parents=True)
        (outra / "state.json").write_text(json.dumps(estado_minimo(project="outra")), encoding="utf-8")
        self.assertIn("informe o slug", self.rodar_prompt("/product-research-agent:build-product")["reason"])


if __name__ == "__main__":
    unittest.main()


class ProtectResearch(Base):
    def escrever(self, conteudo: dict) -> dict:
        r = rodar("protect-research.py", {"tool_name": "Write", "cwd": str(self.cwd),
                                          "tool_input": {"file_path": str(self.pasta / "state.json"),
                                                         "content": json.dumps(conteudo)}})
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout) if r.stdout.strip() else {}

    def test_nega_recriar_pesquisa_existente(self):
        self.criar_pesquisa(stage="create-backlog", stages_done=["define-outcome", "discover-users"])
        saida = self.escrever(estado_minimo())
        self.assertEqual(saida["hookSpecificOutput"]["permissionDecision"], "deny")
        self.assertIn("create-backlog", saida["hookSpecificOutput"]["permissionDecisionReason"])
        self.assertIn("define-outcome", saida["hookSpecificOutput"]["permissionDecisionReason"])

    def test_nega_trocar_created_at(self):
        self.criar_pesquisa()
        saida = self.escrever(estado_minimo(created_at="2027-01-01"))
        self.assertEqual(saida["hookSpecificOutput"]["permissionDecision"], "deny")

    def test_permite_avancar_e_criar(self):
        self.assertEqual(self.escrever(estado_minimo()), {})  # ainda não existe
        self.criar_pesquisa(stages_done=["define-outcome"])
        self.assertEqual(self.escrever(estado_minimo(stages_done=["define-outcome", "discover-users"])), {})


class RevalidacaoCompleta(Base):
    def test_mudar_sources_revalida_todos_os_artefatos(self):
        self.criar_pesquisa()
        (self.pasta / "sources.md").write_text("- [S1] A — https://a.com — 2026-11-20\n", encoding="utf-8")
        (self.pasta / "09-competitors.md").write_text("- [fato] x [S1]\n", encoding="utf-8")
        os_ = self.pasta / "10-open-source"
        os_.mkdir()
        (os_ / "o-r.md").write_text("- [fato] licença MIT [S7]\n", encoding="utf-8")
        arq = self.pasta / "_arquivo-antigo"
        arq.mkdir()
        (arq / "velho.md").write_text("- [fato] ignorado\n", encoding="utf-8")
        evento = {"tool_name": "Edit", "cwd": str(self.cwd), "tool_input": {"file_path": str(self.pasta / "sources.md")}}
        r = rodar("require-evidence.py", evento)
        self.assertEqual(r.returncode, 2)
        self.assertIn("10-open-source/o-r.md:1", r.stderr)
        self.assertNotIn("09-competitors", r.stderr)
        self.assertNotIn("velho", r.stderr)


class CliEvidence(Base):
    def test_subpasta_usa_sources_da_pesquisa(self):
        self.criar_pesquisa()
        (self.pasta / "sources.md").write_text("- [S2] R — https://github.com/o/r — 2026-11-20\n", encoding="utf-8")
        sub = self.pasta / "10-open-source"
        sub.mkdir()
        (sub / "o-r.md").write_text("- [fato] MIT [S2]\n", encoding="utf-8")
        r = subprocess.run([sys.executable, str(SCRIPTS / "research_validator.py"), "evidence", str(sub / "o-r.md")],
                           capture_output=True, text=True, timeout=10)
        self.assertEqual(r.returncode, 0, r.stderr)

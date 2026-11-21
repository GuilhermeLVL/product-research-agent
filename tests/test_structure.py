"""Estrutura do plugin: frontmatter, referências a arquivos, JSONs e schema."""
import json
import re
import shutil
import subprocess
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SECOES_SKILL = ["# Objetivo", "# Entradas", "# Passos", "# Saída", "# Critérios de qualidade", "# Proibições"]
REF_PLUGIN = re.compile(r"\$\{CLAUDE_PLUGIN_ROOT\}/([\w./-]+)")
SUBAGENTE = re.compile(r"`(discovery-coach|user-researcher|market-researcher|solution-designer|technical-researcher|architect|qa-analyst|synthesizer|[a-z]+-[a-z-]+)`")


def frontmatter(arquivo: Path) -> tuple[dict, str]:
    texto = arquivo.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", texto, re.S)
    assert m, f"{arquivo}: sem frontmatter"
    campos = {}
    for linha in m.group(1).splitlines():
        if ":" in linha and not linha.startswith(" "):
            chave, valor = linha.split(":", 1)
            campos[chave.strip()] = valor.strip().strip('"')
    return campos, m.group(2)


class Skills(unittest.TestCase):
    def setUp(self):
        self.skills = sorted((RAIZ / "skills").glob("*/SKILL.md"))

    def test_catalogo_completo(self):
        esperadas = {
            "research-product", "define-outcome", "discover-users", "map-opportunities", "select-opportunity",
            "generate-solutions", "map-assumptions", "design-experiments", "discover-references",
            "analyze-competitors", "analyze-open-source", "reuse-resources", "capture-requirements",
            "write-prd", "create-backlog", "design-architecture", "build-product",
        }
        self.assertEqual({s.parent.name for s in self.skills}, esperadas)

    def test_frontmatter_e_secoes(self):
        for s in self.skills:
            with self.subTest(skill=s.parent.name):
                campos, corpo = frontmatter(s)
                self.assertEqual(campos.get("name"), s.parent.name)
                self.assertGreater(len(campos.get("description", "")), 60, "description curta demais")
                self.assertLessEqual(len(campos["description"]), 1024)
                self.assertRegex(campos["description"], r"(?i)\buse\b|\bmodo\b", "description deve dizer quando usar")
                for secao in SECOES_SKILL:
                    self.assertIn(f"\n{secao}", "\n" + corpo, f"falta seção {secao}")

    def test_build_product_so_por_invocacao_explicita(self):
        campos, _ = frontmatter(RAIZ / "skills" / "build-product" / "SKILL.md")
        self.assertEqual(campos.get("disable-model-invocation"), "true")

    def test_referencias_a_arquivos_do_plugin_existem(self):
        for arq in list(self.skills) + sorted((RAIZ / "agents").glob("*.md")):
            for rel in REF_PLUGIN.findall(arq.read_text(encoding="utf-8")):
                with self.subTest(arquivo=arq.name, ref=rel):
                    self.assertTrue((RAIZ / rel).exists(), f"{rel} não existe")

    def test_todo_template_e_usado(self):
        usados = set()
        for s in self.skills:
            usados.update(REF_PLUGIN.findall(s.read_text(encoding="utf-8")))
        for t in (RAIZ / "templates").glob("*.md"):
            with self.subTest(template=t.name):
                self.assertIn(f"templates/{t.name}", usados)


class Agentes(unittest.TestCase):
    def test_frontmatter(self):
        agentes = sorted((RAIZ / "agents").glob("*.md"))
        self.assertEqual(
            {a.stem for a in agentes},
            {"discovery-coach", "user-researcher", "market-researcher", "solution-designer",
             "technical-researcher", "architect", "qa-analyst", "synthesizer"},
        )
        for a in agentes:
            with self.subTest(agente=a.stem):
                campos, _ = frontmatter(a)
                self.assertEqual(campos.get("name"), a.stem)
                self.assertGreater(len(campos.get("description", "")), 60)
                self.assertIn("tools", campos)
                self.assertNotIn("AskUserQuestion", campos["tools"], "subagentes não têm AskUserQuestion")

    def test_subagentes_citados_nas_skills_existem(self):
        existentes = {a.stem for a in (RAIZ / "agents").glob("*.md")}
        for s in (RAIZ / "skills").glob("*/SKILL.md"):
            texto = s.read_text(encoding="utf-8")
            for nome in re.findall(r"subagente `([a-z-]+)`|`([a-z-]+-(?:researcher|analyst|designer|coach))`", texto):
                nome = next(n for n in nome if n)
                with self.subTest(skill=s.parent.name, agente=nome):
                    self.assertIn(nome, existentes)


# Skills de phuryn/pm-skills revisadas (v2.3.0, commit 9af7bfd) — ver docs/INTEGRATIONS.md.
EXTERNAS_REVISADAS = {
    "pm-product-discovery:interview-script", "pm-product-discovery:summarize-interview",
    "pm-product-discovery:opportunity-solution-tree", "pm-product-discovery:brainstorm-ideas-new",
    "pm-product-discovery:brainstorm-ideas-existing", "pm-product-discovery:identify-assumptions-new",
    "pm-product-discovery:identify-assumptions-existing", "pm-product-discovery:prioritize-assumptions",
    "pm-product-discovery:brainstorm-experiments-new", "pm-product-discovery:brainstorm-experiments-existing",
    "pm-market-research:competitor-analysis", "pm-market-research:user-personas",
    "pm-market-research:sentiment-analysis", "pm-execution:create-prd", "pm-execution:user-stories",
    "pm-execution:job-stories", "pm-execution:test-scenarios", "pm-execution:pre-mortem",
    "pm-execution:prioritization-frameworks",
}
EXTERNA = re.compile(r"`(pm-[a-z-]+:[a-z-]+)`")


class Integracao(unittest.TestCase):
    def test_skills_so_citam_externas_revisadas_e_documentadas(self):
        doc = (RAIZ / "docs" / "INTEGRATIONS.md").read_text(encoding="utf-8")
        citadas = set()
        for s in (RAIZ / "skills").glob("*/SKILL.md"):
            citadas.update(EXTERNA.findall(s.read_text(encoding="utf-8")))
        self.assertTrue(citadas, "nenhuma skill cita método externo")
        for nome in citadas:
            with self.subTest(externa=nome):
                self.assertIn(nome, EXTERNAS_REVISADAS, "skill externa não revisada")
                curto = nome.split(":")[1]
                self.assertIn(curto, doc, "skill externa ausente do mapeamento em INTEGRATIONS.md")

    def test_metodo_externo_e_opcional(self):
        for s in (RAIZ / "skills").glob("*/SKILL.md"):
            texto = s.read_text(encoding="utf-8")
            if EXTERNA.search(texto):
                with self.subTest(skill=s.parent.name):
                    self.assertIn("0. **Método externo (obrigatório se instalado):**", texto)
                    self.assertIn("Se não estiver instalada, pule este passo", texto)


class Manifestos(unittest.TestCase):
    def test_jsons_validos(self):
        for rel in [".claude-plugin/plugin.json", ".claude-plugin/marketplace.json", ".mcp.json",
                    "hooks/hooks.json", "schemas/research-record.schema.json"]:
            with self.subTest(arquivo=rel):
                json.loads((RAIZ / rel).read_text(encoding="utf-8"))

    def test_scripts_dos_hooks_existem(self):
        hooks = json.loads((RAIZ / "hooks" / "hooks.json").read_text(encoding="utf-8"))
        comandos = [h["command"] for grupos in hooks["hooks"].values() for g in grupos for h in g["hooks"]]
        for c in comandos:
            m = REF_PLUGIN.search(c)
            with self.subTest(comando=c):
                self.assertIsNotNone(m)
                assert m is not None
                self.assertTrue((RAIZ / m.group(1)).is_file())

    def test_mcp_sem_segredo_literal(self):
        texto = (RAIZ / ".mcp.json").read_text(encoding="utf-8")
        self.assertNotRegex(texto, r"gh[pousr]_[A-Za-z0-9]{20,}|github_pat_")
        self.assertRegex(texto, r"/mcp/readonly", "GitHub MCP deve ser somente leitura")
        mcp = json.loads(texto)
        self.assertEqual(set(mcp["mcpServers"]), {"github", "fetch", "memory", "filesystem"})

    def test_schema_bate_com_o_exemplo_do_blueprint(self):
        schema = json.loads((RAIZ / "schemas" / "research-record.schema.json").read_text(encoding="utf-8"))
        for campo in ["project", "created_at", "stage", "outcome", "target_opportunity", "assumptions",
                      "references", "requirements", "decisions", "open_questions", "prd_approved"]:
            self.assertIn(campo, schema["required"])

    @unittest.skipUnless(shutil.which("claude"), "CLI do Claude Code ausente")
    def test_claude_plugin_validate(self):
        r = subprocess.run(["claude", "plugin", "validate", str(RAIZ)], capture_output=True, text=True, timeout=120)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("Validation passed", r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()

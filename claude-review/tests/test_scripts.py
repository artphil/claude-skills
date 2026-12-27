"""Testes dos scripts da skill. Rodar: python3 -m unittest discover -s ~/.claude/skills/claude-review/tests
Usa um repositório git temporário; não toca em nenhum projeto real."""
import json, pathlib, re, subprocess, sys, tempfile, unittest

SK = pathlib.Path(__file__).resolve().parent.parent
S = SK / "scripts"
sys.path.insert(0, str(S))
import common  # noqa: E402

def sh(*a, cwd=None):
    return subprocess.run(a, cwd=cwd, check=True, capture_output=True, text=True).stdout

def py(script, run, *args, cwd=None):
    return sh(sys.executable, str(S / script), str(run), *args, cwd=cwd)

class Fixture(unittest.TestCase):
    def setUp(self):
        self.tmp = pathlib.Path(tempfile.mkdtemp(prefix="cr-test-"))
        self.repo = self.tmp / "repo"; self.repo.mkdir()
        self.run = self.tmp / "run"
        for d in ("cands", "results", "batches"): (self.run / d).mkdir(parents=True)
        g = lambda *a: sh("git", "-c", "user.email=t@t", "-c", "user.name=t", *a, cwd=self.repo)
        g("init", "-q")
        (self.repo / "src").mkdir(); (self.repo / "test").mkdir()
        (self.repo / "src/Svc.java").write_text("class Svc {\n  int f(int a) {\n    return a;\n  }\n}\n")
        (self.repo / "test/test_hero.gd").write_text("extends GutTest\n")
        (self.repo / "tool.py").write_text("x = 1\n")
        (self.repo / "src/Imp.java").write_text("class Imp {}\n")
        g("add", "."); g("commit", "-q", "-m", "base")
        (self.repo / "src/Svc.java").write_text("import java.util.List;\n\nclass Svc {\n  int f(int a) {\n    return a / 0;\n  }\n}\n")
        (self.repo / "test/test_hero.gd").write_text("extends GutTest\nfunc test_a():\n\tassert_true(true)\n")
        (self.repo / "tool.py").write_text("x = 1\ndef g(v=[]):\n    return v\n")
        (self.repo / "src/Imp.java").write_text("import java.util.Map;\n\nclass Imp {}\n")
        (self.repo / "notes.md").write_text("# n\n")
        py("mkdiff.py", self.run, cwd=self.repo); self.diff = (self.run / "diff.patch").read_text()
        py("prefilter.py", self.run, cwd=self.repo); py("plan.py", self.run, "plan", cwd=self.repo)
        self.plan = json.loads((self.run / "plan.json").read_text())

class PlanTests(Fixture):
    def test_mode_and_filters(self):
        self.assertEqual(self.plan["modo"], "rapido")
        files = json.dumps(self.plan)
        arq = next(v for v in self.plan.values() if isinstance(v, dict) and "src/Svc.java" in v)
        self.assertEqual(arq["notes.md"]["tipo"], "doc")           # doc não é revisado
        self.assertTrue(arq["test/test_hero.gd"]["teste"])         # TEST_PATTERNS de gdscript
        self.assertEqual(arq["test/test_hero.gd"]["linguagem"], "gdscript")

    def test_import_prefiltered(self):
        t = (self.run / "diff.filtrado.patch").read_text()
        self.assertNotIn("import java.util.Map", t)   # hunk só de import adicionado sai
        self.assertIn("import java.util.List", t)     # hunk misto fica
        self.assertIn("a / 0", t)

    def test_forced_mode_prints_params(self):
        out = py("plan.py", self.run, "plan", "--modo", "completo", cwd=self.repo)
        self.assertIn("modo=completo", out); self.assertIn("parametros:", out)

class ConsistencyTests(unittest.TestCase):
    def test_every_language_has_test_pattern_and_file(self):
        idx = (SK / "languages/_index.md").read_text()
        langs = re.findall(r"^\| (\w+) \| [^|]+ \| `languages/(\w+)\.md` \|", idx, re.M)
        plan = (S / "plan.py").read_text()
        for name, f in langs:
            self.assertTrue((SK / "languages" / f"{f}.md").exists(), name)
            self.assertIn(f'"{name}": r', plan, f"{name} sem TEST_PATTERNS")
        self.assertIn("TEST_PATTERNS", idx)

    def test_skill_does_not_repeat_plan_numbers(self):
        skill = (SK / "SKILL.md").read_text()
        for bad in ("~200 linhas", "~120 linhas", "até 150", "151 a 400", "mais de 40 linhas"):
            self.assertNotIn(bad, skill)

    def test_fast_mode_opus_rule_matches(self):
        skill = (SK / "SKILL.md").read_text()
        self.assertIn("só se houver achado alto confirmado", skill)

class DiffTests(Fixture):
    def test_untracked_included_by_default_not_in_staged(self):
        self.assertIn("diff --git a/notes.md b/notes.md", self.diff)  # notes.md é novo e não rastreado
        self.assertNotIn("\x1b[", self.diff)
        py("mkdiff.py", self.run, "staged", cwd=self.repo)
        self.assertNotIn("notes.md", (self.run / "diff.patch").read_text())

    def test_index_untouched(self):
        self.assertIn("?? notes.md", sh("git", "status", "--short", cwd=self.repo))

    def test_generated_only_at_top_level_or_known_dirs(self):
        casos = {"src/main/java/com/x/build/B.java": "codigo", "src/target/T.java": "codigo",
                 "packages/ui/dist/a.js": "gerado", "node_modules/x/i.js": "gerado"}
        for p in casos:
            f = self.repo / p; f.parent.mkdir(parents=True, exist_ok=True); f.write_text("x = 1\n")
        py("mkdiff.py", self.run, cwd=self.repo); py("prefilter.py", self.run, cwd=self.repo); py("plan.py", self.run, "plan", cwd=self.repo)
        arquivos = json.loads((self.run / "plan.json").read_text())["arquivos"]
        for p, tipo in casos.items():
            with self.subTest(p): self.assertEqual(arquivos[p]["tipo"], tipo)

    def test_diff_ranges_ignores_deleted_file(self):
        d = "diff --git a/a.py b/a.py\n--- a/a.py\n+++ b/a.py\n@@ -1,1 +1,2 @@\n x\n+y\n" \
            "diff --git a/b.py b/b.py\ndeleted file mode 100644\n--- a/b.py\n+++ /dev/null\n@@ -1,3 +0,0 @@\n-a\n-b\n-c\n"
        self.assertEqual(common.diff_ranges(d), {"a.py": [(1, 2)]})

class MergeTests(Fixture):
    def cand(self, **kw):
        c = {"arquivo": "src/Svc.java", "linhas": "5", "angulo": "bugs", "descricao": "divisao por zero", "cenario": "qualquer chamada de f",
             "evidencia": "return a / 0;", "confianca": 80}
        c.update(kw); return c

    def merge(self, cands):
        (self.run / "cands/S_1.json").write_text(json.dumps(cands))
        return py("consolidate.py", self.run, "merge", "S", "V", cwd=self.repo)

    def test_hallucinated_evidence_dropped(self):
        out = self.merge([self.cand(), self.cand(arquivo="tool.py", evidencia="eval(user_input)", descricao="eval perigoso")])
        self.assertIn("sem_evidencia=1", out); self.assertIn("unicos=1", out)

    def test_dedupe_same_cause(self):
        out = self.merge([self.cand(), self.cand(linhas="5-5", descricao="divisao por zero em f", cenario="chamada de f")])
        self.assertIn("unicos=1", out); self.assertIn("duplicados=1", out)

    def test_distinct_causes_kept(self):
        out = self.merge([self.cand(), self.cand(arquivo="tool.py", linhas="2", evidencia="def g(v=[])", descricao="default mutavel", cenario="duas chamadas compartilham lista")])
        self.assertIn("unicos=2", out)

    def test_outside_hunk_flagged_not_dropped(self):
        self.merge([self.cand(linhas="50")])
        v = json.loads((self.run / "batches/V1.json").read_text())
        self.assertEqual(len(v), 1); self.assertTrue(v[0].get("nota_script"))

    def test_path_normalization(self):
        out = self.merge([self.cand(arquivo="./src/Svc.java")])
        self.assertIn("unicos=1", out)

class HelperTests(unittest.TestCase):
    def test_norm_conf(self):
        self.assertEqual(common.norm_conf(0.8), 80); self.assertEqual(common.norm_conf("alta"), 80); self.assertEqual(common.norm_conf(None), 50)

    def test_norm_path(self):
        self.assertEqual(common.norm_path("./a//b.py"), "a/b.py")

    def test_diff_ranges(self):
        r = common.diff_ranges("+++ b/x.py\n@@ -1,2 +1,3 @@\n a\n+b\n")
        self.assertEqual(r["x.py"], [(1, 3)])

if __name__ == "__main__":
    unittest.main()


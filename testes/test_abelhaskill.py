"""Rode na raiz do repositorio:  python -m unittest discover testes"""
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SKILL = REPO / "skills/abelhaskill"
ABELHA = SKILL / "scripts/abelha.py"


class Base(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.dir = Path(t.name)

    def rodar(self, *args):
        amb = dict(os.environ, HOME=str(self.dir / "casa"), USERPROFILE=str(self.dir / "casa"), PYTHONDONTWRITEBYTECODE="1")
        projeto = self.dir / "projeto"
        projeto.mkdir(exist_ok=True)
        r = subprocess.run([sys.executable, str(ABELHA), *args], cwd=projeto, env=amb, capture_output=True,
                           text=True, encoding="utf-8")
        return r.returncode, r.stdout + r.stderr

    def arquivo(self, nome, texto="x"):
        p = self.dir / "projeto" / nome
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(texto, encoding="utf-8")


class Pacote(Base):
    def textos(self):
        return {p.name: p.read_text(encoding="utf-8") for p in [SKILL / "SKILL.md", *SKILL.glob("references/*.md")]}

    def test_referencias_citadas_existem(self):
        for nome, t in self.textos().items():
            for ref in re.findall(r"`(?:references/)?([a-z0-9-]+\.md)`", t):
                if ref != "pedido.md":
                    self.assertTrue((SKILL / "references" / ref).exists(), "%s cita %s" % (nome, ref))

    def test_comandos_citados_existem(self):
        ajuda = self.rodar("--help")[1]
        validos = set(re.search(r"\{([\w,]+)\}", ajuda).group(1).split(","))
        for nome, t in self.textos().items():
            for cmd in re.findall(r"`ABELHA (\w+)", t):
                self.assertIn(cmd, validos, nome)

    def test_download_igual_a_pasta(self):
        with zipfile.ZipFile(REPO / "download/AbelhaSkill.skill") as z:
            pacote = {n: z.read(n) for n in z.namelist() if not n.endswith("/")}
        pasta = {"abelhaskill/" + p.relative_to(SKILL).as_posix(): p.read_bytes() for p in SKILL.rglob("*")
                 if p.is_file() and "__pycache__" not in p.parts}
        self.assertEqual(sorted(pacote), sorted(pasta))
        self.assertEqual([n for n in pasta if pasta[n] != pacote[n]], [])

    def test_licenca_da_biblioteca(self):
        self.assertTrue((SKILL / "licencas/ui-ux-pro-max.txt").exists())


class Comandos(Base):
    def test_design_do_ramo_ao_token(self):
        cod, s = self.rodar("direcao", "--ramo", "pizzaria")
        self.assertEqual(cod, 0, s)
        codigos = re.findall(r"^## (\S+)", s, re.M)
        self.assertEqual(len(codigos), 3)
        self.assertEqual(self.rodar("mostrar", *codigos)[0], 0)
        self.assertEqual(self.rodar("usar", codigos[0], "--densidade", "8")[0], 0)
        self.assertIn(codigos[0], self.rodar("retomar")[1])

    def test_buscar(self):
        self.assertIn("Validation", self.rodar("buscar", "erro no formulário")[1])
        self.assertEqual(self.rodar("buscar", "sessão", "--tech", "laravel")[0], 0)

    def test_escopo_acusa_arquivo_de_fora(self):
        self.arquivo("a.php")
        self.arquivo("b.php")
        self.rodar("escopo", "inicio", "a.php")
        self.arquivo("a.php", "novo")
        self.arquivo("b.php", "novo")
        cod, s = self.rodar("escopo", "conferir")
        self.assertEqual(cod, 1)
        self.assertIn("b.php", s)
        self.assertNotIn("a.php", s)


class Tarefas(Base):
    def abrir(self, nome, *arqs):
        return self.rodar("tarefa", "abrir", nome, "--arquivos", *arqs, "--pedido", "Relatório com PDF", "--prova", "php t.php")

    def test_texto_para_o_agente(self):
        cod, s = self.abrir("rel", "api/rel.php", "telas/rel/*")
        self.assertEqual(cod, 0, s)
        for parte in ("Relatório com PDF", "api/rel.php, telas/rel/*", "php t.php"):
            self.assertIn(parte, s)

    def test_recusa_disputa_de_arquivo(self):
        self.arquivo("src/venda_api.php")
        self.abrir("um", "src/venda*", "api")
        for disputado in ("src/venda_api.php", "src/*_api.php", "api/x.php", "./api/x.php", "api\\x.php", "*"):
            cod, s = self.abrir("dois", disputado)
            self.assertEqual(cod, 1, disputado)
            self.assertIn("CONFLITO", s)
        self.assertEqual(self.abrir("dois", "telas/*")[0], 0)

    def test_fechar_exige_resultado_e_libera(self):
        self.abrir("um", "a.php")
        self.assertNotEqual(self.rodar("tarefa", "fechar", "um")[0], 0)
        self.assertNotEqual(self.rodar("tarefa", "fechar", "outra", "--resultado", "ok")[0], 0)
        self.assertEqual(self.rodar("tarefa", "fechar", "um", "--resultado", "3 testes passaram")[0], 0)
        self.assertEqual(self.abrir("dois", "a.php")[0], 0)

    def test_escopo_acusa_tarefa_aberta(self):
        self.arquivo(".abelha/pedido.md", "- [x] Relatório\n")
        self.rodar("escopo", "inicio", "a.php")
        self.abrir("um", "a.php")
        cod, s = self.rodar("escopo", "conferir")
        self.assertEqual(cod, 1)
        self.assertIn("fechar a tarefa um", s)
        self.rodar("tarefa", "fechar", "um", "--resultado", "ok")
        self.assertEqual(self.rodar("escopo", "conferir")[0], 0)

    def test_retomar(self):
        self.assertIn("Nada guardado", self.rodar("retomar")[1])
        self.arquivo(".abelha/pedido.md", "- [x] Login\n- [ ] Relatório com PDF\n")
        self.rodar("licao", "Datas em UTC")
        self.abrir("um", "a.php")
        s = self.rodar("retomar")[1]
        for parte in ("1 de 2 prontos", "FALTA  Relatório com PDF", "Datas em UTC", "TAREFA ABERTA  um (a.php)"):
            self.assertIn(parte, s)


class Mcp(Base):
    def test_lista_e_chama(self):
        pedidos = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
                   {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
                   {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "buscar", "arguments": {"texto": "senha"}}}]
        r = subprocess.run([sys.executable, str(SKILL / "scripts/mcp.py")], input="\n".join(map(json.dumps, pedidos)),
                           capture_output=True, text=True, encoding="utf-8", cwd=self.dir)
        resp = [json.loads(x)["result"] for x in r.stdout.splitlines()]
        self.assertEqual(len(resp), 3)
        self.assertIn("buscar", [t["name"] for t in resp[1]["tools"]])
        self.assertFalse(resp[2]["isError"])


if __name__ == "__main__":
    unittest.main()

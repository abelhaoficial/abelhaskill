"""Rode na raiz do repositorio:  python -m unittest discover testes"""
import json
import os
import re
import shutil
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


class Mapa(Base):
    def projeto(self):
        self.arquivo("lib/preco.php", "<?php\nfunction calcular_total($x) {\n  return $x;\n}\n")
        self.arquivo("lib/pedido.php", "<?php\nfunction fechar_pedido($x) {\n  return calcular_total($x);\n}\n")
        self.arquivo("pagina.php", "<h1>Loja</h1>\n<?php echo calcular_total($_GET['v']); ?>\n")

    def test_sem_graphify(self):
        self.projeto()
        antes = os.environ["PATH"]
        self.addCleanup(os.environ.__setitem__, "PATH", antes)
        os.environ["PATH"] = str(self.dir)
        cod, s = self.rodar("mapa", "criar")
        self.assertEqual(cod, 1)
        self.assertIn("pip install graphifyy", s)
        cod, s = self.rodar("mapa", "quem", "calcular_total")
        self.assertEqual(cod, 0)
        for lugar in ("lib/preco.php:2", "lib/pedido.php:3", "pagina.php:2"):
            self.assertIn(lugar, s)
        self.assertEqual(self.rodar("mapa", "quem", "nao_existe")[0], 1)
        self.assertEqual(self.rodar("mapa", "usa", "fechar_pedido")[0], 1)

    @unittest.skipUnless(shutil.which("graphify"), "Graphify nao instalado")
    def test_com_graphify(self):
        self.projeto()
        self.assertIn("Mapa pronto", self.rodar("mapa", "criar")[1])
        self.assertIn("lib/preco.php:2", self.rodar("mapa", "onde", "calcular_total")[1])
        s = self.rodar("mapa", "quem", "calcular_total")[1]
        self.assertEqual(s.count("lib/pedido.php:3"), 1, s)
        self.assertIn("pagina.php:2", s)
        self.assertIn("calcular_total", self.rodar("mapa", "usa", "fechar_pedido")[1])
        self.assertIn("fechar_pedido", self.rodar("mapa", "arquivo", "lib/pedido.php")[1])
        self.arquivo("lib/novo.php", "<?php\nfunction recem_criada() {\n  return calcular_total(1);\n}\n")
        self.assertIn("lib/novo.php:2", self.rodar("mapa", "onde", "recem_criada")[1])
        (self.dir / "projeto/lib/novo.php").unlink()
        self.assertNotIn("novo.php", self.rodar("mapa", "quem", "calcular_total")[1])
        fora = {p.name for p in (self.dir / "projeto").iterdir()}
        self.assertEqual(fora, {".abelha", "lib", "pagina.php"})


class Memoria(Base):
    def setUp(self):
        super().setUp()
        self.cofre = self.dir / "Meu Cofre"
        (self.cofre / ".obsidian").mkdir(parents=True)
        self.nota = self.cofre / "AbelhaSkill/projeto.md"

    def ligar(self):
        cod, s = self.rodar("memoria", "ligar", str(self.cofre))
        self.assertEqual(cod, 0, s)
        self.assertNotIn("Aviso", s)

    def test_nao_ligada(self):
        self.assertEqual(self.rodar("memoria", "salvar")[0], 1)
        self.assertNotEqual(self.rodar("memoria", "ligar", str(self.dir / "nao-existe"))[0], 0)
        self.assertEqual(list(self.cofre.rglob("*.md")), [])

    def test_salva_e_respeita_o_que_o_usuario_escreveu(self):
        self.ligar()
        self.arquivo(".abelha/pedido.md", "- [x] Login\n- [ ] Relatório com PDF\n")
        self.rodar("decisao", "Cancelar até 5 minutos é grátis")
        self.assertEqual(self.rodar("memoria", "salvar")[0], 0)
        t = self.nota.read_text(encoding="utf-8")
        for parte in ("- [ ] Relatório com PDF", "Cancelar até 5 minutos", "[[Projetos da AbelhaSkill]]"):
            self.assertIn(parte, t)
        self.nota.write_text("ANTES\n" + t + "Ligar para o cliente\n", encoding="utf-8")
        self.rodar("licao", "Datas em UTC")
        self.assertEqual(self.rodar("memoria", "salvar")[0], 0)
        t = self.nota.read_text(encoding="utf-8")
        self.assertTrue(t.startswith("ANTES\n") and t.endswith("Ligar para o cliente\n"))
        self.assertIn("Datas em UTC", t)
        self.assertEqual(t.count("Cancelar até 5 minutos"), 1)
        self.assertIn("Relatório com PDF", self.rodar("memoria", "ler")[1])

    def test_outra_maquina_continua_sem_perder(self):
        self.ligar()
        self.arquivo(".abelha/pedido.md", "- [ ] Relatório\n")
        self.rodar("decisao", "Decisão antiga")
        self.rodar("memoria", "salvar")
        shutil.rmtree(self.dir / "projeto/.abelha")
        self.assertIn("ha nota deste projeto", self.rodar("retomar")[1])
        self.rodar("licao", "Lição nova")
        cod, s = self.rodar("memoria", "salvar")
        self.assertNotEqual(cod, 0)
        self.assertIn("de outra pasta", s)
        self.assertEqual(self.rodar("memoria", "salvar", "--nota", "projeto")[0], 0)
        t = self.nota.read_text(encoding="utf-8")
        for parte in ("Decisão antiga", "Lição nova", "- [ ] Relatório"):
            self.assertIn(parte, t)

    def test_nunca_toca_nota_do_usuario(self):
        self.ligar()
        self.nota.parent.mkdir()
        self.nota.write_text("diário", encoding="utf-8")
        self.rodar("licao", "x y z")
        self.assertNotEqual(self.rodar("memoria", "salvar")[0], 0)
        self.assertNotEqual(self.rodar("memoria", "salvar", "--nota", "projeto")[0], 0)
        self.assertEqual(self.nota.read_text(encoding="utf-8"), "diário")
        self.assertEqual(self.rodar("memoria", "salvar", "--nota", "../../fuga")[0], 0)
        self.assertEqual({p.parent.name for p in self.dir.rglob("*.md") if ".abelha" not in p.parts}, {"AbelhaSkill"})

    def test_tira_segredo_e_dado_pessoal(self):
        self.ligar()
        segredos = ["admin123!", "123.456.789-09", "ana@exemplo.com", "(85) 98888-7777", "sk-abcdefghijklmnop1234", "root:x9@"]
        for s in ("A senha é admin123!", "CPF 123.456.789-09 da cliente", "Avisar ana@exemplo.com", "Ligar (85) 98888-7777",
                  "Usar sk-abcdefghijklmnop1234", "Banco mysql://root:x9@localhost/loja"):
            self.rodar("licao", s)
        self.arquivo(".abelha/pedido.md", "- [ ] Login por e-mail e senha\n- [ ] Relatório de 2026-12-30 até R$ 1.250,00\n")
        self.assertIn("Tirei da nota", self.rodar("memoria", "salvar")[1])
        t = self.nota.read_text(encoding="utf-8")
        for s in segredos:
            self.assertNotIn(s, t)
        self.assertIn("Login por e-mail e senha", t)
        self.assertIn("2026-12-30 até R$ 1.250,00", t)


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

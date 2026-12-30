#!/usr/bin/env python3
"""AbelhaSkill - ferramentas sem dependencias. Nenhum comando altera ou apaga codigo do projeto;
so escreve na pasta .abelha/ (e em ~/.abelha/historico.json, para nao repetir design entre projetos).

  ramo      "pizzaria"                      o que um site ou sistema desse ramo precisa ter
  direcao   --ramo "pizzaria" | --tipo vender|operar|ler [--clima a,b] [--tom claro|escuro] [--n 3]
  mostrar   CODIGO ... [--ramo "pizzaria"]  gera .abelha/opcoes.html com a previa lado a lado
  usar      CODIGO [--nome projeto]         registra a escolha e cria .abelha/design.json e tokens.css
  desvio    [PASTA]                         cores e fontes do codigo que fugiram do design escolhido
  escopo    inicio ARQUIVO_OU_PADRAO ...    fotografa o projeto e o que pode mudar
  escopo    conferir                        mostra o que mudou fora do pedido e itens em aberto
  visual    [PASTA]                         procura sinais de design generico
  seguranca [PASTA]                         procura riscos obvios (triagem, nao substitui teste)
  licao     "texto"                         guarda um aprendizado do projeto
"""
import argparse
import fnmatch
import hashlib
import json
import os
import random
import re
import sys
import unicodedata
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
LOCAL = Path(".abelha")
GLOBAL = Path.home() / ".abelha"
IGNORAR = {".git", "node_modules", "vendor", "dist", "build", ".next", ".nuxt", "__pycache__", ".venv",
           "venv", ".abelha", "target", ".idea", ".vscode", "coverage", ".cache"}
EIXOS = [("P", "paletas"), ("F", "fontes"), ("L", "layouts"), ("M", "movimentos"), ("A", "artes")]
MAX = 1_000_000


def ler_json(p, padrao):
    try:
        return json.loads(Path(p).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return padrao


def gravar(p, texto):
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(texto, encoding="utf-8")


def catalogo():
    return json.loads((RAIZ / "data/catalogo.json").read_text(encoding="utf-8"))


def historico():
    h = []
    for x in ler_json(GLOBAL / "historico.json", []) + ler_json(LOCAL / "historico.json", []):
        if x not in h:
            h.append(x)
    return h


def sem_acento(s):
    s = unicodedata.normalize("NFD", s.lower())
    return re.findall(r"[a-z0-9]+", "".join(c for c in s if unicodedata.category(c) != "Mn"))


def achar_ramo(texto):
    """Devolve (ramo, outros parecidos). Nome vale mais que sinonimo; aceita plural e palavra incompleta."""
    pal = [w for w in sem_acento(texto) if len(w) > 2 or w in ("tv", "bi")]
    fracas = {"site", "sistema", "app", "aplicativo", "loja", "pagina", "para", "com", "uma", "meu", "minha", "online", "empresa"}
    pal = [w for w in pal if w not in fracas] or pal
    notas = []
    for r in json.loads((RAIZ / "data/ramos.json").read_text(encoding="utf-8")):
        nota = 0
        for campo, peso in ((r["nome"], 3), (r["busca"], 2)):
            alvo = sem_acento(campo)
            for w in pal:
                nota += max([peso if w == x else peso * .8 if w.rstrip("s") == x.rstrip("s") else
                             peso * .5 if len(w) > 3 and len(x) > 3 and (x.startswith(w) or w.startswith(x)) else 0
                             for x in alvo] or [0])
        if nota >= 1:
            notas.append((-nota, r["nome"], r))
    notas.sort(key=lambda n: n[:2])
    return (notas[0][2] if notas else None), [n[1] for n in notas[1:4] if n[0] <= notas[0][0] * .6]


def cmd_ramo(a):
    r, outros = achar_ramo(a.texto)
    if not r:
        print("Ramo nao encontrado. Pergunte ao usuario: acao principal, prova que ele tem e o que o sistema controla.")
        return 1
    print("%s\nAcao     %s\nSecoes   %s\nProva    %s\nSistema  %s\nEvitar   %s\nClima    %s" % (
        r["nome"], r["acao"], " > ".join(r["secoes"]), r["prova"], ", ".join(r["funcoes"]), r["evitar"], ",".join(r["clima"])))
    if outros:
        print("Tambem parecidos: " + ", ".join(outros))


def cmd_direcao(a):
    if a.ramo:
        r, _ = achar_ramo(a.ramo)
        if r:
            a.tipo, a.clima = a.tipo or r["tipo"], a.clima or ",".join(r["clima"])
            print("Ramo: %s\n" % r["nome"])
        else:
            print("Ramo nao encontrado; use --tipo e --clima.\n")
    a.tipo = a.tipo or "vender"
    cat, climas = catalogo(), {c.strip().lower() for c in (a.clima or "").split(",") if c.strip()}
    conhecidos = {c for k in ("paletas", "fontes") for x in cat[k] for c in x["clima"]}
    if climas - conhecidos:
        print("Clima desconhecido: %s\nDisponiveis: %s\n" % (", ".join(sorted(climas - conhecidos)),
                                                             ", ".join(sorted(conhecidos))))
    recentes = [h["codigo"].split("-") for h in historico()][-12:]
    n = max(1, min(a.n, 4))
    colunas = []
    for i, (letra, chave) in enumerate(EIXOS):
        itens = cat[chave]
        ok = [j for j, x in enumerate(itens)
              if a.tipo in x.get("tipo", [a.tipo]) and (not a.tom or x.get("tom", a.tom) == a.tom)]
        # do usado ha mais tempo para o mais recente; nunca usados primeiro
        ultimo = {int(c[i][1:]) - 1: ordem for ordem, c in enumerate(recentes)}
        random.shuffle(ok)
        ok.sort(key=lambda j: (ultimo.get(j, -1), -len(climas & set(itens[j].get("clima", [])))))
        colunas.append([ok[k % len(ok)] for k in range(n)])
    for k in range(n):
        idx = [c[k] for c in colunas]
        p, f, l, m, r = (cat[ch][j] for (_, ch), j in zip(EIXOS, idx))
        print("## %s" % "-".join("%s%02d" % (le, j + 1) for (le, _), j in zip(EIXOS, idx)))
        print("Paleta   %s (%s): fundo %s, superficie %s, texto %s, suave %s, destaque %s com texto %s, apoio %s" % (
            p["nome"], p["tom"], p["fundo"], p["superficie"], p["texto"], p["suave"], p["destaque"],
            p["sobre_destaque"], p["apoio"]))
        print("Fontes   %s / %s" % (f["titulo"], f["texto"]))
        print("Layout   %s: %s" % (l["nome"], l["como"]))
        print("Animacao %s: %s" % (m["nome"], m["como"]))
        print("Arte     %s: %s\n" % (r["nome"], r["como"]))


def montar(codigo):
    """Codigo -> itens do catalogo."""
    if not re.fullmatch(r"P\d\d-F\d\d-L\d\d-M\d\d-A\d\d", codigo):
        sys.exit("Codigo invalido. Exemplo: P03-F12-L07-M02-A05")
    cat, r = catalogo(), {}
    for parte, (_, chave), nome in zip(codigo.split("-"), EIXOS, ("paleta", "fonte", "layout", "movimento", "arte")):
        if not 1 <= int(parte[1:]) <= len(cat[chave]):
            sys.exit("%s nao existe no catalogo" % parte)
        r[nome] = cat[chave][int(parte[1:]) - 1]
    return r


def cmd_mostrar(a):
    r = achar_ramo(a.ramo)[0] if a.ramo else None
    r = r or {"nome": a.ramo or "Seu projeto", "acao": "Falar com a gente", "secoes": ["Destaque", "Como funciona", "Trabalhos", "Contato"],
              "prova": "aqui entra a sua prova real", "funcoes": ["Clientes", "Pedidos", "Agenda", "Financeiro"], "clima": []}
    dados = [dict(montar(c), codigo=c, n=i) for i, c in enumerate(a.codigos)]
    js = (RAIZ / "assets/previa.js").read_text(encoding="utf-8")
    seguro = lambda x: json.dumps(x, ensure_ascii=False).replace("</", "<\\/")
    gravar(LOCAL / "opcoes.html", """<!doctype html><html lang="pt-br"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>Escolha a direção</title><style>body{margin:0;padding:28px;font:16px/1.45 system-ui,sans-serif;background:#fff;color:#14110A}
h1{font-size:26px;margin:0 0 20px}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:28px}
iframe{width:100%%;aspect-ratio:4/5;border:1px solid #14110A;display:block}h2{font-size:19px;margin:12px 0 4px}p{margin:2px 0}
i{display:inline-block;width:26px;height:26px;border:1px solid #14110A33;margin:6px 4px 6px 0}</style>
<h1>Qual destas combina mais com você?</h1><main></main><script>%s</script><script>
const R=%s,D=%s;D.forEach((x,k)=>{const s=document.createElement('section'),f=document.createElement('iframe');f.title='Opção '+(k+1);f.srcdoc=previa(x,R);s.append(f);
s.insertAdjacentHTML('beforeend','<h2></h2><div></div><p></p><p></p><p></p>');const p=s.querySelectorAll('p');s.querySelector('h2').textContent='Opção '+(k+1)+': '+x.paleta.nome;
for(const c of ['fundo','superficie','texto','destaque','apoio']){const i=document.createElement('i');i.style.background=x.paleta[c];i.title=c+' '+x.paleta[c];s.querySelector('div').append(i)}
p[0].textContent='Letras: '+x.fonte.titulo+' e '+x.fonte.texto;p[1].textContent='Movimento: '+x.movimento.nome;p[2].textContent='Código: '+x.codigo;document.querySelector('main').append(s)});</script></html>
""" % (js, seguro(r), seguro(dados)))
    print("Previa em .abelha/opcoes.html (esboco para escolher; precisa de internet para as fontes)")


def cmd_usar(a):
    d = montar(a.codigo)
    reg = {"codigo": a.codigo, "projeto": a.nome or Path.cwd().name}
    for base in (GLOBAL, LOCAL):
        try:
            h = [x for x in ler_json(base / "historico.json", []) if x != reg] + [reg]
            gravar(base / "historico.json", json.dumps(h[-60:], ensure_ascii=False, indent=1))
        except OSError as e:
            print("Aviso: nao gravei em %s (%s)" % (base, e))
    p, f = d["paleta"], d["fonte"]
    gravar(LOCAL / "design.json", json.dumps(dict(codigo=a.codigo, **d), ensure_ascii=False, indent=1))
    cores = "".join("  --%s: %s;\n" % (k.replace("_", "-"), p[k]) for k in
                    ("fundo", "superficie", "texto", "suave", "destaque", "sobre_destaque", "apoio"))
    gravar(LOCAL / "tokens.css", ":root {\n%s  --fonte-titulo: '%s', sans-serif;\n  --fonte-texto: '%s', sans-serif;\n}\n" % (
        cores, f["titulo"], f["texto"]))
    print("Direcao registrada: %s\nCopie .abelha/tokens.css para o projeto. Mudou cor por causa da marca? Atualize .abelha/design.json." % a.codigo)


def lab(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c]
    xyz = [sum(m * v for m, v in zip(l, c)) / w for l, w in (((.4124, .3576, .1805), .95047), ((.2126, .7152, .0722), 1),
                                                              ((.0193, .1192, .9505), 1.08883))]
    x, y, z = (v ** (1 / 3) if v > .008856 else 7.787 * v + 16 / 116 for v in xyz)
    return 116 * y - 16, 500 * (x - y), 200 * (y - z)


def cmd_desvio(a):
    d = ler_json(LOCAL / "design.json", None)
    if not d:
        sys.exit("Escolha uma direcao antes: usar CODIGO")
    nomes = {v.upper(): k for k, v in d["paleta"].items() if isinstance(v, str) and re.fullmatch(r"#[0-9A-Fa-f]{6}", v)}
    fontes = {d["fonte"]["titulo"].lower(), d["fonte"]["texto"].lower()}
    genericas = {"sans-serif", "serif", "monospace", "system-ui", "inherit", "initial", "unset", "cursive", "ui-monospace"}
    cores, letras = {}, {}
    for p in arquivos(a.pasta):
        if p.suffix.lower() not in FRENTE or ".min." in p.name or p.stat().st_size > MAX:
            continue
        t = p.read_text(encoding="utf-8", errors="ignore")
        for m in re.finditer(r"(?<![\w&/])#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})(?:[0-9a-fA-F]{2})?\b(?!-)", t):
            h = m.group(1).upper()
            h = "#" + (h if len(h) == 6 else "".join(c * 2 for c in h))
            if h not in nomes:
                cores.setdefault(h, []).append("%s:%d" % (p.as_posix(), t.count("\n", 0, m.start()) + 1))
        for m in re.finditer(r"font-family:\s*([^;}\"]+)", t):
            um = m.group(1).split(",")[0].strip().strip("'").lower()
            if um and um not in fontes and um not in genericas and not um.startswith("var("):
                letras.setdefault(um, []).append("%s:%d" % (p.as_posix(), t.count("\n", 0, m.start()) + 1))
    for h, l in sorted(cores.items(), key=lambda x: -len(x[1]))[:20]:
        dist, perto = min((sum((i - j) ** 2 for i, j in zip(lab(h), lab(n))) ** .5, n) for n in nomes)
        print("COR   %s %dx  %s  %s" % (h, len(l), ("quase igual a --%s, troque" if dist < 12 else "mais perto: --%s") %
                                       nomes[perto].replace("_", "-"), ", ".join(l[:3])))
    for n, l in letras.items():
        print("FONTE %s %dx  %s" % (n, len(l), ", ".join(l[:3])))
    print("%d cor(es) e %d fonte(s) fora do design %s." % (len(cores), len(letras), d["codigo"]))
    return 1 if cores or letras else 0


def arquivos(raiz="."):
    for pasta, dirs, nomes in os.walk(raiz):
        dirs[:] = sorted(d for d in dirs if d not in IGNORAR)
        for n in sorted(nomes):
            p = Path(pasta) / n
            if not p.is_symlink():
                yield p


def foto():
    r = {}
    for p in arquivos():
        try:
            r[p.as_posix()] = hashlib.sha1(p.read_bytes()).hexdigest()
        except OSError:
            pass
    return r


def permitido(arq, padroes):
    return any(fnmatch.fnmatch(arq, x) or arq == x or arq.startswith(x.rstrip("/") + "/")
               for x in (q[2:] if q.startswith("./") else q for q in padroes))


def cmd_escopo(a):
    base = LOCAL / "escopo.json"
    if a.acao == "inicio":
        if not a.padroes:
            sys.exit("Informe os arquivos ou padroes que o pedido permite mudar.")
        gravar(base, json.dumps({"padroes": a.padroes, "foto": foto()}))
        print("Escopo aberto:", ", ".join(a.padroes))
        return 0
    dados = ler_json(base, None)
    if not dados:
        sys.exit("Rode antes: escopo inicio ...")
    antes, agora, fora, dentro = dados["foto"], foto(), [], 0
    for arq in sorted(set(antes) | set(agora)):
        if antes.get(arq) == agora.get(arq):
            continue
        tipo = "NOVO" if arq not in antes else "APAGADO" if arq not in agora else "ALTERADO"
        if permitido(arq, dados["padroes"]):
            dentro += 1
        else:
            fora.append((tipo, arq))
    print("%d arquivo(s) dentro do escopo." % dentro)
    for tipo, arq in fora:
        print("FORA  %-8s %s" % (tipo, arq))
    pedido, abertos = LOCAL / "pedido.md", []
    if pedido.exists():
        abertos = re.findall(r"^\s*[-*] \[ \] (.+)$", pedido.read_text(encoding="utf-8"), re.M)
        for x in abertos:
            print("FALTA ", x)
    else:
        print("Aviso: .abelha/pedido.md nao existe, itens do pedido nao conferidos.")
    if not fora and not abertos and pedido.exists():
        print("OK: nada fora do pedido e nada em aberto.")
    return 1 if fora or abertos else 0


FRENTE = {".html", ".htm", ".css", ".scss", ".less", ".js", ".jsx", ".ts", ".tsx", ".vue", ".svelte", ".php",
          ".blade", ".twig", ".astro"}
CODIGO = FRENTE | {".py", ".rb", ".java", ".go", ".cs", ".json", ".yml", ".yaml", ".toml", ".ini", ".conf", ".sql",
                   ".sh", ".env", ".properties", ".rules", ".kt", ".swift", ".dart", ".gd", ".xml", ".plist", ".gradle"}
VISUAL = [
    (r"background-clip:\s*text|\bbg-clip-text\b", "texto em degrade"),
    (r"(from|via|to)-(purple|violet|indigo|fuchsia)-\d+|#(8b5cf6|a855f7|7c3aed|6366f1|667eea|764ba2)\b",
     "roxo/indigo padrao de IA"),
    (r"transition(-property)?:\s*all\b|\btransition-all\b", "transition all"),
    (r"text-transform:\s*uppercase[^}]*letter-spacing|letter-spacing[^}]*text-transform:\s*uppercase"
     r"|\buppercase\b[^\"']*\btracking-wid", "etiqueta em maiusculas espacadas"),
    (r"font-family:\s*['\"]?(Inter|Roboto|Poppins|Arial)\b", "fonte padrao; foi escolha?"),
    (r"[\U0001F300-\U0001FAFF\u2728]", "emoji na interface"),
    (r"(?i)\b(revolucion|potencialize|solu[cç][aã]o completa|sem esfor[cç]o|supercharge|seamless|lorem ipsum)",
     "texto generico"),
    (r"outline:\s*(none|0)\b", "foco removido; ha substituto visivel?"),
    (r"width:\s*100vw", "100vw costuma criar rolagem lateral"),
]
V = r"(\$\w+|\{\$?\w+|request\.|req\.|\$_(GET|POST|REQUEST|COOKIE))"
SEG = [
    ("ALTO", r"(?i)-----BEGIN [A-Z ]*PRIVATE KEY-----", "chave privada no codigo", None),
    ("ALTO", r"\b(AKIA[0-9A-Z]{16}|sk-[A-Za-z0-9_-]{20,}|gh[pousr]_[A-Za-z0-9]{30,}|AIza[0-9A-Za-z_-]{35}"
             r"|sk_live_[0-9A-Za-z]{16,})", "chave de API no codigo", None),
    ("ALTO", r"(?i)\b\w*(password|passwd|senha|secret|api_?key|token)\w*['\"]?\s*(=>|[:=])\s*['\"][^'\"\s$<{]{8,}['\"]",
     "possivel segredo fixo", None),
    ("ALTO", r"(?i)\b(select|insert into|update|delete from)\b[^;\n]*(['\"]\s*\.\s*\$|\$_(GET|POST|REQUEST)|"
             r"\{\$|\$\{|['\"]\s*\+\s*\w|['\"]\s*%\s*[\w(])", "SQL montado com variavel; use parametros", None),
    ("ALTO", r"(?i)\bf['\"]\s*(select|insert into|update|delete from)\b[^\n]*\{", "SQL em f-string; use parametros",
     {".py"}),
    ("ALTO", r"\b(system|exec|shell_exec|passthru|popen|proc_open)\s*\([^)\n]*" + V, "comando com entrada externa",
     {".php"}),
    ("ALTO", r"\bshell\s*=\s*True|\bos\.system\(", "comando via shell", {".py"}),
    ("ALTO", r"\bunserialize\s*\([^)\n]*\$|\bpickle\.loads?\(|\byaml\.load\((?![^)\n]*Safe)",
     "desserializacao insegura", None),
    ("ALTO", r"(?i)(md5|sha1)\s*\([^)\n]*(senha|pass)", "senha com hash fraco; use Argon2id ou bcrypt", None),
    ("ALTO", r"\becho\b[^;\n]*\$_(GET|POST|REQUEST|COOKIE)", "saida sem escape (XSS)", {".php"}),
    ("MEDIO", r"\.innerHTML\s*=(?!=)|dangerouslySetInnerHTML|\bv-html\b|\{@html|\{!!", "HTML cru; conferir origem", None),
    ("MEDIO", r"\beval\s*\(", "eval", None),
    ("MEDIO", r"(?i)access-control-allow-origin['\"]?\s*[:,]\s*['\"]?\*|allow_origins\s*=\s*\[\s*['\"]\*",
     "CORS aberto", None),
    ("MEDIO", r"(?i)\bverify\s*=\s*False|rejectUnauthorized\s*:\s*false|CURLOPT_SSL_VERIFYPEER\s*(,|=>)\s*(false|0)",
     "verificacao TLS desligada", None),
    ("MEDIO", r"(?i)\bdebug\s*=\s*True|APP_DEBUG\s*=\s*true|display_errors['\"]?\s*[,=]\s*['\"]?(1|on)\b",
     "modo de depuracao ligado", None),
    ("ALTO", r"allow\s+(read|write|create|update|delete)[^;\n]*:\s*if\s+true|['\"]\.(read|write)['\"]\s*:\s*['\"]?true",
     "regra do Firebase aberta para todos", None),
    ("MEDIO", r"usesCleartextTraffic\s*=\s*['\"]true|NSAllowsArbitraryLoads</key>\s*<true", "aplicativo aceita HTTP sem cifra", None),
    ("MEDIO", r"(?i)localStorage\.setItem\(\s*['\"][^'\"]*(token|jwt|senha|session)", "token no localStorage", None),
]


def varrer(pasta, regras, extensoes):
    achados = {}
    for p in arquivos(pasta):
        ext = p.suffix.lower() or (".env" if p.name.startswith(".env") else "")
        if p.name.startswith(".env"):
            ext = ".env"
        if ext not in extensoes or ".min." in p.name or p.name.endswith("lock.json"):
            continue
        try:
            if p.stat().st_size > MAX:
                continue
            texto = p.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for grau, rx, msg, so in regras:
            if so and ext not in so:
                continue
            for m in re.finditer(rx, texto):
                achados.setdefault((grau, msg), []).append("%s:%d" % (p.as_posix(), texto.count("\n", 0, m.start()) + 1))
    return achados


def mostrar(achados):
    for (grau, msg), locais in sorted(achados.items()):
        locais = list(dict.fromkeys(locais))
        print("%-6s %s (%d): %s%s" % (grau, msg, len(locais), ", ".join(locais[:4]), " ..." if len(locais) > 4 else ""))


def cmd_visual(a):
    r = varrer(a.pasta, [("SINAL", rx, m, None) for rx, m in VISUAL], FRENTE)
    mostrar(r)
    print("%d tipo(s) de sinal. Cada um precisa de motivo ou correcao." % len(r) if r else "Nenhum sinal conhecido.")
    return 1 if r else 0


def cmd_seguranca(a):
    r = varrer(a.pasta, SEG, CODIGO)
    raiz = Path(a.pasta)
    gi = raiz / ".gitignore"
    if (raiz / ".env").exists() and not (gi.exists() and re.search(r"^/?\.env", gi.read_text(errors="ignore"), re.M)):
        r[("ALTO", ".env fora do .gitignore")] = [(raiz / ".env").as_posix()]
    mostrar(r)
    print("Triagem por padrao de texto: confirme cada item no codigo. Permissao, sessao e regra de negocio "
          "exigem o roteiro de references/seguranca.md.")
    return 1 if r else 0


def cmd_licao(a):
    p = LOCAL / "licoes.md"
    t = " ".join(a.texto.split())
    atual = p.read_text(encoding="utf-8") if p.exists() else "# Licoes do projeto\n\n"
    if t.lower() in atual.lower():
        print("Licao ja registrada.")
    else:
        gravar(p, atual + "- %s\n" % t)
        print("Licao guardada.")


def main():
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    d = sp.add_parser("direcao")
    d.add_argument("--tipo", choices=["vender", "operar", "ler"])
    d.add_argument("--ramo")
    d.add_argument("--clima")
    d.add_argument("--tom", choices=["claro", "escuro"])
    d.add_argument("--n", type=int, default=3)
    sp.add_parser("ramo").add_argument("texto")
    m = sp.add_parser("mostrar")
    m.add_argument("codigos", nargs="+")
    m.add_argument("--ramo")
    u = sp.add_parser("usar")
    u.add_argument("codigo")
    u.add_argument("--nome")
    e = sp.add_parser("escopo")
    e.add_argument("acao", choices=["inicio", "conferir"])
    e.add_argument("padroes", nargs="*")
    for nome in ("visual", "seguranca", "desvio"):
        sp.add_parser(nome).add_argument("pasta", nargs="?", default=".")
    sp.add_parser("licao").add_argument("texto")
    a = ap.parse_args()
    sys.exit(globals()["cmd_" + a.cmd](a) or 0)


if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:  # saida cortada por "| head"
        os._exit(0)

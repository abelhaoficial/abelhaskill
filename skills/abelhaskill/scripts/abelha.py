#!/usr/bin/env python3
"""AbelhaSkill - ferramentas sem dependencias. Nenhum comando altera ou apaga codigo do projeto;
so escreve na pasta .abelha/, em ~/.abelha/ (historico de design e pasta do Obsidian) e na nota do projeto, se a memoria for ligada.

  ramo      "pizzaria"                      o que um site ou sistema desse ramo precisa ter
  direcao   --ramo "pizzaria" | --tipo vender|operar|ler [--clima a,b] [--tom claro|escuro] [--n 3]
  mostrar   CODIGO ... [--ramo "pizzaria"]  gera .abelha/opcoes.html com a previa lado a lado
  usar      CODIGO [--densidade 1-10]       registra a escolha e cria .abelha/design.json, tokens.css e tokens.json
  buscar    "erro no formulario" [--em ux] [--tech laravel] [--n 3]
                                            regras de UX, graficos, icones, fontes, logo, slides e guias por tecnologia
  desvio    [PASTA]                         cores e fontes do codigo que fugiram do design escolhido
  escopo    inicio ARQUIVO_OU_PADRAO ...    fotografa o projeto e o que pode mudar
  escopo    conferir                        mostra o que mudou fora do pedido e itens em aberto
  visual    [PASTA]                         procura sinais de design generico
  seguranca [PASTA]                         procura riscos obvios (triagem, nao substitui teste)
  tarefa    abrir NOME --arquivos A B --pedido "..." [--prova "comando"]
                                            reserva arquivos para um agente e imprime o texto para ele
  tarefa    fechar NOME --resultado "..." | lista
  retomar                                   resumo curto de onde o trabalho parou
  mapa      criar | onde NOME | quem NOME | usa NOME | arquivo CAMINHO
                                            onde esta e quem usa cada funcao (com Graphify, se instalado)
  memoria   ligar PASTA | salvar [--nota NOME] | ler [--nota NOME] | desligar
                                            nota do projeto no Obsidian
  decisao   "texto"                         guarda o que foi decidido, com a data
  licao     "texto"                         guarda um aprendizado do projeto
"""
import argparse
import fnmatch
import hashlib
import json
import math
import os
import random
import re
import shutil
import subprocess
import sys
import unicodedata
import uuid
from datetime import date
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
    tmp = p.with_name(p.name + ".tmp")  # troca de uma vez: queda no meio nao deixa arquivo pela metade
    tmp.write_text(texto, encoding="utf-8")
    os.replace(tmp, p)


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
        print("Ramo nao encontrado. Tente: buscar '%s' --em produto (194 tipos). Pergunte ao usuario: acao principal, prova e o que o sistema controla." % a.texto)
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
    # 1 = vitrine arejada, 10 = painel compacto
    fator = 1.5 - a.densidade * .1
    espaco = [(n, max(2, round(v * fator / 2) * 2)) for n, v in enumerate((4, 8, 12, 16, 24, 40, 64), 1)]
    cores = "".join("  --%s: %s;\n" % (k.replace("_", "-"), p[k]) for k in
                    ("fundo", "superficie", "texto", "suave", "destaque", "sobre_destaque", "apoio"))
    gravar(LOCAL / "tokens.css", ":root {\n%s  --fonte-titulo: '%s', sans-serif;\n  --fonte-texto: '%s', sans-serif;\n%s}\n" % (
        cores, f["titulo"], f["texto"], "".join("  --espaco-%d: %dpx;\n" % x for x in espaco)))
    # formato W3C Design Tokens, lido por Figma (Tokens Studio) e Style Dictionary
    gravar(LOCAL / "tokens.json", json.dumps({
        "cor": {k: {"$type": "color", "$value": p[k]} for k in ("fundo", "superficie", "texto", "suave", "destaque", "sobre_destaque", "apoio")},
        "fonte": {k: {"$type": "fontFamily", "$value": f[k]} for k in ("titulo", "texto")},
        "espaco": {str(n): {"$type": "dimension", "$value": "%dpx" % v} for n, v in espaco}}, ensure_ascii=False, indent=1))
    print("Direcao registrada: %s\nCopie .abelha/tokens.css para o projeto. Mudou cor por causa da marca? Atualize .abelha/design.json." % a.codigo)


# Consulta em portugues sobre uma biblioteca em ingles: cada palavra vira suas equivalentes.
PT = {k: v.split() for k, v in (x.split("=") for x in """acessibilidade=accessibility a11y aria|leitor=screen reader|contraste=contrast|foco=focus|teclado=keyboard|toque=touch tap target
formulario=form input|campo=input field label|erro=error validation|validacao=validation error|senha=password|botao=button cta|carregando=loading skeleton spinner|carregamento=loading
lento=performance loading|desempenho=performance|imagem=image|foto=image photo|menu=navigation menu nav|navegacao=navigation nav|voltar=back|modal=modal dialog|janela=dialog modal|aviso=toast alert notification
notificacao=notification alert bell|tabela=table|lista=list virtualization|busca=search|filtro=filter|vazio=empty state|celular=mobile responsive|tela=screen viewport|rolagem=scroll|animacao=animation motion|movimento=animation motion
transicao=transition|escuro=dark mode|claro=light|cor=color|cores=color palette|fonte=font typography|letra=font typography|texto=text readability|titulo=heading headline|icone=icon|grafico=chart|linha=line|barra=bar|pizza=pie donut
tempo=time trend|comparar=comparison compare|comparacao=comparison compare|parte=part proportion|mapa=map geographic location|calor=heatmap|funil=funnel|vendas=sales revenue|faturamento=revenue trend|meta=target gauge bullet|tendencia=trend
usuario=user person|pessoa=user person|casa=home house|carro=car vehicle|dinheiro=money currency payment|pagamento=payment credit card|cartao=card credit|carrinho=cart shopping|calendario=calendar date|agenda=calendar schedule|relogio=clock time
telefone=phone call|mensagem=message chat|cadeado=lock security|seguranca=security|configuracao=settings gear|lixeira=trash delete|apagar=delete trash|editar=edit pencil|salvar=save|baixar=download|enviar=send upload|estrela=star rating
avaliacao=rating review star|local=location map pin|caminhao=truck delivery|entrega=delivery|coracao=heart favorite|olho=eye visibility|camera=camera
moderno=modern|elegante=elegant luxury|luxo=luxury premium|divertido=playful fun|infantil=playful children kids|serio=professional corporate|tecnologia=technology tech|natural=organic nature|antigo=vintage retro|forte=bold strong|limpo=clean minimal|artesanal=handmade craft
restaurante=restaurant food|comida=food restaurant|saude=healthcare medical health|clinica=medical clinic healthcare|escola=education school|educacao=education|governo=government public|prefeitura=government public service|advogado=legal law|imobiliaria=real estate property|moda=fashion|beleza=beauty spa|academia=fitness gym|banco=bank fintech finance|financeiro=finance financial|hotel=hotel hospitality|viagem=travel tourism|corrida=ride hailing transport mobility|transporte=transportation mobility logistics|loja=e-commerce shop store|igreja=church religious|evento=event|musica=music|noticia=news magazine|jogo=game gaming
logo=logo|marca=brand logo|cartaz=poster|apresentacao=presentation deck|investidor=investor pitch|proposta=proposal sales|preco=pricing|depoimento=testimonial social-proof|problema=problem|solucao=solution|chamada=cta call-to-action
consulta=query|rota=route routing|cache=cache|estado=state|componente=component|sessao=session auth|lembrar=memo|renderizacao=render rerender""".replace("\n", "|").split("|"))}
AREA = {"ux": "Issue", "app": "Issue", "react": "Issue", "grafico": "Data Type", "icone": "Icon Name", "pagina": "Pattern Name",
        "movimento": "Category", "estilo": "Style Category", "paleta": "Product Type", "produto": "Product Type", "par": "Font Pairing Name",
        "fonte": "Family", "logo": "Style Name", "papelaria": "Deliverable", "slide": "strategy_name", "texto": "formula_name"}


def pontuar(itens, termos):
    """BM25 simples; o melhor sinonimo de cada palavra conta, e achar todas as palavras vale mais que repetir uma."""
    docs = []
    for it in itens:
        d = {}
        for i, (k, v) in enumerate(it.items()):
            peso = 3 if i < 2 or "eyword" in k else 1
            for w in sem_acento(v):
                w = w.rstrip("s")
                d[w] = d.get(w, 0) + peso
        docs.append((d, sum(d.values()) or 1))
    media, n, r = sum(t for _, t in docs) / max(len(docs), 1), len(docs), []
    df = {}
    for w in {w for g in termos for w in g}:
        df[w] = sum(w in d for d, _ in docs)
    for it, (d, tam) in zip(itens, docs):
        nota, achou = 0, 0
        for g in termos:
            m = max([math.log(1 + (n - df[w] + .5) / (df[w] + .5)) * d[w] * 2.2 / (d[w] + 1.2 * (.25 + .75 * tam / media)) for w in g if w in d] or [0])
            nota, achou = nota + m, achou + (m > 0)
        if achou:
            r.append((nota * achou / len(termos), it))
    return sorted(r, key=lambda x: -x[0])


def cmd_buscar(a):
    bib = json.loads((RAIZ / "data/biblioteca.json").read_text(encoding="utf-8"))
    if a.tech and a.tech not in bib["tecnologias"]:
        sys.exit("Tecnologias: " + ", ".join(bib["tecnologias"]))
    if a.em and a.em not in bib["areas"]:
        sys.exit("Areas: " + ", ".join(bib["areas"]))
    vazias = {"de", "do", "da", "no", "na", "em", "com", "para", "por", "um", "uma", "os", "as", "que", "the", "for", "and"}
    termos = []
    for w in sem_acento(a.texto):
        if len(w) < 2 or w in vazias:
            continue
        base = next((x for x in (w, w[:-1], w[:-2], w[:-1] + "o", w[:-2] + "o", w[:-1] + "ao") if x in PT), None)
        termos.append({x.rstrip("s") for t in PT.get(base, [w]) for x in sem_acento(t)} | {w.rstrip("s")})
    if not termos:
        sys.exit("Escreva o que procurar.")
    if a.tech:
        achados = [(n, a.tech, i) for n, i in pontuar(bib["tecnologias"][a.tech], termos)]
    else:
        areas = [a.em] if a.em else ["ux", "app", "grafico", "pagina", "movimento", "react"]
        achados = sorted(((n, k, i) for k in areas for n, i in pontuar(bib["areas"][k], termos)), key=lambda x: -x[0])
    if not achados:
        print("Nada encontrado. Tente outra palavra ou --em (%s). Nao invente resultado." % ", ".join(bib["areas"]))
        return 1
    for _, area, it in achados[:max(1, min(a.n, 10))]:
        titulo = next((it[k] for k in (AREA.get(area), "Guideline", "Industry", "layout_name") if k and it.get(k)), next(iter(it.values())))
        print("## [%s] %s" % (area, titulo))
        for k, v in it.items():
            if v != titulo and "eyword" not in k:
                print("%s: %s" % (k, v if len(v) < 420 else v[:417] + "..."))
        print()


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
    presas = [n for n, t in ler_json(LOCAL / "tarefas.json", {}).items() if not t["resultado"]]
    for n in presas:
        print("FALTA  fechar a tarefa " + n)
    if not fora and not abertos and not presas and pedido.exists():
        print("OK: nada fora do pedido e nada em aberto.")
    return 1 if fora or abertos or presas else 0


def conflito(a, b, existentes):
    """Dois padroes disputam arquivo? Compara um com o outro e com o que ja existe no projeto."""
    return permitido(a, [b]) or permitido(b, [a]) or any(permitido(x, [a]) and permitido(x, [b]) for x in existentes)


def cmd_tarefa(a):
    base = LOCAL / "tarefas.json"
    todas = ler_json(base, {})
    if a.acao == "lista":
        for n, t in todas.items():
            print("%-7s %s: %s" % ("PRONTA" if t["resultado"] else "ABERTA", n, t["resultado"] or ", ".join(t["arquivos"])))
        if not todas:
            print("Nenhuma tarefa.")
        return 0
    if not a.nome:
        sys.exit("Informe o nome da tarefa.")
    if a.acao == "fechar":
        if a.nome not in todas:
            sys.exit("Tarefa nao existe: " + a.nome)
        if not (a.resultado or "").strip():
            sys.exit("Rode a prova e informe --resultado com o que voce viu.")
        todas[a.nome]["resultado"] = " ".join(a.resultado.split())
        gravar(base, json.dumps(todas, ensure_ascii=False, indent=1))
        print("Tarefa fechada: " + a.nome)
        return 0
    if not a.arquivos or not (a.pedido or "").strip():
        sys.exit("Informe --arquivos e --pedido.")
    if a.nome in todas and not todas[a.nome]["resultado"]:
        sys.exit("Tarefa ja aberta: " + a.nome)
    novos = [re.sub(r"^(\./)+", "", x.replace("\\", "/")) for x in a.arquivos]
    existentes = [p.as_posix() for p in arquivos()]
    for n, t in todas.items():
        if t["resultado"]:
            continue
        for x in novos:
            for y in t["arquivos"]:
                if conflito(x, y, existentes):
                    print("CONFLITO: %s disputa arquivo com %s, da tarefa %s. Junte as duas ou faca em sequencia." % (x, y, n))
                    return 1
    todas[a.nome] = {"arquivos": novos, "pedido": a.pedido, "prova": a.prova or "", "resultado": ""}
    gravar(base, json.dumps(todas, ensure_ascii=False, indent=1))
    print("""Tarefa: %s
Pedido, nas palavras do usuario: %s
Pode criar e editar somente: %s
Precisa de outro arquivo? Pare e avise; outro agente pode estar nele.
Leia o codigo envolvido antes de editar e siga o estilo dele. Faca so o pedido, completo, sem TODO nem dado falso.
Prova: %s
Nao rode comandos da AbelhaSkill, nao abra outros agentes, nao instale pacotes e nao mude o banco.
Seu relato e a resposta final para quem abriu a tarefa; nao mande mensagem a mais ninguem. Em ate dez linhas: o que mudou (arquivo:linha), a saida da prova, o que nao testou e o que notou fora da tarefa.""" % (
        a.nome, a.pedido, ", ".join(novos), a.prova or "diga como conferiu; se nao conferiu, escreva 'nao testei'"))


def cmd_retomar(a):
    """O minimo para continuar depois de uma pausa, sem reler a conversa."""
    achou = False
    pedido = LOCAL / "pedido.md"
    if pedido.exists():
        itens = re.findall(r"^\s*[-*] \[([ xX])\] (.+)$", pedido.read_text(encoding="utf-8"), re.M)
        falta = [t for m, t in itens if m == " "]
        print("Pedido: %d de %d prontos" % (len(itens) - len(falta), len(itens)))
        for t in falta:
            print("FALTA  " + t)
        achou = True
    esc = ler_json(LOCAL / "escopo.json", None)
    if esc:
        print("Pode mudar: " + ", ".join(esc["padroes"]))
        achou = True
    d = ler_json(LOCAL / "design.json", None)
    if d:
        print("Design: %s, cores e letras em .abelha/tokens.css" % d["codigo"])
        achou = True
    for n, t in ler_json(LOCAL / "tarefas.json", {}).items():
        if not t["resultado"]:
            print("TAREFA ABERTA  %s (%s)%s" % (n, ", ".join(t["arquivos"]), "; prova: " + t["prova"] if t["prova"] else ""))
        achou = True
    for titulo, linhas in (("Decisoes", itens_de("decisoes.md")[-10:]), ("Licoes", itens_de("licoes.md"))):
        if linhas:
            print(titulo + ":\n" + "\n".join(linhas))
            achou = True
    if (MAPA / "graph.json").exists():
        print("Mapa do codigo: disponivel (mapa onde|quem|usa|arquivo)")
    if ler_json(GLOBAL / "config.json", {}).get("obsidian"):
        nota = caminho_nota(None)
        print("Obsidian: " + ("ha nota deste projeto (memoria ler)" if nota.exists() else "ligado, sem nota deste projeto"))
        achou = achou or nota.exists()
    if not achou:
        print("Nada guardado neste projeto ainda.")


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


def anotar(arquivo, titulo, texto, prefixo=""):
    p = LOCAL / arquivo
    t = " ".join(texto.split())
    atual = p.read_text(encoding="utf-8") if p.exists() else "# %s\n\n" % titulo
    if t.lower() in atual.lower():
        print("Ja estava registrado.")
    else:
        gravar(p, atual + "- %s%s\n" % (prefixo, t))
        print("Guardado em " + p.as_posix())


def cmd_licao(a):
    anotar("licoes.md", "Licoes do projeto", a.texto)


def cmd_decisao(a):
    anotar("decisoes.md", "Decisoes do projeto", a.texto, date.today().isoformat() + ": ")


def itens_de(arquivo):
    p = LOCAL / arquivo
    return [x for x in p.read_text(encoding="utf-8").splitlines() if x.startswith("- ")] if p.exists() else []


# --- mapa do codigo -------------------------------------------------------------------------------------------
MAPA = LOCAL / "mapa"


def graphify(*args, limite=900):
    """Devolve (codigo, saida) ou None sem o Graphify. Sempre local: nenhum modelo de IA e chamado."""
    exe = shutil.which("graphify")
    if not exe:
        return None
    amb = dict(os.environ, GRAPHIFY_OUT=str(MAPA.resolve()), GRAPHIFY_BACKEND="none", GRAPHIFY_QUERY_LOG_DISABLE="1",
               PYTHONIOENCODING="utf-8")
    try:
        r = subprocess.run([exe, *args], env=amb, capture_output=True, text=True, encoding="utf-8", errors="replace",
                           stdin=subprocess.DEVNULL, timeout=limite)
    except subprocess.TimeoutExpired:
        return 1, "O Graphify passou de %d segundos." % limite
    return r.returncode, r.stdout + r.stderr


def atualizar_mapa():
    """So refaz quando algum arquivo mudou. Devolve True se ha mapa para consultar."""
    marca = hashlib.sha1()
    for p in arquivos():
        if p.suffix.lower() in CODIGO:
            s = p.stat()
            marca.update(("%s|%d|%d\n" % (p.as_posix(), s.st_size, s.st_mtime_ns)).encode("utf-8", "replace"))
    marca = marca.hexdigest()
    if (MAPA / "graph.json").exists() and ler_json(LOCAL / "mapa.json", None) == marca:
        return True
    r = graphify("extract", ".", "--code-only")
    if r is None:
        return False
    if r[0] or not (MAPA / "graph.json").exists():
        print("O mapa nao foi criado; seguindo so com a busca no texto.\n" + "\n".join(r[1].splitlines()[-4:]))
        return False
    gravar(LOCAL / "mapa.json", json.dumps(marca))
    return True


def citacoes(nome):
    rx = re.compile(r"(?<![\w$])%s(?!\w)" % re.escape(nome))
    for p in arquivos():
        if p.suffix.lower() not in CODIGO or p.name.startswith(".env") or ".min." in p.name or p.stat().st_size > MAX:
            continue
        for n, linha in enumerate(p.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
            if rx.search(linha):
                yield "%s:%d" % (p.as_posix(), n), linha.strip()[:140]


def cmd_mapa(a):
    if a.acao != "criar" and not a.nome:
        sys.exit("Informe o nome da funcao, classe ou arquivo.")
    tem = atualizar_mapa()
    if a.acao == "criar":
        if tem:
            g = json.loads((MAPA / "graph.json").read_text(encoding="utf-8"))
            print("Mapa pronto: %d itens. Consulte com: mapa onde|quem|usa|arquivo NOME" % len(g.get("nodes", [])))
            return 0
        if not shutil.which("graphify"):
            print("Graphify nao instalado (opcional). Com o ok do usuario: pip install graphifyy   (dois y; pede Python 3.11.5+)\n"
                  "Sem ele, 'mapa quem NOME' funciona pela busca no texto.")
        return 1
    achou = False
    vistos = ""
    if tem:
        comando = {"onde": "def", "quem": "callers", "usa": "callees", "arquivo": "outline"}[a.acao]
        cod, vistos = graphify(comando, a.nome.replace("\\", "/") if a.acao == "arquivo" else a.nome, limite=60)
        vistos = re.split(r"^rg found", vistos, maxsplit=1, flags=re.M)[0].strip()
        achou = cod == 0
        linhas = vistos.splitlines()
        print("\n".join(linhas[:60] if achou else linhas[:1]))
        if achou and len(linhas) > 60:
            print("... mais %d" % (len(linhas) - 60))
    elif a.acao in ("usa", "arquivo"):
        print("Sem o Graphify, leia o arquivo ou procure com a busca do editor.")
        return 1
    if a.acao == "quem" or (a.acao == "onde" and not achou):
        # O mapa perde chamada em pagina PHP solta, HTML e nome montado; o texto completa.
        simples = re.split(r"[.:\\]+|->", a.nome)[-1].rstrip("()")
        conhecidos = {l.split("  ")[0] for l in vistos.splitlines()}
        extra = [(l, t) for l, t in citacoes(simples) if l not in conhecidos]
        if extra:
            print("Tambem no texto (confira: pode ser definicao, comentario ou outro item de mesmo nome):")
            for l, t in extra[:40]:
                print("  %s  %s" % (l, t))
            if len(extra) > 40:
                print("  ... mais %d" % (len(extra) - 40))
        achou = achou or bool(extra)
        if not achou:
            print("Nada com esse nome no codigo.")
    return 0 if achou else 1


# --- memoria no Obsidian --------------------------------------------------------------------------------------
INICIO, FIM = "<!-- abelha:inicio %s -->", "<!-- abelha:fim -->"
BLOCO = re.compile(r"<!-- abelha:inicio ([0-9a-f]+) -->.*?<!-- abelha:fim -->", re.S)
PESSOAL = [r"-----BEGIN [^\n]*", r"\b(?:AKIA[0-9A-Z]{16}|sk[-_][A-Za-z0-9_-]{16,}|gh[pousr]_\w{20,}|AIza[\w-]{30,}|eyJ[\w-]+\.[\w.-]+)",
           r"(?i)(?<=://)[^\s/:@]+:[^\s/@]+(?=@)",
           r"(?i)\b(?:senha|password|passwd|secret|segredo|token|chave|api[ _-]?key)\b[^\n:=]{0,20}(?:[:=]|\s[eé]\s)\s*(?=\S*[\d@#$!%&*])\S{4,}",
           r"\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b", r"\b(?:\d[ -]?){13,16}\b", r"[\w.+-]+@[\w-]+\.[\w.]+",
           r"(?:\+55\s?)?\(?\b\d{2}\)?\s?9?\d{4}-?\d{4}\b"]


def limpar(t):
    for rx in PESSOAL:
        t = re.sub(rx, "[removido]", t)
    return t


def caminho_nota(nome):
    cfg = ler_json(GLOBAL / "config.json", {})
    if not cfg.get("obsidian"):
        return None
    if not Path(cfg["obsidian"]).is_dir():
        sys.exit("A pasta do Obsidian nao foi encontrada: %s\nLigue de novo: memoria ligar PASTA" % cfg["obsidian"])
    nome = nome or ler_json(LOCAL / "memoria.json", {}).get("nota") or Path.cwd().name
    nome = re.sub(r'[\\/:*?"<>|#^\[\]\x00-\x1f]+', "-", nome).strip(" .-") or "projeto"
    return Path(cfg["obsidian"]) / "AbelhaSkill" / (nome + ".md")


def cmd_memoria(a):
    cfg = ler_json(GLOBAL / "config.json", {})
    if a.acao == "ligar":
        pasta = Path(a.pasta).expanduser() if a.pasta else None
        if not pasta or not pasta.is_dir():
            sys.exit("Informe uma pasta que ja existe: a do seu cofre do Obsidian.")
        pasta = pasta.resolve()
        gravar(GLOBAL / "config.json", json.dumps(dict(cfg, obsidian=str(pasta)), ensure_ascii=False, indent=1))
        print("Memoria ligada. As notas ficam em %s" % (pasta / "AbelhaSkill"))
        if not any((x / ".obsidian").is_dir() for x in (pasta, *pasta.parents)):
            print("Aviso: essa pasta ainda nao foi aberta como cofre no Obsidian.")
        return 0
    if a.acao == "desligar":
        cfg.pop("obsidian", None)
        gravar(GLOBAL / "config.json", json.dumps(cfg))
        print("Memoria desligada. As notas continuam onde estao.")
        return 0
    nota = caminho_nota(a.nota)
    if not nota:
        print("Memoria nao ligada. Com o ok do usuario: memoria ligar PASTA_DO_COFRE")
        return 1
    texto = nota.read_text(encoding="utf-8") if nota.exists() else ""
    bloco = BLOCO.search(texto)
    if a.acao == "ler":
        if not texto:
            print("Ainda nao ha nota deste projeto: %s" % nota)
            return 1
        print("Nota: %s\n%s" % (nota, texto if len(texto) < 8000 else texto[:8000] + "\n... cortado; abra a nota para o resto"))
        return 0
    if texto and (not bloco or texto.count("abelha:inicio") != 1):
        sys.exit("Nao mexi: %s nao foi criada pela AbelhaSkill ou perdeu as marcas. Use --nota OUTRO_NOME." % nota)
    meu = ler_json(LOCAL / "memoria.json", {})
    ident = meu.get("id") or (bloco.group(1) if bloco and a.nota else uuid.uuid4().hex[:12])
    if bloco and bloco.group(1) != ident:
        if not a.nota or meu.get("id"):
            mesmo = "" if meu.get("id") else 'Mesmo projeto: memoria ler, depois salvar --nota "%s". Outro projeto: ' % nota.stem
            sys.exit("Ja existe a nota '%s', de outra pasta. %ssalvar --nota OUTRO_NOME." % (nota.stem, mesmo))
    d = ler_json(LOCAL / "design.json", None)
    pedido = LOCAL / "pedido.md"
    partes = [("Pedido", [x.strip() for x in re.findall(r"^\s*[-*] \[[ xX]\] .+$", pedido.read_text(encoding="utf-8"), re.M)]
               if pedido.exists() else []),
              ("Decisões", itens_de("decisoes.md")), ("Lições", itens_de("licoes.md")),
              ("Design", ["- Direção %s, cores em `.abelha/tokens.css`" % d["codigo"]] if d else [])]
    if bloco and not any(l for _, l in partes):
        sys.exit("Nada novo em .abelha/ para salvar; a nota ficou como estava.")
    if bloco:  # o que so existe na nota (outra maquina, .abelha apagada) nao se perde
        for titulo, linhas in partes:
            if linhas and titulo in ("Pedido", "Design"):
                continue
            m = re.search(r"^## %s\n\n(.*?)(?=^## |<!-- abelha:fim)" % titulo, bloco.group(0), re.S | re.M)
            antigas = [x for x in (m.group(1).splitlines() if m else []) if x.startswith("- ")]
            novas = {limpar(x) for x in linhas}
            linhas[:0] = [x for x in antigas if x not in novas]
    corpo = "\n\n".join("## %s\n\n%s" % (t, "\n".join(l)) for t, l in partes if l) or "Nada anotado ainda."
    limpo = limpar(corpo)
    novo = "%s\nAtualizado em %s. O que você escrever fora destas marcas não é alterado.\n\n%s\n\n%s" % (
        INICIO % ident, date.today().isoformat(), limpo, FIM)
    if bloco:
        texto = texto[:bloco.start()] + novo + texto[bloco.end():]
    else:
        texto = "---\ntags: [abelhaskill, projeto]\n---\n# %s\n\nFaz parte de [[Projetos da AbelhaSkill]].\n\n%s\n\n## Minhas anotações\n\n" % (
            nota.stem, novo)
    gravar(nota, texto)
    gravar(LOCAL / "memoria.json", json.dumps({"nota": nota.stem, "id": ident}, ensure_ascii=False))
    print("Nota salva: %s" % nota)
    if limpo != corpo:
        print("Tirei da nota o que parecia senha ou dado pessoal. Confira tambem os arquivos em .abelha/.")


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
    u.add_argument("--densidade", type=int, choices=range(1, 11), default=5, metavar="1-10")
    b = sp.add_parser("buscar")
    b.add_argument("texto")
    b.add_argument("--em")
    b.add_argument("--tech")
    b.add_argument("--n", type=int, default=3)
    e = sp.add_parser("escopo")
    e.add_argument("acao", choices=["inicio", "conferir"])
    e.add_argument("padroes", nargs="*")
    for nome in ("visual", "seguranca", "desvio"):
        sp.add_parser(nome).add_argument("pasta", nargs="?", default=".")
    t = sp.add_parser("tarefa")
    t.add_argument("acao", choices=["abrir", "fechar", "lista"])
    t.add_argument("nome", nargs="?")
    t.add_argument("--arquivos", nargs="+")
    for nome in ("--pedido", "--prova", "--resultado"):
        t.add_argument(nome)
    sp.add_parser("retomar")
    sp.add_parser("licao").add_argument("texto")
    sp.add_parser("decisao").add_argument("texto")
    g = sp.add_parser("mapa")
    g.add_argument("acao", choices=["criar", "onde", "quem", "usa", "arquivo"])
    g.add_argument("nome", nargs="?")
    o = sp.add_parser("memoria")
    o.add_argument("acao", choices=["ligar", "salvar", "ler", "desligar"])
    o.add_argument("pasta", nargs="?")
    o.add_argument("--nota")
    a = ap.parse_args()
    sys.exit(globals()["cmd_" + a.cmd](a) or 0)


if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:  # saida cortada por "| head"
        os._exit(0)

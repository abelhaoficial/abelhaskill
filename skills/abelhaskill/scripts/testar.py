#!/usr/bin/env python3
"""AbelhaSkill - testa no navegador, tira print dos erros e compara com a rodada anterior.
Requer:  pip install playwright   e   python -m playwright install chromium

  testar.py site  URL [--max 20] [--larguras 360,1280] [--cliques] [--sessao sessao.json]
  testar.py plano PLANO.json [--sessao sessao.json]
  testar.py referencia URL [URL ...]        mede cores, letras, espacos e movimento de um site de referencia

Nada e corrigido por este script: ele so encontra e mostra. Saida em .abelha/testes/NNN/.
Fora de localhost exige --remoto e fica so em leitura (sem --cliques).
Codigo de saida: 0 sem erro, 1 achou erro, 2 nao conseguiu testar.
"""
import argparse
import base64
import hashlib
import json
import re
import sys
from pathlib import Path
from urllib.parse import urldefrag, urljoin, urlsplit

BASE = Path(".abelha/testes")
PERIGO = re.compile(r"sair|logout|log-out|signout|exclu|delet|apag|remov|cancel|destroy|drop|limpar|reset|pagar|comprar"
                    r"|enviar|unsubscribe|desativ", re.I)
ERRO_SERVIDOR = re.compile(r"(Fatal error|Parse error|Uncaught \w*(Error|Exception)|Warning|Notice|Deprecated)\b.{0,300}"
                           r"\bon line \d+|Traceback \(most recent call last\)|SQLSTATE\[|You have an error in your SQL"
                           r"|Whoops, looks like something went wrong|Internal Server Error", re.S)

# Marca em vermelho no print os elementos com problema e devolve a lista.
INSPECAO = r"""() => {
  const r = [], larg = document.documentElement.clientWidth;
  const nome = e => e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') +
    (typeof e.className === 'string' && e.className.trim() ? '.' + e.className.trim().split(/\s+/).slice(0, 2).join('.') : '');
  const vis = e => { const b = e.getBoundingClientRect(), s = getComputedStyle(e);
    return b.width > 0 && b.height > 0 && s.visibility !== 'hidden' && s.opacity !== '0'; };
  const marca = (e, tipo, grau) => { e.style.outline = '4px solid #ff0033'; e.style.outlineOffset = '-2px';
    r.push({ tipo, grau, onde: nome(e) }); };
  const rolagem = document.scrollingElement.scrollWidth > larg + 1 &&
    !['hidden', 'clip'].includes(getComputedStyle(document.documentElement).overflowX) &&
    !(getComputedStyle(document.documentElement).overflowX === 'visible' &&
      ['hidden', 'clip'].includes(getComputedStyle(document.body).overflowX));
  if (rolagem) {
    const largos = [...document.body.querySelectorAll('*')].filter(e => vis(e) && e.getBoundingClientRect().right > larg + 1);
    const fim = largos.filter(e => ![...e.children].some(c => largos.includes(c))).slice(0, 3);
    if (fim.length) fim.forEach(e => marca(e, 'rolagem lateral', 'ALTO'));
    else r.push({ tipo: 'rolagem lateral', grau: 'ALTO', onde: 'pagina' });
  }
  for (const i of document.images) {
    if (i.complete && i.currentSrc && !i.naturalWidth) marca(i, 'imagem quebrada', 'ALTO');
    if (!i.hasAttribute('alt')) marca(i, 'imagem sem alt', 'MEDIO');
  }
  for (const c of document.querySelectorAll('input:not([type=hidden]):not([type=submit]):not([type=button]):not([type=image]),select,textarea'))
    if (vis(c) && !(c.labels && c.labels.length) && !c.getAttribute('aria-label') && !c.getAttribute('aria-labelledby') && !c.title)
      marca(c, 'campo sem rotulo', 'MEDIO');
  for (const b of document.querySelectorAll('button,a[href],[role=button]')) {
    if (!vis(b)) continue;
    const t = (b.innerText || '').trim() || b.getAttribute('aria-label') || b.title ||
      [...b.querySelectorAll('img[alt],svg title')].map(x => x.alt || x.textContent).join('').trim();
    if (!t) marca(b, 'botao ou link sem nome', 'MEDIO');
    const q = b.getBoundingClientRect();
    if (larg < 600 && getComputedStyle(b).display !== 'inline' && (q.width < 24 || q.height < 24))
      marca(b, 'alvo de toque menor que 24px', 'MEDIO');
  }
  for (const a of document.querySelectorAll('a[href="#"],a[href=""],a[href^="javascript:void"]'))
    if (vis(a) && !a.onclick && !a.getAttribute('role')) marca(a, 'link que talvez nao leve a lugar nenhum', 'BAIXO');
  const ids = {}; document.querySelectorAll('[id]').forEach(e => ids[e.id] = (ids[e.id] || 0) + 1);
  Object.entries(ids).filter(([k, n]) => k && n > 1).slice(0, 5).forEach(([k]) => r.push({ tipo: 'id repetido', grau: 'MEDIO', onde: '#' + k }));
  if (!document.body.innerText.trim() && !document.querySelector('img,svg,canvas,video,iframe'))
    r.push({ tipo: 'pagina em branco', grau: 'ALTO', onde: 'body' });
  return r;
}"""

# Quantas cores tem o print: uma so significa tela preta ou vazia.
CORES = """async (u) => { const i = new Image(); i.src = u; await i.decode();
  const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d');
  x.drawImage(i, 0, 0, 64, 64); const d = x.getImageData(0, 0, 64, 64).data, s = new Set();
  for (let k = 0; k < d.length; k += 4) s.add((d[k] >> 3) + ',' + (d[k + 1] >> 3) + ',' + (d[k + 2] >> 3)); return s.size; }"""

FPS = """(s) => new Promise(f => { const t = []; let a = performance.now(), ini = a;
  const p = n => { t.push(n - a); a = n; if (n - ini < s * 1000) return requestAnimationFrame(p);
    t.shift(); t.sort((x, y) => x - y); f({ media: Math.round(1000 * t.length / t.reduce((x, y) => x + y, 0)),
      pior_ms: Math.round(t[Math.floor(t.length * .99)] || 0) }); }; requestAnimationFrame(p); })"""


def parar(motivo):
    print(motivo, file=sys.stderr)
    sys.exit(2)


def local(url):
    p = urlsplit(url)
    return p.scheme == "file" or p.hostname in ("localhost", "127.0.0.1", "::1") or (p.hostname or "").endswith(
        (".localhost", ".test"))


def sem_segredo(url):
    """Nunca grava parametros da URL: podem conter token."""
    p = urlsplit(url)
    return (p.path or "/") + ("?..." if p.query else "")


class Rodada:
    def __init__(self, alvo):
        BASE.mkdir(parents=True, exist_ok=True)
        antigas = sorted(int(p.name) for p in BASE.iterdir() if p.is_dir() and p.name.isdigit())
        self.dir = BASE / ("%03d" % ((antigas[-1] if antigas else 0) + 1))
        self.dir.mkdir()
        self.alvo, self.erros, self.anterior = alvo, {}, None
        for n in reversed(antigas):
            try:
                velho = json.loads((BASE / ("%03d" % n) / "relatorio.json").read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue
            if velho.get("alvo") == alvo:
                self.anterior = velho
                break

    def erro(self, grau, tipo, pagina, onde, tela="", print_=""):
        onde = " ".join(str(onde).split())[:240]
        cod = hashlib.sha1("|".join((tipo, pagina, onde)).encode()).hexdigest()[:6]
        e = self.erros.setdefault(cod, dict(codigo=cod, grau=grau, tipo=tipo, pagina=pagina, onde=onde, telas=[], print=print_))
        if tela and tela not in e["telas"]:
            e["telas"].append(tela)
        e["print"] = e["print"] or print_

    def fechar(self, paginas, completo=True):
        ordem = {"ALTO": 0, "MEDIO": 1, "BAIXO": 2}
        lista = sorted(self.erros.values(), key=lambda e: (ordem[e["grau"]], e["pagina"], e["tipo"]))
        dados = dict(alvo=self.alvo, paginas=paginas, completo=completo, erros=lista)
        (self.dir / "relatorio.json").write_text(json.dumps(dados, ensure_ascii=False, indent=1), encoding="utf-8")
        velhos = {e["codigo"]: e for e in (self.anterior or {}).get("erros", [])}
        print("%d pagina(s) ou etapa(s), %d erro(s). Pasta: %s" % (len(paginas), len(lista), self.dir.as_posix()))
        for e in lista[:40]:
            marca = "" if not self.anterior else " CONTINUA" if e["codigo"] in velhos else " NOVO"
            print("%-5s %s%s %s | %s | %s%s%s" % (e["grau"], e["codigo"], marca, e["tipo"], e["pagina"], e["onde"],
                                                " | tela " + ",".join(e["telas"]) if e["telas"] else "",
                                                " | print " + e["print"] if e["print"] else ""))
        if len(lista) > 40:
            print("... mais %d em relatorio.json" % (len(lista) - 40))
        for c, e in velhos.items():
            if c not in self.erros:
                visto = completo and (e["pagina"] in paginas or e["pagina"] == "plano")
                print("%s %s %s | %s" % ("CORRIGIDO" if visto else "NAO REVISTO", c, e["tipo"], e["pagina"]))
        return 1 if lista else 0


def ouvir(pagina, coleta):
    pagina.on("pageerror", lambda e: coleta.append(("ALTO", "erro de JavaScript", str(e).split("\n")[0])))

    def console(m):
        # Falha de recurso ja chega por "response"; aqui duplicaria.
        if m.type == "error" and "Failed to load resource" not in m.text:
            coleta.append(("ALTO", "erro no console", re.sub(r"\?[^\s'\"]+", "?...", m.text)))

    def resposta(r):
        if r.status >= 400 and not r.url.endswith("/favicon.ico"):
            coleta.append(("ALTO", "resposta HTTP %d" % r.status, "%s %s" % (r.request.method, sem_segredo(r.url))))

    def falhou(r):
        if "ERR_ABORTED" not in (r.failure or ""):
            coleta.append(("ALTO", "requisicao falhou", "%s %s" % (sem_segredo(r.url), r.failure)))

    pagina.on("console", console)
    pagina.on("response", resposta)
    pagina.on("requestfailed", falhou)


def abrir(pagina, url):
    r = pagina.goto(url, wait_until="load", timeout=30000)
    try:
        pagina.wait_for_load_state("networkidle", timeout=4000)
    except Exception:  # pagina com conexao permanente nunca fica ociosa
        pass
    # Passa pela pagina toda para carregar imagens tardias.
    pagina.evaluate("""async () => { const h = Math.min(document.body?.scrollHeight || 0, 15000);
      for (let y = 0; y < h; y += innerHeight) { scrollTo(0, y); await new Promise(r => setTimeout(r, 60)); }
      scrollTo(0, 0); }""")
    return r


def cmd_site(a, nav):
    if not local(a.url) and (a.cliques or not a.remoto):
        parar("Endereco fora de localhost: use --remoto (so leitura, sem --cliques) e apenas em sistema seu.")
    larguras = [int(x) for x in a.larguras.split(",")]
    r, origem = Rodada(a.url), urlsplit(a.url)[:2]
    fila, vistos = [urldefrag(a.url)[0]], []
    while fila and len(vistos) < a.max:
        url = fila.pop(0)
        if url in vistos:
            continue
        vistos.append(url)
        rot = sem_segredo(url)
        for larg in larguras:
            ctx = nav.new_context(viewport={"width": larg, "height": 740 if larg < 600 else 850}, has_touch=larg < 600,
                                  is_mobile=larg < 600, storage_state=a.sessao)
            pg, coleta = ctx.new_page(), []
            ouvir(pg, coleta)
            pg.on("dialog", lambda d: d.dismiss())
            nome = "%02d-%d.png" % (len(vistos), larg)
            try:
                abrir(pg, url)
                achado = ERRO_SERVIDOR.search(pg.evaluate("document.body ? document.body.innerText : ''"))
                if achado:
                    coleta.append(("ALTO", "erro do servidor na tela", achado.group(0)[:200]))
                for h in pg.evaluate("[...document.querySelectorAll('a[href]')].map(x => x.href)"):
                    h = urldefrag(urljoin(url, h))[0]
                    if urlsplit(h)[:2] == origem and not PERIGO.search(h) and h not in vistos and h not in fila and not \
                            re.search(r"\.(pdf|zip|png|jpe?g|webp|mp4|xlsx?|docx?|csv|apk)$", urlsplit(h).path, re.I):
                        fila.append(h)
                for x in pg.evaluate(INSPECAO):
                    coleta.append((x["grau"], x["tipo"], x["onde"]))
                pg.screenshot(path=str(r.dir / nome), full_page=True)
                if a.cliques and larg == larguras[-1]:
                    clicar_tudo(pg, url, coleta, r, rot)
            except Exception as e:
                coleta.append(("ALTO", "pagina nao abriu", str(e).split("\n")[0]))
            for grau, tipo, onde in coleta:
                r.erro(grau, tipo, rot, onde, str(larg), nome if (r.dir / nome).exists() else "")
            ctx.close()
    if fila:
        print("Aviso: %d endereco(s) ficaram de fora do limite --max %d." % (len(fila), a.max))
    return r.fechar([sem_segredo(v) for v in vistos], completo=not fila)


def clicar_tudo(pg, url, coleta, r, rot):
    """Aciona botoes que nao enviam formulario nem parecem destrutivos, um por vez, em pagina recarregada."""
    sel = "button:not([type=submit]):visible, [role=button]:visible, summary:visible"
    for i in range(min(pg.locator(sel).count(), 15)):
        abrir(pg, url)
        b = pg.locator(sel).nth(i)
        try:
            dados = b.evaluate("e => [(e.innerText || e.getAttribute('aria-label') || '').trim(), e.outerHTML.slice(0, 400),"
                               " !!e.closest('form') && e.type === 'submit']")
            if dados[2] or PERIGO.search(dados[0] + dados[1]):
                continue
            antes = len(coleta)
            b.click(timeout=3000)
            pg.wait_for_timeout(400)
        except Exception as e:
            r.erro("ALTO", "botao nao clicavel", rot, "%s: %s" % (i, str(e).split("\n")[0]))
            continue
        if len(coleta) > antes:
            nome = "clique-%s-%d.png" % (hashlib.sha1(rot.encode()).hexdigest()[:4], i)
            pg.screenshot(path=str(r.dir / nome))
            for grau, tipo, onde in coleta[antes:]:
                r.erro(grau, tipo, rot, 'ao clicar em "%s": %s' % (dados[0][:40], onde), "", nome)
            del coleta[antes:]


MEDIR = r"""() => {
  const cor = {}, fun = {}, tipo = {}, raio = {}, anim = new Set(), hex = c => { const m = c.match(/[\d.]+/g);
    if (!m || (m[3] !== undefined && +m[3] < .5)) return null; return '#' + m.slice(0, 3).map(v => Math.round(v).toString(16).padStart(2, '0')).join('').toUpperCase(); };
  const soma = (o, k, v) => { if (k) o[k] = (o[k] || 0) + v; };
  for (const e of [...document.body.querySelectorAll('*')].slice(0, 6000)) {
    const b = e.getBoundingClientRect(), s = getComputedStyle(e); if (!b.width || !b.height || s.visibility === 'hidden') continue;
    soma(fun, hex(s.backgroundColor), Math.min(b.width * b.height, 3e6));
    const txt = [...e.childNodes].filter(n => n.nodeType === 3).map(n => n.textContent.trim()).join('');
    if (txt) { soma(cor, hex(s.color), txt.length); soma(tipo, s.fontFamily.split(',')[0].replace(/["']/g, '') + ' ' + Math.round(parseFloat(s.fontSize)) + 'px/' + s.fontWeight, txt.length); }
    if (/^(A|BUTTON|IMG|ARTICLE|SECTION|DIV)$/.test(e.tagName) && parseFloat(s.borderTopLeftRadius)) soma(raio, s.borderTopLeftRadius, 1);
    if (s.animationName !== 'none') anim.add(s.animationName);
  }
  const top = (o, n) => Object.entries(o).sort((a, b) => b[1] - a[1]).slice(0, n).map(x => x[0]);
  const h = document.querySelector('h1'), hs = h && getComputedStyle(h);
  return { titulo: document.title.slice(0, 90), fundos: top(fun, 6), textos: top(cor, 5), letras: top(tipo, 7), raios: top(raio, 4),
    h1: h ? Math.round(parseFloat(hs.fontSize)) + 'px, entrelinha ' + hs.lineHeight + ', alinhado ' + hs.textAlign : 'sem h1',
    secoes: document.querySelectorAll('main section, body > section, section').length, altura_em_telas: +(document.documentElement.scrollHeight / innerHeight).toFixed(1),
    imagens: document.images.length, video: document.querySelectorAll('video').length, tela_3d_ou_canvas: document.querySelectorAll('canvas').length,
    animacoes_css: [...anim].slice(0, 8), bibliotecas: ['gsap', 'THREE', 'Lenis', 'lottie', 'Swiper'].filter(x => window[x]) }; }"""


def cmd_referencia(a, nav):
    pasta, falhas = Path(".abelha/referencias"), 0
    pasta.mkdir(parents=True, exist_ok=True)
    for i, url in enumerate(a.urls, 1):
        nome = "%d-%s" % (i, re.sub(r"[^a-z0-9]+", "-", (urlsplit(url).hostname or "local").lower()))
        for larg, alt in ((1280, 850), (390, 844)):
            ctx = nav.new_context(viewport={"width": larg, "height": alt}, is_mobile=larg < 600, has_touch=larg < 600)
            pg = ctx.new_page()
            try:
                abrir(pg, url)
                pg.screenshot(path=str(pasta / ("%s-%d.png" % (nome, larg))))
                if larg > 600:
                    pg.screenshot(path=str(pasta / (nome + "-inteira.png")), full_page=True)
                    m = pg.evaluate(MEDIR)
                    (pasta / (nome + ".json")).write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
                    print("## %s" % url)
                    for k, v in m.items():
                        print("%s: %s" % (k, ", ".join(map(str, v)) if isinstance(v, list) else v))
            except Exception as e:
                falhas += 1
                print("%s em %dpx nao abriu: %s" % (url, larg, str(e).split("\n")[0]))
            ctx.close()
    print("Prints em %s. Olhe as imagens: os numeros nao dizem por que o site e bom." % pasta.as_posix())
    return 2 if falhas else 0


def cmd_plano(a, nav):
    plano = json.loads(Path(a.plano).read_text(encoding="utf-8"))
    if not local(plano["url"]):
        parar("Plano so roda em localhost: ele clica e grava dados.")
    larg, alt = plano.get("tela", [1280, 720])
    toque = bool(plano.get("toque"))
    ctx = nav.new_context(viewport={"width": larg, "height": alt}, has_touch=toque, is_mobile=toque, storage_state=a.sessao)
    pg, coleta, feitas = ctx.new_page(), [], []
    ouvir(pg, coleta)
    pg.on("dialog", lambda d: d.accept())
    r = Rodada("plano:" + Path(a.plano).name)
    lousa = nav.new_page()
    falha = False
    passos = [{"abrir": plano["url"]}] + plano["passos"]
    for n, passo in enumerate(passos):
        (acao, v), = passo.items()
        try:
            if acao == "abrir":
                pg.goto(urljoin(plano["url"], v), wait_until="load")
            elif acao == "clicar":
                pg.locator(v).click(timeout=8000)
            elif acao == "tocar":
                pg.locator(v).tap(timeout=8000)
            elif acao == "escrever":
                pg.locator(v[0]).fill(v[1], timeout=8000)
            elif acao == "escolher":
                pg.locator(v[0]).select_option(v[1], timeout=8000)
            elif acao == "arquivo":
                pg.locator(v[0]).set_input_files(v[1])
            elif acao == "tecla":
                pg.keyboard.press(v)
            elif acao == "segurar":  # ["KeyD", 800] em milissegundos
                pg.keyboard.down(v[0])
                pg.wait_for_timeout(v[1])
                pg.keyboard.up(v[0])
            elif acao == "esperar":
                pg.wait_for_timeout(v)
            elif acao == "ver_texto":  # ["#placar", "1"]
                pg.wait_for_function("([s, t]) => document.querySelector(s)?.innerText.includes(t)", arg=v, timeout=8000)
            elif acao == "verdade":  # expressao JavaScript
                pg.wait_for_function(v, timeout=8000)
            elif acao == "fps":  # {"segundos": 2, "minimo": 30}
                m = pg.evaluate(FPS, v.get("segundos", 2))
                print("FPS medio %(media)d, pior quadro %(pior_ms)d ms" % m)
                if m["media"] < v.get("minimo", 30):
                    raise RuntimeError("FPS %d abaixo de %d" % (m["media"], v.get("minimo", 30)))
            elif acao == "guardar_sessao":
                ctx.storage_state(path=v)
                print("Sessao salva em %s: contem login, nao envie ao git." % v)
            elif acao == "foto":
                arq = r.dir / (re.sub(r"[^\w-]", "_", v) + ".png")
                b = pg.screenshot(path=str(arq))
                cores = lousa.evaluate(CORES, "data:image/png;base64," + base64.b64encode(b).decode())
                if cores < 3:
                    r.erro("ALTO", "tela vazia ou de uma cor so", "plano", "foto %s" % v, "", arq.name)
            else:
                parar("Passo desconhecido: %s" % acao)
            feitas.append("%d %s" % (n, acao))
        except Exception as e:
            falha = True
            try:
                pg.screenshot(path=str(r.dir / "falha.png"))
            except Exception:
                pass
            mostrado = json.dumps(v if acao != "escrever" else [v[0], "..."], ensure_ascii=False)
            r.erro("ALTO", "passo falhou", "plano", "%d %s %s: %s" % (n, acao, mostrado, str(e).split("\n")[0]), "", "falha.png")
            break
    for grau, tipo, onde in coleta:
        r.erro(grau, tipo, "plano", onde)
    return r.fechar(feitas, completo=not falha)


def main():
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("site")
    s.add_argument("url")
    s.add_argument("--max", type=int, default=20)
    s.add_argument("--larguras", default="360,1280")
    s.add_argument("--cliques", action="store_true")
    s.add_argument("--remoto", action="store_true")
    p = sp.add_parser("plano")
    p.add_argument("plano")
    sp.add_parser("referencia").add_argument("urls", nargs="+")
    for x in (s, p):
        x.add_argument("--sessao", help="login salvo por um passo guardar_sessao")
    a = ap.parse_args()
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("Falta o Playwright: pip install playwright  e  python -m playwright install chromium", file=sys.stderr)
        return 2
    with sync_playwright() as pw:
        try:
            nav = pw.chromium.launch(args=["--enable-unsafe-swiftshader"])
        except Exception as e:
            print("Navegador nao abriu: %s\nRode: python -m playwright install chromium" % str(e).split("\n")[0], file=sys.stderr)
            return 2
        try:
            return globals()["cmd_" + a.cmd](a, nav)
        finally:
            nav.close()


if __name__ == "__main__":
    sys.exit(main())
